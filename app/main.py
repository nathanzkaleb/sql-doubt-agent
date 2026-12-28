import hashlib, json, os, sqlite3, time
from pathlib import Path
import redis
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from prometheus_client import Counter, Histogram, make_asgi_app
from pydantic import BaseModel, Field
from . import agent, llm

DEMO, QUEUE = "data/demo.sqlite", "data/reviews.sqlite"
LIMIT = int(os.getenv("RATE_LIMIT", "10"))  # requests per minute per client
store = redis.from_url(os.environ["REDIS_URL"], decode_responses=True) if os.getenv("REDIS_URL") else None
app = FastAPI(title="SQL Doubt Agent")
app.mount("/metrics", make_asgi_app())
graph = agent.build(llm.ollama)
REQUESTS = Counter("asks_total", "Questions received", ["outcome"])
LATENCY = Histogram("agent_seconds", "Agent run time", buckets=(1, 2, 5, 10, 30, 60, 120, 300))

class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=500)

def queue_db():
    con = sqlite3.connect(QUEUE)
    con.execute("create table if not exists reviews(id integer primary key, item text)")
    return con

@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))

@app.post("/ask")
def ask(body: Ask, request: Request):
    cache_key = "ask:" + hashlib.sha256(body.question.strip().encode()).hexdigest()
    if store:
        window = f"rate:{request.client.host}:{int(time.time() // 60)}"
        used = store.incr(window)
        store.expire(window, 120)
        if used > LIMIT:
            REQUESTS.labels("limited").inc()
            raise HTTPException(429, "Too many requests; wait a minute")
        if hit := store.get(cache_key):
            REQUESTS.labels("cached").inc()
            return json.loads(hit) | {"cached": True}
    try:
        with LATENCY.time():
            out = graph.invoke({"question": body.question, "db": DEMO})
    except Exception as e:
        REQUESTS.labels("error").inc()
        raise HTTPException(502, f"Agent failed (is Ollama running?): {e}")
    conf = out["confidence"]
    review = out["agreement"] < 1 or (conf is not None and conf < 0.5)
    reply = {k: out[k] for k in ("sql", "result", "agreement", "confidence")} | {"review": review}
    if review:
        with queue_db() as con:
            con.execute("insert into reviews(item) values(?)", [json.dumps({"question": body.question, "sql": out["sql"]})])
    if store:
        store.set(cache_key, json.dumps(reply), ex=3600)
    REQUESTS.labels("review" if review else "answered").inc()
    return reply | {"cached": False}

@app.get("/reviews")
def reviews():
    with queue_db() as con:
        return [json.loads(r[0]) for r in con.execute("select item from reviews order by id desc limit 20")]

"""LangGraph workflow: sample (with one repair each) -> vote -> verify."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from . import sql, verifier

class State(TypedDict, total=False):
    question: str
    db: str
    hint: str
    tries: list
    sql: str
    result: dict
    agreement: float
    confidence: float
    features: list

def build(llm, samples=3, model_path="data/verifier.pt"):
    def sample(s):
        base = ("Write one SQLite SELECT query answering the question. Return only SQL.\n"
                f"Schema:\n{sql.schema(s['db'])}\nHint: {s.get('hint', '')}\nQuestion: {s['question']}")
        tries = []
        for _ in range(samples):
            prompt = base
            for attempt in range(2):
                query = llm(prompt)
                try:
                    tries.append({"sql": query, "result": sql.run(s["db"], query)})
                    break
                except Exception as e:
                    if attempt:
                        tries.append({"sql": query, "error": str(e)})
                    prompt = f"{base}\nThis query failed: {query}\nError: {e}\nFix it."
        return {"tries": tries}

    def vote(s):
        groups = {}
        for t in s["tries"]:
            if "result" in t:
                groups.setdefault(sql.key(t["result"]), []).append(t)
        best = max(groups.values(), key=len, default=[])
        chosen = best[0] if best else s["tries"][0]
        return {"sql": chosen["sql"], "result": chosen.get("result"), "agreement": len(best) / samples}

    def verify(s):
        x = verifier.features(s["tries"], s["sql"], s["result"], s["agreement"])
        return {"features": x, "confidence": verifier.predict(x, model_path)}

    g = StateGraph(State)
    for name, fn in [("sample", sample), ("vote", vote), ("verify", verify)]:
        g.add_node(name, fn)
    g.add_edge(START, "sample")
    g.add_edge("sample", "vote")
    g.add_edge("vote", "verify")
    g.add_edge("verify", END)
    return g.compile()

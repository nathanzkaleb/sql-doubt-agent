"""collect: run the agent on BIRD questions. report: train on one file, test on another."""
import argparse, json, random
from pathlib import Path
from app import agent, llm, sql, verifier

def load(path):
    text = Path(path).read_text()
    return [json.loads(l) for l in text.splitlines() if l.strip()] if path.endswith(".jsonl") else json.loads(text)

def collect(data, dbs, out, limit, model=llm.ollama):
    items = load(data)
    random.Random(0).shuffle(items)
    graph = agent.build(model, model_path="/nonexistent")
    with open(out, "w") as f:
        for i, ex in enumerate(items[:limit]):
            db = f"{dbs}/{ex['db_id']}/{ex['db_id']}.sqlite"
            try:
                gold = sql.key(sql.run(db, ex["SQL"], limit=100000, seconds=30))
            except Exception as e:
                print("skipped: gold SQL failed:", ex["db_id"], e)
                continue
            r = graph.invoke({"question": ex["question"], "db": db, "hint": ex.get("evidence", "")})
            label = int(r["result"] is not None and sql.key(r["result"]) == gold)
            f.write(json.dumps({"db": ex["db_id"], "q": ex["question"], "x": r["features"], "y": label, "sql": r["sql"]}) + "\n")
            f.flush()
            print(i + 1, "correct" if label else "wrong")

def auroc(scores, y):
    pos = [s for s, t in zip(scores, y) if t]
    neg = [s for s, t in zip(scores, y) if not t]
    return sum((p > n) + .5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg)) if pos and neg else float("nan")

def report(train_file, test_file, path="data/verifier.pt", bert=None, **bert_args):
    tr, te = load(train_file), load(test_file)
    assert not {r["db"] for r in tr} & {r["db"] for r in te}, "database leak between train and test"
    verifier.train([r["x"] for r in tr], [r["y"] for r in tr], path)
    y = [r["y"] for r in te]
    lines = [f"Test questions: {len(y)}, accuracy: {sum(y)/len(y):.3f}", "method | AUROC | accuracy on most-trusted half"]
    methods = [("agreement", [r["x"][0] for r in te]), ("verifier", [verifier.predict(r["x"], path) for r in te])]
    if bert:
        from app import transformer
        transformer.train(tr, bert, **bert_args)
        methods.append(("transformer", transformer.predict(te, bert)))
    metrics = {"test_accuracy": sum(y) / len(y)}
    for name, s in methods:
        top = sorted(zip(s, y), key=lambda p: -p[0])
        # ties at the cutoff are averaged so file order cannot change the number
        k = max(1, len(y) // 2); cut = top[k-1][0]
        above = [t for v, t in top if v > cut]; tied = [t for v, t in top if v == cut]
        half = (sum(above) + (k - len(above)) * sum(tied) / len(tied)) / k
        metrics[f"{name}_top_half"] = half
        if auroc(s, y) == auroc(s, y):
            metrics[f"{name}_auroc"] = auroc(s, y)
        lines.append(f"{name} | {auroc(s, y):.3f} | {half:.3f}")
    brier = sum((verifier.predict(r["x"], path) - r["y"]) ** 2 for r in te) / len(y)
    lines.append(f"verifier Brier score: {brier:.3f}")
    import mlflow
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    with mlflow.start_run():
        mlflow.log_params({"train_rows": len(tr), "test_rows": len(te), "transformer": bool(bert)})
        mlflow.log_metrics(metrics)
    return "\n".join(lines)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="cmd", required=True)
    c = s.add_parser("collect")
    for a in ("data", "dbs", "out"):
        c.add_argument(a)
    c.add_argument("--limit", type=int, default=100)
    r = s.add_parser("report")
    r.add_argument("train"); r.add_argument("test"); r.add_argument("--bert", help="folder for the fine-tuned transformer")
    a = p.parse_args()
    if a.cmd == "collect":
        collect(a.data, a.dbs, a.out, a.limit)
    else:
        print(report(a.train, a.test, bert=a.bert))

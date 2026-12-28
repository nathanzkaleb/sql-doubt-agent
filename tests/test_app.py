import runpy, pytest
from fastapi.testclient import TestClient
from app import agent, sql, verifier, main

runpy.run_path("seed.py")
DB = "data/demo.sqlite"

@pytest.mark.parametrize("bad", ["delete from orders", "drop table orders", "attach 'x' as y", "pragma query_only=0", "select 1; delete from orders"])
def test_unsafe_sql_blocked(bad):
    with pytest.raises(Exception):
        sql.run(DB, bad)

def test_api_end_to_end(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "graph", agent.build(lambda p: "select count(*) from customers", model_path=str(tmp_path / "none")))
    monkeypatch.setattr(main, "QUEUE", str(tmp_path / "q.sqlite"))
    r = TestClient(main.app).post("/ask", json={"question": "How many customers?"}).json()
    assert r["result"]["rows"] == [[40]] and r["agreement"] == 1 and r["confidence"] is None

def test_verifier_learns(tmp_path):
    path = str(tmp_path / "v.pt")
    verifier.train([[1.0], [0.0]] * 20, [1, 0] * 20, path)
    assert verifier.predict([1.0], path) > verifier.predict([0.0], path)

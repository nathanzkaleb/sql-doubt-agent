import sqlite3, time
from pathlib import Path

ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}

def connect(path):
    return sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)

def schema(path):
    con = connect(path)
    rows = con.execute("select sql from sqlite_master where type='table' and sql is not null").fetchall()
    con.close()
    return "\n".join(r[0] for r in rows)

def run(path, query, limit=1000, seconds=5.0):
    """Run untrusted SQL: read-only file, reads only, time limit, row limit."""
    con = connect(path)
    con.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY)
    end = time.monotonic() + seconds
    con.set_progress_handler(lambda: time.monotonic() > end, 1000)
    try:
        cur = con.execute(query)
        rows = cur.fetchmany(limit + 1)
        if len(rows) > limit:
            raise ValueError("too many rows")
        return {"columns": [d[0] for d in cur.description or []], "rows": rows}
    finally:
        con.close()

def key(result):
    return frozenset(tuple(round(v, 4) if isinstance(v, float) else v for v in r) for r in result["rows"])

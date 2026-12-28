# SQL Doubt Agent
Turns a business question into SQL, runs it safely, and estimates whether the answer is wrong.

```mermaid
flowchart LR
  UI[Web page] --> API[FastAPI] --> S[LangGraph: sample SQL x3]
  S --> X[Read-only SQLite] --> V[Vote] --> P[PyTorch verifier] --> Q[Review queue]
  S <--> L[Local model via Ollama]
```

## Setup (free, runs locally)
1. Install [Git](https://git-scm.com), [Python 3.12](https://python.org) and [Ollama](https://ollama.com).
2. `ollama pull qwen2.5-coder:7b` (about 5 GB). On a weak laptop use `qwen2.5-coder:3b` and set `MODEL` to it.
3. In this folder:

       python -m venv .venv
       source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
       pip install -r requirements.txt
       python seed.py
       python -m pytest -q
       uvicorn app.main:app

4. Open http://localhost:8000.

## Train and measure the verifier
1. From https://bird-bench.github.io/ download the BIRD **train** and **dev** sets (CC BY-SA 4.0; several GB) into `bird/` and unzip, including the database zips inside.
2. Find each question file (`.json` or `.jsonl`) and database folder. Time a tiny run first (adjust paths):

       python bird.py collect bird/train/train.json bird/train/train_databases train.jsonl --limit 5

3. Then collect for real. Each question makes 3 to 6 model calls. A rerun overwrites the output file.

       python bird.py collect bird/train/train.json bird/train/train_databases train.jsonl --limit 1000
       python bird.py collect bird/dev/dev.json bird/dev/dev_databases test.jsonl --limit 300
       python bird.py report train.jsonl test.jsonl --bert data/bert

4. Paste the report into Results. Restart the server to see verifier confidence in the app.

If your laptop is too slow, lower the limits and report the numbers you used.

The `--bert` option fine-tunes ModernBERT on question + SQL (not the schema). It downloads the model and is much faster on a GPU, such as free Google Colab. View experiments with `pip install mlflow` then `mlflow ui --backend-store-uri sqlite:///mlflow.db`.

## Docker (optional: Redis cache and rate limit, Prometheus, Grafana)
    docker compose up -d --build
    docker compose exec ollama ollama pull qwen2.5-coder:7b

App: port 8000. Prometheus: 9090. Grafana: 3000 (add data source http://prometheus:9090).
The Compose app uses the logistic verifier only if you train it inside the container; `data/` is not copied in.

## Results
Not measured yet.

## Limits
- Scoring compares result sets and is not the official BIRD scorer.
- The hint field from BIRD is given to the model; say so when quoting accuracy.
- A verifier trained on BIRD is not validated on the demo store.
- Do not tune anything against the test file.
- The app is for local use: no login or rate limit.

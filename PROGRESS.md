# Progress
## 2026-12-23
- Stage 0 plan drafted (PLAN.md). Awaiting approval.
- No code, data downloads, spending or cloud resources. No results.

## Next (after approval)
1. Create the repo; add these files, .gitignore, pinned Python environment.
2. Download BIRD dev, Mini-Dev and train; record source revisions and checksums.
3. Build the scorer, split test and gold-SQL checks, then the baseline.

## 2026-12-25: scope cut to a free working app (supersedes "Next" above)
- Built sql-analyst.html: https://claude.ai/artifact/HNPkQAG2cZFEwMg1QuHUbF
- Tested in jsdom with a mocked model (normal, disagreeing and destructive output). Not yet run with live Claude.
- Next: owner opens it, asks a question, runs the accuracy test, reports the result.

## 2026-12-25: local repo version
- FastAPI, LangGraph, PyTorch verifier, web page, BIRD collect/report script, CI file.
- Tests pass with a fake model. Not run with Ollama or BIRD; CI not run on GitHub.
- Next: owner runs README steps and reports output.

## 2026-12-25: added transformer verifier, Redis, metrics, MLflow, Compose
- 8 tests pass; Redis cache/limit and metrics run with a fake model server. Compose never run.

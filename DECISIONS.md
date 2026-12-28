# Decision log
Status: "proposed" until the owner approves.

| ID | Decision | Why | Rejected | Status |
|---|---|---|---|---|
| D1 | Open-weights generator is primary | Claude API gives no token log-probabilities; need a model-confidence baseline; weights can be pinned | Hosted-only | proposed |
| D2 | Test = BIRD dev databases; all tuning on train databases | Mini-Dev and dev share databases, so tuning on either leaks | Tuning on dev | proposed |
| D3 | General code model, not a text-to-SQL fine-tune | Fine-tunes may be trained on the verifier's training data | SQL-specific models | proposed |
| D4 | Deploy on one EC2 instance with Compose via Terraform | Much cheaper and simpler to explain | Fargate + RDS + ElastiCache + load balancer | proposed |
| D5 | Synthetic PostgreSQL demo data | No license or privacy issue | Public dump | proposed |
| D6 | Zero cost: one web page, SQLite in the browser, Claude via the page's sample capability (supersedes D1, D4; defers BIRD, verifier, backend) | Owner wants a working project first, free tools only | Original stack | approved by owner's instruction |
| D7 | Public GitHub repo run locally: Ollama, FastAPI, LangGraph, PyTorch (supersedes D6) | Owner asked for these, at minimal cost | Hosted page, paid APIs, cloud | approved by owner's instruction |

# Project rules (read PROGRESS.md and DECISIONS.md first)
Data analyst agent: question -> SQL -> run -> estimate whether the answer is wrong. Plan: PLAN.md.
Owner is a CS senior who must be able to defend every part. Explain each stage in plain language.

- Work one stage at a time; stop for approval after each.
- Split by database. No test database, gold SQL or correctness label in prompts, retrieval,
  features or tuning.
- Never invent results or tune toward a target. Report negative results.
- Don't claim something works without showing the command and its output.
- Never claim a technology, feature or dataset size that isn't in the repo.
- Generated SQL is untrusted: read-only, timeouts, row limits, injection tests.
- No secrets in Git. Pin dependencies.
- Ask before spending money, creating cloud resources or changing scope.
- Update PROGRESS.md and DECISIONS.md at the end of each session.

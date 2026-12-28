"""PyTorch logistic regression: P(answer is correct) from agreement and execution signals."""
import math
from pathlib import Path
import torch
from torch import nn

def features(tries, query, result, agreement):
    q = query.lower()
    rows = len(result["rows"]) if result else 0
    return [agreement, sum("result" in t for t in tries) / len(tries), float(result is not None),
            float(rows == 0), math.log1p(rows), len(q) / 500, q.count(" join ") / 3,
            float("group by" in q), float(q.count("select") > 1)]

def train(X, y, path):
    torch.manual_seed(0)
    X, y = torch.tensor(X), torch.tensor(y).float()
    model = nn.Linear(X.shape[1], 1)
    opt = torch.optim.Adam(model.parameters(), lr=0.05, weight_decay=0.01)
    for _ in range(500):
        opt.zero_grad()
        nn.functional.binary_cross_entropy_with_logits(model(X).squeeze(1), y).backward()
        opt.step()
    torch.save(model.state_dict(), path)

def predict(x, path):
    if not Path(path).exists():
        return None  # untrained: never show a made-up confidence
    model = nn.Linear(len(x), 1)
    model.load_state_dict(torch.load(path, weights_only=True))
    with torch.no_grad():
        return torch.sigmoid(model(torch.tensor(x))).item()

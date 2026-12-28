"""Fine-tune a Hugging Face encoder to predict whether SQL answers a question correctly."""
import torch
from transformers import AutoModelForSequenceClassification as Model, AutoTokenizer

def encode(tok, rows):
    return tok([r["q"] for r in rows], [r["sql"] for r in rows], truncation=True, max_length=512, padding=True, return_tensors="pt")

def train(rows, out, base="answerdotai/ModernBERT-base", epochs=3, batch=8):
    torch.manual_seed(0)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(base)
    model = Model.from_pretrained(base, num_labels=2).to(device).train()
    opt = torch.optim.AdamW(model.parameters(), lr=2e-5)
    for epoch in range(epochs):
        order = torch.randperm(len(rows)).tolist()
        total = 0
        for i in range(0, len(rows), batch):
            part = [rows[j] for j in order[i:i + batch]]
            loss = model(**encode(tok, part).to(device), labels=torch.tensor([r["y"] for r in part]).to(device)).loss
            opt.zero_grad(); loss.backward(); opt.step()
            total += loss.item() * len(part)
        print(f"epoch {epoch + 1} loss {total / len(rows):.4f}")
    model.save_pretrained(out); tok.save_pretrained(out)

def predict(rows, out, batch=16):
    tok, model = AutoTokenizer.from_pretrained(out), Model.from_pretrained(out).eval()
    scores = []
    with torch.no_grad():
        for i in range(0, len(rows), batch):
            scores += model(**encode(tok, rows[i:i + batch])).logits.softmax(-1)[:, 1].tolist()
    return scores

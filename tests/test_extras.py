import runpy
from transformers import BertConfig, BertForSequenceClassification, BertTokenizer
from app import transformer

def test_transformer_pipeline(tmp_path):
    """Tiny random model built locally: checks the code path, not model quality."""
    words = "[PAD] [UNK] [CLS] [SEP] [MASK] good bad select count".split()
    (tmp_path / "vocab.txt").write_text("\n".join(words))
    base, out = tmp_path / "base", tmp_path / "out"
    BertTokenizer(str(tmp_path / "vocab.txt")).save_pretrained(base)
    BertForSequenceClassification(BertConfig(vocab_size=len(words), hidden_size=16, num_hidden_layers=1,
        num_attention_heads=2, intermediate_size=32)).save_pretrained(base)
    rows = [{"q": "count", "sql": w, "y": int(w == "good")} for w in ["good", "bad"] * 8]
    transformer.train(rows, out, base=str(base), epochs=1)
    scores = transformer.predict(rows, out)
    assert len(scores) == 16 and all(0 <= s <= 1 for s in scores)

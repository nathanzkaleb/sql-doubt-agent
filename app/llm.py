import os, re
import httpx

def ollama(prompt):
    r = httpx.post(os.getenv("OLLAMA_URL", "http://localhost:11434") + "/api/chat", timeout=300, json={
        "model": os.getenv("MODEL", "qwen2.5-coder:7b"), "stream": False,
        "messages": [{"role": "user", "content": prompt}], "options": {"temperature": 0.7}})
    r.raise_for_status()
    return clean(r.json()["message"]["content"])

def clean(text):
    block = re.search(r"```(?:sql|sqlite)?\s*(.*?)```", text, re.S | re.I)
    return (block.group(1) if block else text).strip()

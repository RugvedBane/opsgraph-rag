# src/opsgraph/llm.py
import hashlib
import json
import os
import time
from pathlib import Path

import requests

URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-120b"
CACHE_FILE = Path(__file__).resolve().parents[2] / "artifacts" / "llm_cache.json"  # gitignored folder

_cache = json.loads(CACHE_FILE.read_text()) if CACHE_FILE.exists() else {}


def ask_groq(prompt, retries=6):
    key = hashlib.sha256(f"{MODEL}|{prompt}".encode()).hexdigest()
    if key in _cache:
        return _cache[key]

    for attempt in range(retries):
        r = requests.post(
            URL,
            headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
            json={"model": MODEL, "temperature": 0,
                  "messages": [{"role": "user", "content": prompt}]},
            timeout=60,
        )
        if r.status_code == 429:
            wait = float(r.headers.get("retry-after", 2 ** attempt * 2))
            print(f"rate limited, waiting {wait:.0f}s")
            time.sleep(wait)
            continue
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"]
        if text:
            _cache[key] = text
            CACHE_FILE.parent.mkdir(exist_ok=True)
            CACHE_FILE.write_text(json.dumps(_cache))
        return text

    raise RuntimeError("Groq still rate limited after retries")
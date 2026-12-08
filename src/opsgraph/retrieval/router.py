import os
import json
import requests

from opsgraph.config import ARTIFACTS_DIR

CACHE_PATH = ARTIFACTS_DIR / 'router_cache.json'

CUES = ["depend", "fail", "impact", "affect", "downstream", "upstream", "indirectly", "chain"]

def rule_router(query, entities):
    q = query.lower()
    return len(entities) >=2 or any(cue in q for cue in CUES)

def ask_groq(prompt):
    r = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
        json={"model": "openai/gpt-oss-120b", "temperature": 0,
              "messages": [{"role": "user", "content": prompt}]},
        timeout=30,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def llm_router(query, entities):
    cache = json.loads(CACHE_PATH.read_text()) if CACHE_PATH.exists() else {}
    if query in cache:
        return cache[query]

    prompt = f"""
    You route questions about an engineering organization's documents. Answer GRAPH if answering requires following relationships between several services, teams or incidents (dependencies, what is affected if something fails, chains of ownership or approval, comparing incidents across services). Answer TEXT if the answer is in a single document about one thing (who owns X, what a policy says, what an incident's root cause was). Reply with exactly one word: GRAPH or TEXT.
    Question: {query}
    """

    try:
        reply = ask_groq(prompt)
        word = (reply or "").strip().upper()
        if not word.startswith(("GRAPH", "TEXT")):
            raise ValueError(f'unexpected reply: {reply!r}')
        decision = word.startswith('GRAPH')
    except Exception:
        return rule_router(query, entities)

    cache[query] = decision
    ARTIFACTS_DIR.mkdir(exist_ok=True)
    CACHE_PATH.write_text(json.dumps(cache, indent=2))
    return decision

if __name__ == "__main__":
    tests = [
        ("Which team owns order-service?", ["svc_008"]),
        ("What stops working if auth-service goes down?", ["svc_001"]),
        ("How often are keys in secrets-vault rotated?", ["svc_018"]),
    ]
    for q, ents in tests:
        print("rule:", rule_router(q, ents), "| llm:", llm_router(q, ents), "|", q)
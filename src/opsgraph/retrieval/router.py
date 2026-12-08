import os
import json
import requests

from opsgraph.config import ARTIFACTS_DIR

CACHE_PATH = ARTIFACTS_DIR / 'router_cache.json'

CUES = ["depend", "fail", "impact", "affect", "downstream", "upstream", "indirectly", "chain"]

def rule_router(query, entities):
    q = query.lower()
    return len(entities) >=2 or any(cue in q for cue in CUES)

if __name__ == "__main__":
    tests = [
        ("Which team owns order-service?", ["svc_008"]),                                   # expect False
        ("How often are encryption keys in secrets-vault rotated?", ["svc_018"]),          # expect False
        ("If auth-service fails, which teams own the services that depend on it?", ["svc_001"]),  # expect True
        ("payments-api and auth-service: who approves?", ["svc_004", "svc_001"]),          # expect True (two entities)
    ]
    for q, ents in tests:
        print(rule_router(q, ents), "|", q)
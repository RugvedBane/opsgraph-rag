import json
from collections import defaultdict
from datetime import datetime

import sys
from opsgraph.config import RESULTS_DIR, TOP_K
from metrics import recall_at_k, reciprocal_rank
from opsgraph.ingest import load_corpus, load_questions
from opsgraph.retrieval.dense import DenseRetriever
from opsgraph.retrieval.sparse import SparseRetriever
from opsgraph.retrieval.hybrid import HybridRetriever
from opsgraph.retrieval.router import rule_router, llm_router

def run(retriever, split='dev'):

    questions = [q for q in load_questions(split) if q['gold_doc_ids']]
    rows = []
    for q in questions:
        results = retriever.search(q['question'], k=TOP_K, role=q["role"])
        retrieved = [doc_id for doc_id, score in results]
        rows.append({
            "id": q["id"],
            "type": q["type"],
            "subtype": q["subtype"],
            "recall": recall_at_k(retrieved, q["gold_doc_ids"], TOP_K),
            "rr": reciprocal_rank(retrieved, q["gold_doc_ids"]),
            "retrieved": retrieved,
            "gold": q["gold_doc_ids"],
        })
    return rows


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['type']].append(r)
        groups['ALL'].append(r)
    summary={}
    for name, rs in groups.items():
        summary[name] = {
            'n': len(rs),
            'recall@5': sum(r['recall'] for r in rs) / len(rs),
            'mrr': sum(r['rr'] for r in rs) / len(rs),
        }
    return summary

def leak_check(retriever, split='dev'):
    questions = [q for q in load_questions(split) if q['forbidden_doc_ids']]
    leaked = 0
    for q in questions:
        results = retriever.search(q['question'], k=TOP_K, role='engineer')
        retrieved = [doc_id for doc_id, score in results]
        if set(retrieved) & set(q["forbidden_doc_ids"]):
            leaked += 1

    return leaked, len(questions)

RETRIEVERS = {"dense": DenseRetriever, 
              "sparse": SparseRetriever, 
              "hybrid": HybridRetriever,
              'hybrid_clean': lambda docs: HybridRetriever(docs, exclude_superseded=True),
              "hybrid_graph": lambda docs: HybridRetriever(docs, exclude_superseded=True, use_graph=True),
              "hybrid_rule": lambda docs: HybridRetriever(docs, exclude_superseded=True, use_graph=True, router=rule_router, name="hybrid_rule"),
              "hybrid_llm": lambda docs: HybridRetriever(docs, exclude_superseded=True, use_graph=True, router=llm_router, name="hybrid_llm"),
}

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "dense"
    retriever = RETRIEVERS[name](load_corpus())
    rows = run(retriever)
    summary = summarize(rows)
    leaked, total = leak_check(retriever)
    print(f"unauthorized exposure: {leaked} of {total} questions")

    for group, s in summary.items():
        print(f"{group:22} n={s['n']:2}  recall@5={s['recall@5']:.2f}  mrr={s['mrr']:.2f}")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = RESULTS_DIR / f"{retriever.name}_{datetime.now():%Y%m%d_%H%M}.json"
    out.write_text(json.dumps({"retriever": retriever.name, "split": "dev",
                               "summary": summary, "rows": rows, "leaks": {"leaked": leaked, "checked": total},}, indent=2))
    print("saved", out)
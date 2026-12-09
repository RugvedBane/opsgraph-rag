import json
from collections import defaultdict
from datetime import datetime

import sys
import re
from opsgraph.config import RESULTS_DIR, TOP_K, GEN_K
from metrics import recall_at_k, reciprocal_rank
from opsgraph.ingest import load_corpus, load_questions
from opsgraph.retrieval.dense import DenseRetriever
from opsgraph.retrieval.sparse import SparseRetriever
from opsgraph.retrieval.hybrid import HybridRetriever
from opsgraph.retrieval.router import rule_router, llm_router
from opsgraph.generate import generate_answer, normalize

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


def answer_correct(gold, answer):
    ans = normalize(answer).lower()
    gold = gold if isinstance(gold, list) else [gold]
    parts = [p.strip() for g in gold
             for p in re.split(r"[,()]|->|lead:|\bfrom\b|^yes:", str(g), flags=re.I) if p.strip()]
    return all(normalize(p).lower() in ans for p in parts)


def run_generation(retriever, docs_by_id, split="dev"):
    rows = []
    for q in load_questions(split):
        r = generate_answer(q["question"], retriever, docs_by_id, role=q["role"], k=GEN_K)
        retrieved, cited = r["retrieved"], r["citations"]
        gold_ids, forbidden = q["gold_doc_ids"], q["forbidden_doc_ids"]
        answerable, abstained = q["answerable"], r["abstained"]
        top5 = retrieved[:TOP_K]

        rows.append({
            "id": q["id"], "type": q["type"], "subtype": q["subtype"], "role": q["role"],
            "answerable": answerable,
            "question": q["question"], "gold_answer": q["gold_answer"], "answer": r["answer"],
            "abstained": abstained,
            "correct": answerable and not abstained and answer_correct(q["gold_answer"], r["answer"]),
            "false_abstain": answerable and abstained and bool(set(gold_ids) & set(retrieved)),
            "correct_abstain": (not answerable) and abstained,
            "cite_valid": (not abstained) and bool(cited) and not r["invalid_citations"],
            "cite_hit": answerable and (not abstained) and bool(set(cited) & set(gold_ids)),
            "leak": any(f in retrieved or f in cited or f in r["answer"] for f in forbidden),
            "recall": recall_at_k(top5, gold_ids, TOP_K) if gold_ids else None,
            "rr": reciprocal_rank(top5, gold_ids) if gold_ids else None, 
            "retrieved": retrieved, "citations": cited, "gold": gold_ids,
        })
    return rows


def _rate(n, d):
    return n / d if d else None


def summarize_generation(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["type"]].append(r)
        groups["ALL"].append(r)
    summary = {}
    for name, rs in groups.items():
        ans = [r for r in rs if r["answerable"]]
        unans = [r for r in rs if not r["answerable"]]
        answered = [r for r in rs if not r["abstained"]]
        scored = [r for r in rs if r["recall"] is not None]
        summary[name] = {
            "n": len(rs), "n_answerable": len(ans), "n_unanswerable": len(unans),
            "recall@5": _rate(sum(r["recall"] for r in scored), len(scored)),
            "mrr": _rate(sum(r["rr"] for r in scored), len(scored)),
            "answer_correct": _rate(sum(r["correct"] for r in ans), len(ans)),
            "false_abstain": _rate(sum(r["false_abstain"] for r in ans), len(ans)),
            "correct_abstain": _rate(sum(r["correct_abstain"] for r in unans), len(unans)),
            "cite_valid": _rate(sum(r["cite_valid"] for r in answered), len(answered)),
            "cite_hit": _rate(sum(r["cite_hit"] for r in ans), len(ans)),
            "leaks": sum(r["leak"] for r in rs),
        }
    return summary


def _fmt(x):
    return "  n/a" if x is None else f"{x:5.2f}"


if __name__ == "__main__":
    split = "test" if "--test" in sys.argv else "dev"
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    name = args[0] if args else "dense"
    gen_mode = "--gen" in sys.argv

    docs = load_corpus()
    retriever = RETRIEVERS[name](docs)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = f"{datetime.now():%Y%m%d_%H%M}"
    print(f"split: {split} | retriever: {retriever.name} | generation: {gen_mode}")

    if not gen_mode:
        rows = run(retriever, split)
        summary = summarize(rows)
        leaked, total = leak_check(retriever, split)
        print(f"unauthorized exposure: {leaked} of {total} questions")
        for group, s in summary.items():
            print(f"{group:22} n={s['n']:2}  recall@5={s['recall@5']:.2f}  mrr={s['mrr']:.2f}")
        out = RESULTS_DIR / f"{retriever.name}_{split}_{stamp}.json"
        out.write_text(json.dumps({"retriever": retriever.name, "split": split,
                                   "summary": summary, "rows": rows,
                                   "leaks": {"leaked": leaked, "checked": total}}, indent=2))
    else:
        docs_by_id = {d["id"]: d for d in docs}
        rows = run_generation(retriever, docs_by_id, split)
        summary = summarize_generation(rows)
        print(f"{'group':14}{'n':>3} {'rec@5':>6}{'mrr':>6}{'correct':>8}{'falseAb':>8}"
              f"{'corrAb':>7}{'citeOK':>7}{'citeHit':>8}{'leaks':>6}")
        for g, s in summary.items():
            print(f"{g:14}{s['n']:>3} {_fmt(s['recall@5'])}{_fmt(s['mrr'])} {_fmt(s['answer_correct'])}"
                  f"   {_fmt(s['false_abstain'])} {_fmt(s['correct_abstain'])}{_fmt(s['cite_valid'])}"
                  f"   {_fmt(s['cite_hit'])}{s['leaks']:>6}")
        print("\nFAILURES TO READ BY HAND:")
        for r in rows:
            bad = (r["answerable"] and not r["correct"]) or (not r["answerable"] and not r["abstained"]) or r["leak"]
            if bad:
                print(f"- {r['id']} [{r['type']}] {r['question']}\n    gold: {r['gold_answer']}\n    got:  {r['answer']}")
        out = RESULTS_DIR / f"{retriever.name}_gen_{split}_{stamp}.json"
        out.write_text(json.dumps({"retriever": retriever.name, "split": split, "mode": "generation",
                                   "summary": summary, "rows": rows}, indent=2))
    print("saved", out)
def recall_at_k(retrieved_ids, gold_ids, k=5):
    top = retrieved_ids[:k]
    found = [g for g in gold_ids if g in top]
    return len(found) / len(gold_ids)


def reciprocal_rank(retrieved_ids, gold_ids):
    for rank, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in gold_ids:
            return 1 / rank

    return 0.0
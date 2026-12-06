def rrf(rankings, k=60):
    """rankings: a list of ranked lists of doc_ids, best first.
    Returns [(doc_id, score)], best first."""

    scores = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
                scores[doc_id] = scores.get(doc_id, 0) + 1 / (k + rank)

    return sorted(scores.items(), key=lambda item: item[1], reverse=True)

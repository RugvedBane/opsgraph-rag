import re
from rank_bm25 import BM25Okapi
from opsgraph.ingest import load_corpus

def tokenizer(text):

    return re.findall(r'[a-z0-9_-]+', text.lower())


class SparseRetriever:
    name='sparse'

    def __init__(self, docs):
        self.doc_ids = [d['id'] for d in docs]
        tokenized = [tokenizer(d['text']) for d in docs]
        self.BM25 = BM25Okapi(tokenized)

    def search(self, query, k=5, role=None):

        scores = self.BM25.get_scores(tokenizer(query))
        top = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]

        return [(self.doc_ids[i], float(scores[i])) for i in top]


if __name__ == "__main__":
    docs = load_corpus()
    titles = {d["id"]: d["title"] for d in docs}
    retriever = SparseRetriever(docs)
    for question in ["Which team owns auth-service?", "What was the root cause of INC-108?"]:
        print("\n" + question)
        for doc_id, score in retriever.search(question):
            print(f"  {score:.3f}  {doc_id:10}  {titles[doc_id]}")
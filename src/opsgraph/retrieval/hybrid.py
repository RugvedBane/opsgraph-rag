from opsgraph.retrieval.dense import DenseRetriever
from opsgraph.retrieval.sparse import SparseRetriever
from opsgraph.retrieval.fusion import rrf


class HybridRetriever:
    

    def __init__(self, docs, pool=20, exclude_superseded=False):
        self.dense = DenseRetriever(docs)
        self.sparse = SparseRetriever(docs)
        self.pool = pool
        self.status_by_id = {d['id']: d['status'] for d in docs}
        self.exclude_superseded = exclude_superseded
        self.name = 'hybrid_clean' if exclude_superseded else 'hybrid'

    def search(self, query, k=5):
        dense_results = self.dense.search(query, k=self.pool)
        sparse_results = self.sparse.search(query, k=self.pool)

        dense_ids = [doc_id for doc_id, _ in dense_results]
        sparse_ids = [doc_id for doc_id, _ in sparse_results]

        if self.exclude_superseded:
            dense_ids = [i for i in dense_ids if self.status_by_id[i] != 'superseded']
            sparse_ids = [i for i in sparse_ids if self.status_by_id[i] != 'superseded']

        fused = rrf([dense_ids, sparse_ids])
        return fused[:k]
    

if __name__ == "__main__":
    from opsgraph.ingest import load_corpus
    docs = load_corpus()
    titles = {d["id"]: d["title"] for d in docs}
    retriever = HybridRetriever(docs)
    print(retriever.search("Which team owns auth-service?"))
    for doc_id, score in retriever.search("What was the root cause of INC-108?"):
        print(f"{score:.4f}  {doc_id:10}  {titles[doc_id]}")
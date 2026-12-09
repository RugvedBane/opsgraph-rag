from opsgraph.retrieval.dense import DenseRetriever
from opsgraph.retrieval.sparse import SparseRetriever
from opsgraph.retrieval.graph_retriever import GraphRetriever
from opsgraph.access import ROLE_ACCESS, allowed_doc_ids
from opsgraph.retrieval.fusion import rrf


class HybridRetriever:
    

    def __init__(self, docs, pool=20, graph_pool=40, exclude_superseded=False, use_graph=False, router=None, name=None, graph_weight=3.0):
        self.dense = DenseRetriever(docs)
        self.sparse = SparseRetriever(docs)
        self.pool = pool
        self.status_by_id = {d['id']: d['status'] for d in docs}
        self.exclude_superseded = exclude_superseded
        self.graph_pool = graph_pool
        self.graph_weight = graph_weight
        if use_graph:
            self.name = 'hybrid_graph'
        elif exclude_superseded:
            self.name = 'hybrid_clean'
        else:
            self.name = 'hybrid'
        self.router = router
        if name:
            self.name = name
        self.allowed = {role: allowed_doc_ids(docs, role) for role in ROLE_ACCESS}
        self.use_graph = use_graph
        self.graph = GraphRetriever() if use_graph else None

    def search(self, query, k=5, role='engineer'):
        dense_results = self.dense.search(query, k=self.pool)
        sparse_results = self.sparse.search(query, k=self.pool)
        allowed = self.allowed[role]

        dense_ids = [doc_id for doc_id, _ in dense_results]
        sparse_ids = [doc_id for doc_id, _ in sparse_results]

        dense_ids = [i for i in dense_ids if i in allowed]
        sparse_ids = [i for i in sparse_ids if i in allowed]

        graph_ids = []
        if self.use_graph:
            entities  = self.graph.find_entities(query)
            if self.router is None or self.router(query, entities):
                hops = self.graph.walk(entities)
                sorted_hop = sorted(hops, key=hops.get)
                graph_ids = sorted_hop[:self.graph_pool] # temperarily changed it to 40 since some gold documents were ranked 22, 24, 28.

        graph_ids = [i for i in graph_ids if i in allowed]

        if self.exclude_superseded:
            dense_ids = [i for i in dense_ids if self.status_by_id[i] != 'superseded']
            sparse_ids = [i for i in sparse_ids if self.status_by_id[i] != 'superseded']
            graph_ids = [i for i in graph_ids if self.status_by_id[i] != 'superseded']

        fused = rrf([dense_ids, sparse_ids, graph_ids], weights=[1.0, 1.0, self.graph_weight])
        return fused[:k]
    

if __name__ == "__main__":
    from opsgraph.ingest import load_corpus
    docs = load_corpus()
    titles = {d["id"]: d["title"] for d in docs}
    retriever = HybridRetriever(docs)
    q = "What was the root cause of INC-108?"
    for role in ["engineer", "security"]:
        print(f"\n{role}:")
        for doc_id, score in retriever.search(q, role=role):
            print(f"  {score:.4f}  {doc_id:10}  {titles[doc_id]}")
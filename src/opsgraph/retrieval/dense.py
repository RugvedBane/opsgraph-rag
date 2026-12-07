import faiss
import numpy as np
import sys
from sentence_transformers import SentenceTransformer

from opsgraph.config import EMBED_MODEL
from opsgraph.ingest import load_corpus

class DenseRetriever:
    name='dense'

    def __init__(self, docs):
        self.doc_ids = [d['id'] for d in docs]
        self.model = SentenceTransformer(EMBED_MODEL)

        texts = [d['text'] for d in docs]
        vectors = self.model.encode(texts, normalize_embeddings=True)

        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(np.asarray(vectors, dtype='float32'))


    def search(self, query, k=5, role=None):
        q = self.model.encode([query], normalize_embeddings=True)
        scores, positions = self.index.search(np.asarray(q, dtype='float32'), k)
        return [(self.doc_ids[i], float(s)) for i, s in zip(positions[0], scores[0])]


if __name__ == '__main__':

    docs = load_corpus()
    titles = {d['id']: d['title'] for d in docs}
    retriever = DenseRetriever(docs)
    for question in ['which team owns the auth-service?', 'who approves tier-1 releases?']:
        print('\n' + question)
        for doc_id, score in retriever.search(question):
            print(f"{score:.3f} {doc_id:10} {titles[doc_id]}")


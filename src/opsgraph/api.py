from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from opsgraph.access import ROLE_ACCESS
from opsgraph.config import GEN_K
from opsgraph.generate import generate_answer
from opsgraph.ingest import load_corpus
from opsgraph.retrieval.hybrid import HybridRetriever
from opsgraph.retrieval.router import rule_router

app = FastAPI(title="opsgraph-rag")

docs = load_corpus()
docs_by_id = {d["id"]: d for d in docs}
retriever = HybridRetriever(docs, exclude_superseded=True, use_graph=True,
                            router=rule_router, name="hybrid_rule")


class Ask(BaseModel):
    question: str
    role: str = "engineer"


@app.post("/ask")
def ask(req: Ask):
    if req.role not in ROLE_ACCESS:
        raise HTTPException(400, f"role must be one of {list(ROLE_ACCESS)}")
    r = generate_answer(req.question, retriever, docs_by_id, role=req.role, k=GEN_K)
    r["sources"] = [{"id": i, "title": docs_by_id[i]["title"]} for i in r["retrieved"]]
    return r
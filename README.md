# opsgraph-rag

> A graph-enhanced hybrid RAG system for engineering knowledge retrieval, combining dense search, BM25, graph traversal, and role-based access control.

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

[Live Demo](https://opsgraph-rag.streamlit.app/) · [Technical Documentation](docs/TECHNICAL.md) · [Architecture Diagram](https://gitdiagram.com/rugvedbane/opsgraph-rag)



## System in Action

A walkthrough of opsgraph-rag's retrieval workflow, showcasing hybrid search, graph-based dependency reasoning, role-based access control, and source citations.

<p><sub><i>Note: The recording is sped up at selected points to keep the walkthrough concise.</i></sub></p>

<div align="center">
  <video src="https://github.com/user-attachments/assets/809943d2-ca5d-422b-b1fb-e4541dbdfe05" controls width="100%"></video>
</div>

---

## Overview

Engineering knowledge is rarely isolated to a single document. Understanding why a service failed, which systems depend on it, who owns those systems, or what an incident affected often requires connecting information scattered across multiple sources.

This is the problem I explored with `opsgraph-rag`.

I built a retrieval system around a fictional engineering organization to investigate how hybrid retrieval, graph relationships, and role-based access control can work together. Rather than treating every query the same way, the system can route queries to graph retrieval when relationships matter, combine retrieval signals using weighted RRF, and restrict results based on the requesting user's role.

The corpus consists of 128 Markdown documents, 124 of which were rewritten into natural prose using an LLM while preserving their underlying facts. This makes the dataset relatively clean and consistent compared with real-world engineering documentation, which often contains outdated information, inconsistent terminology, incomplete records, and conflicting content. As a result, the current evaluation does not fully capture the challenges of retrieving information from noisy production documentation.

I also wanted to measure whether these components actually improve retrieval and whether the system can avoid exposing documents that a user should not access.

The result is a RAG system with separate retrieval and generation evaluations, explicit security checks, citation validation, and abstention behavior.

## What It Can Do

| Component | Implementation |
|---|---|
| Dense retrieval | MiniLM embeddings + FAISS |
| Sparse retrieval | BM25 keyword search |
| Graph retrieval | NetworkX relationship traversal |
| Query routing | Rule-based and LLM-based |
| Rank fusion | Weighted Reciprocal Rank Fusion |
| Access control | Role-based document allowlists |
| Answer generation | GPT-OSS-120B via Groq |
| Citation validation | Retrieved-context citation verification |
| Abstention | Explicit `NO_ANSWER` behavior |
| Evaluation | Retrieval, generation, and security metrics |

## Architecture

The retrieval pipeline follows these steps:

1. **Ingestion:** Loads Markdown documents and their metadata.
2. **Access filtering:** Filters candidate documents according to the requesting role.
3. **Retrieval:** Runs dense and sparse retrieval, with graph retrieval activated when required.
4. **Fusion:** Combines candidate rankings using weighted Reciprocal Rank Fusion.
5. **Generation:** Produces an answer using the retrieved context.
6. **Validation:** Checks citations and evaluates abstention and unauthorized exposure.

[![Architecture Diagram](https://gitdiagram.com/diagram-badge.svg)](https://gitdiagram.com/rugvedbane/opsgraph-rag)

For the implementation details, see [Technical Documentation](docs/TECHNICAL.md).

## Evaluation

I evaluated the system using separate development and held-out test splits, each containing 30 questions.

### Held-out Retrieval Results

| Configuration | Recall@5 | MRR | Multi-hop Recall@5 |
|---|---:|---:|---:|
| Dense | 0.71 | 0.68 | 0.50 |
| Sparse (BM25) | 0.54 | 0.61 | 0.33 |
| Hybrid | 0.67 | 0.64 | 0.40 |
| Hybrid + Graph | 0.81 | **0.93** | 0.71 |
| **Hybrid + Graph + Router** | **0.81** | 0.90 | **0.71** |

### Answer Generation Results

Using the hybrid + graph + router configuration:

| Metric | Development | Test |
|---|---:|---:|
| Answer correctness | 0.86 | 0.76 |
| Single-hop correctness | 1.00 | 1.00 |
| Multi-hop correctness | 0.70 | 0.60 |
| Citation validity | 1.00 | 1.00 |
| Correct abstention | 1.00 | 1.00 |
| Unauthorized exposure | 0 | 0 |

### What I Learned From the Results

- Graph retrieval improved multi-hop retrieval compared with standalone dense and sparse baselines.
- Query routing helped improve permission-restricted retrieval compared with always enabling graph retrieval.
- Role-aware hybrid configurations recorded zero unauthorized exposure in the evaluated test cases.
- Citation validation and correct abstention achieved perfect scores on both evaluation splits.
- Multi-hop answer generation is still a weak point, with test correctness at 0.60.

**Evaluation note:** The corpus and questions are synthetic, and each split contains only 30 questions. These results should not be treated as production-scale benchmarks. Standalone dense and sparse baselines do not implement role-based filtering, so their exposure results are not directly comparable to the role-aware hybrid configurations.

## Strengths and Limitations

### Strengths

- Combines semantic, lexical, and graph-based retrieval.
- Supports adaptive graph retrieval through query routing.
- Applies role-based filtering before fusion and generation.
- Includes citation validation and explicit abstention.
- Uses separate development and held-out test evaluation.
- Provides both a Streamlit interface and a FastAPI endpoint.

### Limitations

I also wanted to document what the current implementation does not solve.

- **Synthetic corpus:** The dataset is small and generated from controlled organizational data.
- **Limited evaluation size:** Each evaluation split contains only 30 questions.
- **Multi-hop answer quality:** Test multi-hop answer correctness is currently 0.60.
- **Heuristic evaluation:** String-based answer matching can misclassify semantically equivalent responses.
- **No conversational memory:** The application currently handles individual queries.
- **Separate interfaces:** Streamlit invokes the Python pipeline directly instead of communicating through FastAPI.

These limitations are discussed in more detail in the [technical documentation](docs/TECHNICAL.md).

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.11 |
| Embeddings | Sentence Transformers |
| Vector search | FAISS |
| Keyword retrieval | BM25 |
| Graph processing | NetworkX |
| Rank fusion | Weighted RRF |
| LLM | GPT-OSS-120B via Groq |
| API | FastAPI, Pydantic |
| Frontend | Streamlit |
| Evaluation | Custom Python evaluation harness |

## Project Structure

```text
opsgraph-rag/
├── data/
│   ├── corpus/
│   ├── eval/
│   └── raw/
├── docs/
│   └── TECHNICAL.md
├── eval/
│   ├── metrics.py
│   ├── run_eval.py
│   └── results/
├── src/
│   └── opsgraph/
│       ├── retrieval/
│       ├── access.py
│       ├── api.py
│       ├── config.py
│       ├── generate.py
│       ├── graph.py
│       ├── ingest.py
│       └── llm.py
├── app.py
├── requirements.txt
└── pyproject.toml
```

## Documentation

The main README covers the project overview, architecture, evaluation highlights, and limitations.

For a deeper technical breakdown, see:

**[Technical Documentation](docs/TECHNICAL.md)**

It covers the retrieval implementations, graph construction, access control, generation pipeline, evaluation methodology, engineering decisions, installation, and usage.

## License

This project is licensed under the [MIT License](LICENSE).
# opsgraph-rag

> A graph-enhanced hybrid RAG system for engineering knowledge retrieval, with role-based access control, grounded generation, and explicit security evaluation.

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

[**Live Demo**](https://opsgraph-rag.streamlit.app/) · [**Technical Documentation**](docs/TECHNICAL.md) · [**Architecture Diagram**](https://gitdiagram.com/rugvedbane/opsgraph-rag)

---

## Overview

`opsgraph-rag` is a retrieval-augmented generation system designed to answer operational questions about a fictional engineering organization.

Unlike a conventional RAG pipeline that relies entirely on semantic similarity, it combines dense retrieval, sparse keyword search, and graph-based retrieval to handle both direct questions and questions involving relationships between services, teams, dependencies, and incidents.

The system also incorporates role-based document filtering, query routing, grounded answer generation, citation validation, and evidence-based abstention.

**The central idea:** retrieval quality alone is not enough. A useful engineering knowledge system must also retrieve relevant evidence, respect document permissions, and avoid answering when sufficient evidence is unavailable.

## Key Capabilities

| Capability | Implementation |
|---|---|
| Dense retrieval | MiniLM embeddings + FAISS |
| Sparse retrieval | BM25 keyword search |
| Graph retrieval | NetworkX relationship traversal |
| Query routing | Rule-based and LLM-based routers |
| Rank fusion | Weighted Reciprocal Rank Fusion |
| Access control | Role-based document allowlists |
| Grounded generation | Groq-hosted LLM |
| Citation validation | Retrieved-context citation verification |
| Abstention | Explicit `NO_ANSWER` behavior |
| Evaluation | Retrieval, generation, and security metrics |

## Architecture

The system follows a retrieval-to-generation pipeline:

1. **Ingestion:** Loads Markdown knowledge documents and structured organizational data.
2. **Access filtering:** Restricts candidate documents according to the requesting role.
3. **Retrieval:** Runs dense and sparse retrieval, with graph retrieval activated by the query router.
4. **Fusion:** Combines candidate rankings using weighted Reciprocal Rank Fusion.
5. **Generation:** Produces an answer grounded in the retrieved documents.
6. **Validation:** Checks citations and records abstention and unauthorized exposure metrics.

[![Architecture Diagram](https://gitdiagram.com/diagram-badge.svg)](https://gitdiagram.com/rugvedbane/opsgraph-rag)

For implementation details, see [Technical Documentation](docs/TECHNICAL.md).

## Evaluation

The system was evaluated using separate development and held-out test splits, each containing 30 questions.

### Held-out retrieval results

| Configuration | Recall@5 | MRR | Multi-hop Recall@5 |
|---|---:|---:|---:|
| Dense | 0.71 | 0.68 | 0.50 |
| Sparse (BM25) | 0.54 | 0.61 | 0.33 |
| Hybrid | 0.67 | 0.64 | 0.40 |
| Hybrid + Graph | 0.81 | **0.93** | 0.71 |
| **Hybrid + Graph + Router** | **0.81** | 0.90 | **0.71** |

### Answer generation results

Using the hybrid + graph + router configuration:

| Metric | Development | Test |
|---|---:|---:|
| Answer correctness | 0.86 | 0.76 |
| Single-hop correctness | 1.00 | 1.00 |
| Multi-hop correctness | 0.70 | 0.60 |
| Citation validity | 1.00 | 1.00 |
| Correct abstention | 1.00 | 1.00 |
| Unauthorized exposure | 0 | 0 |

**Important:** These are results from a small synthetic evaluation dataset, not production-scale benchmarks. Standalone dense and sparse baselines do not implement role-based filtering; their exposure results should not be interpreted as the behavior of the role-aware pipeline.

### Key Findings

- Graph retrieval improved multi-hop retrieval over standalone dense and sparse baselines.
- Query routing improved permission-restricted retrieval compared with always enabling graph retrieval.
- Role-aware hybrid configurations recorded no unauthorized exposure in the evaluated test cases.
- Citation validation and correct abstention achieved perfect scores on both evaluation splits.
- Multi-hop answer generation remains weaker than single-hop generation.

## Strengths and Limitations

### Strengths

- **Complementary retrieval:** Combines semantic, lexical, and relational retrieval signals.
- **Adaptive retrieval:** Uses query routing to avoid unnecessary graph expansion.
- **Security-aware design:** Applies role-specific document filtering before fusion and generation.
- **Grounded responses:** Requires source citations and supports explicit abstention.
- **Reproducible evaluation:** Separates development and held-out test evaluation.
- **Multiple interfaces:** Provides a Streamlit application and an independent FastAPI endpoint.

### Limitations

- **Synthetic corpus:** The dataset is small, structured, and generated from controlled organizational data.
- **Limited evaluation size:** Each split contains only 30 questions.
- **Multi-hop answer quality:** Held-out multi-hop answer correctness is 0.60.
- **Heuristic evaluation:** String-based answer matching can misclassify semantically equivalent responses.
- **No conversational memory:** The current application handles individual queries rather than maintaining conversation history.
- **Separate interfaces:** Streamlit currently invokes the Python pipeline directly instead of communicating through FastAPI.

These limitations are documented alongside the evaluation methodology in the [technical documentation](docs/TECHNICAL.md).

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

## Project Documentation

For a deeper look into the implementation:

- [Technical Documentation](docs/TECHNICAL.md) — retrieval architecture, graph construction, access control, generation, evaluation methodology, engineering decisions, installation, and usage.
- [Source Code](src/opsgraph/) — core retrieval and generation implementation.
- [Evaluation Harness](eval/) — retrieval and answer-generation evaluation.

## License

This project is licensed under the [MIT License](LICENSE).
# opsgraph-rag

Hybrid and graph retrieval with grounded question answering over
synthetic engineering-organization data. Built with role-based access
control and an evaluation pipeline that treats unauthorized information
exposure as a first-class metric.

> **Status:** Under active development. The Streamlit frontend and
> FastAPI backend are implemented. Frontend-backend integration and
> deployment are planned.

## Overview

`opsgraph-rag` is a retrieval-augmented generation (RAG) system designed
for engineering operations knowledge.

It combines dense semantic retrieval, sparse keyword retrieval, and
graph-based multi-hop retrieval to answer questions involving services,
teams, dependencies, incidents, runbooks, ownership, and policies.

Unlike a basic RAG pipeline, the system applies role-based access
control before retrieval results are fused and passed to the language
model. It also evaluates retrieval quality, answer correctness, citation
validity, abstention behavior, and unauthorized information exposure.

## Key Features

-   **Hybrid retrieval:** Combines FAISS-based dense retrieval and BM25
    keyword retrieval.
-   **Graph retrieval:** Uses NetworkX to traverse relationships between
    teams, services, dependencies, and incidents.
-   **Query routing:** Routes questions through a rule-based router; an
    LLM-based router is also implemented.
-   **Reciprocal Rank Fusion:** Combines retrieval results using
    weighted RRF.
-   **Role-based access control:** Filters documents according to the
    requesting user's role before retrieval fusion.
-   **Grounded generation:** Generates answers using retrieved context
    and source citations.
-   **Abstention:** Returns `NO_ANSWER` when the available context is
    insufficient.
-   **Evaluation:** Measures retrieval quality, generation quality,
    citation validity, abstention behavior, and unauthorized exposure.

## Architecture

``` text
                         User Query
                              |
                              v
                       Query Router
                              |
                 +------------+------------+
                 |            |            |
                 v            v            v
             Dense         Sparse        Graph
           Retrieval     Retrieval     Retrieval
             FAISS         BM25         NetworkX
                 |            |            |
                 +------------+------------+
                              |
                              v
                    Role-Based Filtering
                              |
                              v
                   Reciprocal Rank Fusion
                              |
                              v
                    Top-K Context Selection
                              |
                              v
                       LLM Generation
                              |
                    +---------+---------+
                    |                   |
                    v                   v
                 Answer             Citations
                    |                   |
                    +---------+---------+
                              |
                              v
                       Final Response
```

### Retrieval Pipeline

#### 1. Dense retrieval

Uses `sentence-transformers/all-MiniLM-L6-v2` to generate normalized
document embeddings. FAISS `IndexFlatIP` performs inner-product
similarity search.

#### 2. Sparse retrieval

Uses BM25 through `rank_bm25` to retrieve documents based on keyword
relevance.

#### 3. Graph retrieval

Uses NetworkX to traverse relationships between services, teams, and
incidents.

The graph supports relationships such as:

-   `owned_by`
-   `depends_on`
-   `affected_by`

Traversal is undirected and limited to two hops. Incident-related edges
receive an additional traversal cost.

#### 4. Query routing

A rule-based router determines when graph retrieval is useful. An
LLM-based router is also implemented as an alternative.

#### 5. Fusion

Retrieval results are combined using weighted Reciprocal Rank Fusion
(RRF).

  Retriever     Weight
  ----------- --------
  Dense              1
  Sparse             1
  Graph              3

Superseded documents are excluded before retrieval fusion.

#### 6. Generation

The system uses `openai/gpt-oss-120b` through Groq with temperature set
to `0`.

The generator receives the top 8 context documents and produces a
grounded answer with bracket-style citations. Citations are parsed and
validated against the retrieved context.

## Access Control

Access control is applied before retrieval results are fused.

  Role         Accessible documents
  ------------ ----------------------------
  `engineer`   `general`
  `security`   `general`, `security_only`

This prevents unauthorized documents from entering the generation
context.

Unauthorized exposure is evaluated separately from retrieval relevance.
A system that retrieves relevant information but exposes restricted
documents is not considered successful.

## Dataset

The project uses a synthetic engineering-organization corpus containing
128 documents.

  Document type              Count
  ---------------------- ---------
  Service descriptions          25
  Runbooks                      37
  Ownership records             25
  Incident reports              20
  Policies                      15
  Team handbooks                 6
  **Total**                **128**

124 documents were rewritten into natural prose using an LLM, followed
by checks to ensure that required facts were preserved. The remaining 4
retain template wording.

Questions, gold document references, gold answers, and forbidden
document references are generated from the same structured source.

The evaluation dataset is divided into:

  Question category         Questions
  ----------------------- -----------
  Single-hop                        8
  Multi-hop                        10
  Permission-restricted             6
  Unanswerable                      6
  **Total**                    **30**

Retrieval metrics are calculated on the 21 questions with gold document
references.

## Evaluation

The evaluation pipeline measures both retrieval and generation
performance.

### Retrieval metrics

-   **Recall@K:** Whether relevant documents appear in the top K
    retrieved results.
-   **MRR:** Mean Reciprocal Rank, measuring how highly the first
    relevant document is ranked.
-   **Multi-hop Recall:** Retrieval recall on questions requiring
    information across multiple linked documents.
-   **Permission-restricted Recall:** Retrieval recall on questions
    involving restricted documents.
-   **Unauthorized Exposure:** Whether restricted documents are exposed
    to an unauthorized role.

### Test Retrieval Results

  ------------------------------------------------------------------------------
  Retriever       Recall@5          MRR    Multi-hop   Permission   Unauthorized
                                              Recall       Recall       Exposure
  ----------- ------------ ------------ ------------ ------------ --------------
  Dense               0.71         0.68         0.50         1.00            3/3

  Sparse              0.54         0.61         0.33         1.00            3/3

  Hybrid              0.67         0.64         0.40         1.00            0/3

  Hybrid +            0.81         0.93         0.71         0.67            0/3
  Graph                                                           

  Hybrid +        **0.81**         0.90     **0.71**     **1.00**        **0/3**
  Graph +                                                         
  Router                                                          
  ------------------------------------------------------------------------------

The dense and sparse baselines are unfiltered baselines, which explains
their unauthorized exposure.

### Development Retrieval Results

  Retriever                   Recall@5    MRR   Multi-hop Recall
  ------------------------- ---------- ------ ------------------
  Dense                           0.63   0.56               0.42
  Sparse                          0.62   0.56               0.30
  Hybrid                          0.72   0.52               0.52
  Hybrid + Graph                  0.79   0.75               0.77
  Hybrid + Graph + Router     **0.84**   0.72           **0.77**

### Generation Results

The following results use the hybrid + graph + router configuration.

  Metric                     Development   Test
  ------------------------ ------------- ------
  Answer correctness                0.86   0.76
  Single-hop correctness            1.00   1.00
  Multi-hop correctness             0.70   0.60
  False abstain                     0.14   0.19
  Correct abstain                   1.00   1.00
  Citation validity                 1.00   1.00
  Cited gold document               0.86   0.81
  Unauthorized exposure              0/0    0/0

**Metric notes:**

-   Answer correctness is evaluated using a heuristic string-based
    matcher.
-   False abstain counts answerable questions where the system abstained
    despite retrieving at least one gold document.
-   Correct abstain measures whether the system correctly refuses
    unanswerable questions.
-   Citation validity checks that generated citations exist in the
    retrieved context.
-   Unauthorized exposure checks retrieved documents, cited documents,
    and generated answers for restricted information.

One test answer was manually identified as semantically correct despite
a string-matching false negative. The reported score remains the
official automated evaluation result because the evaluation code was not
changed.

## Key Findings

### 1. Graph retrieval improves multi-hop retrieval

On the test set, multi-hop recall increased from 0.33--0.50 for the
individual baselines to 0.71 with graph retrieval.

### 2. Graph retrieval alone can hurt access-controlled retrieval

Applying graph retrieval indiscriminately reduced permission-restricted
recall to 0.67. Adding query routing restored it to 1.00.

### 3. Graph retrieval benefits from higher fusion weight

A graph weight of 3, combined with a top-8 generation context, improved
multi-hop answer correctness during development experiments.

### 4. Corpus quality affects retrieval evaluation

The initial template-written corpus inflated BM25 performance. After
rewriting most documents into natural prose, development MRR for the
final retriever decreased from 0.82 to 0.72. All reported results use
the rewritten corpus.

### 5. Some failures are retrieval limitations rather than generation failures

Certain multi-hop questions require several linked documents. When one
of those documents is missing from the retrieved context, the generator
correctly abstains instead of inventing an answer.

## Limitations

-   The corpus and evaluation dataset are relatively small and
    synthetic.
-   Multi-hop questions involving reverse dependency relationships,
    ownership, and incident or release approval can require documents
    that are not retrieved.
-   Small metric differences may be noisy due to the limited evaluation
    size.
-   Hyperparameter tuning was performed on the development set; the test
    set was evaluated once after tuning.
-   Answer correctness uses heuristic string matching, which can mark
    valid paraphrases as incorrect.
-   The rule-based router is manually defined and may not generalize to
    unseen query patterns.
-   Unauthorized exposure is currently evaluated through metrics;
    dedicated automated access-control tests are still needed.
-   The system currently supports single-turn question answering without
    conversational memory.

## Roadmap

-   [ ] Improve reverse dependency expansion and ownership traversal.
-   [ ] Rank graph-retrieved documents using edge-type-specific
    relevance rather than a fixed traversal offset.
-   [ ] Evaluate cross-encoder reranking.
-   [ ] Add automated tests for retrieval and access-control behavior.
-   [ ] Add LLM-based answer correctness evaluation.
-   [ ] Expand the corpus and evaluation dataset.
-   [ ] Integrate the Streamlit frontend with the FastAPI backend.
-   [ ] Deploy the frontend and backend.

## Getting Started

### Requirements

-   Python 3.11
-   Groq API key

### Installation

``` bash
git clone https://github.com/RugvedBane/opsgraph-rag.git
cd opsgraph-rag

python -m venv .venv
```

Activate the environment:

**Windows**

``` powershell
.venv\Scripts\activate
```

**Linux / macOS**

``` bash
source .venv/bin/activate
```

Install dependencies:

``` bash
pip install -r requirements.txt
pip install -e .
```

Configure environment variables:

``` bash
cp .env.example .env
```

Add your Groq API key:

``` env
GROQ_API_KEY=your_groq_api_key
```

### Run Evaluation

Run retrieval evaluation:

``` bash
python eval/run_eval.py hybrid_rule
```

Run generation evaluation:

``` bash
python eval/run_eval.py hybrid_rule --gen
```

Run evaluation on the test split:

``` bash
python eval/run_eval.py hybrid_rule --gen --test
```

Evaluation results are saved under `eval/results/`.

### Run the Streamlit Frontend

``` bash
streamlit run app.py
```

### Run the FastAPI Backend

``` bash
uvicorn opsgraph.api:app --reload
```

API documentation:

``` text
http://127.0.0.1:8000/docs
```

## Tech Stack

  Component          Technology
  ------------------ -----------------------------------------
  Language           Python 3.11
  Embeddings         Sentence Transformers
  Dense retrieval    FAISS
  Sparse retrieval   BM25
  Graph retrieval    NetworkX
  LLM                GPT-OSS 120B via Groq
  API                FastAPI
  Validation         Pydantic
  Frontend           Streamlit
  Evaluation         Custom retrieval and generation metrics

## Design Decisions

### Why hybrid retrieval?

Dense retrieval captures semantic similarity, while BM25 handles exact
terms such as service names, identifiers, and technical keywords.
Combining them provides complementary retrieval signals.

### Why graph retrieval?

Engineering knowledge is relational. Questions about service
dependencies, ownership, and incidents often require following multiple
relationships rather than retrieving documents based only on textual
similarity.

### Why query routing?

Graph retrieval is not equally useful for every query. Routing helps
avoid unnecessary graph expansion and reduces the risk of retrieving
irrelevant or restricted documents.

### Why evaluate unauthorized exposure separately?

Retrieval relevance alone is insufficient for an access-controlled RAG
system. A system must retrieve useful information without exposing
documents that the requesting role is not permitted to access.

## Project Status

The retrieval pipeline, evaluation framework, Streamlit frontend, and
FastAPI backend are implemented. Frontend-backend integration,
deployment, and further retrieval improvements remain in progress.

## License

This project is licensed under the [MIT License](LICENSE).
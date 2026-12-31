# Day 9 – Better Retrieval

## Project Overview

This project improves document retrieval by combining keyword-based search, semantic search, and reranking. It supports mixed English and Tamil queries.

## Features

- **BM25 Search:** Finds relevant documents using keyword matching.
- **Dense Search:** Uses multilingual embeddings for semantic search.
- **Hybrid Search:** Combines BM25 and dense search using Reciprocal Rank Fusion (RRF).
- **Cross-Encoder Reranking:** Reranks the top 20 results and selects the top 5.
- **Evaluation:** Compares retrieval performance using 15 English and Tamil questions.

## Technologies Used

- Python
- Sentence Transformers
- Qdrant
- BM25
- Reciprocal Rank Fusion (RRF)
- Cross-Encoder

## Models Used

**Embedding Model:**
`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

**Reranker Model:**
`cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`

## Project Structure

```text
day-9-better-retrieval/
│
├── data/
│   ├── chunks.jsonl
│   └── qdrant_db/
│
├── bm25_search.py
├── dense_search.py
├── hybrid_search.py
├── reranker.py
├── evaluate_retrieval.py
├── evaluation_questions.json
├── benchmark.md
├── requirements.txt
└── README.md
```

## Setup and Execution

### 1. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 2. Build the Dense Search Index

```bash
python dense_search.py
```

### 3. Run BM25 Search

```bash
python bm25_search.py
```

### 4. Run Hybrid Search

```bash
python hybrid_search.py
```

### 5. Run Reranking

```bash
python reranker.py
```

### 6. Run Evaluation

```bash
python evaluate_retrieval.py
```

The first execution may download the required embedding and reranker models.

## Benchmark Results

| Retrieval Strategy | Hits | Source Hit@5 |
|---|---:|---:|
| Dense Search | 11/15 | 73.33% |
| Hybrid Search | 13/15 | 86.67% |
| Hybrid + Reranker | 15/15 | 100.00% |

## Conclusion

Hybrid retrieval improved the results compared with dense search alone. Adding Cross-Encoder reranking achieved 100% Source Hit@5 on the tested evaluation dataset.

Further testing with more documents and queries is needed to validate the results.
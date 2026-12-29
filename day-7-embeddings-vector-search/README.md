# Day 7 – Embeddings and Vector Search

## Project Overview

This project implements semantic search using text embeddings and a vector database. It searches a collection of 50 FAQ entries based on the meaning of a user's query rather than exact keyword matching.

## Technologies Used

- Python
- Sentence Transformers
- all-MiniLM-L6-v2
- Qdrant Vector Database
- NumPy
- Cosine Similarity

## Project Structure

```text
day-7-embeddings-vector-search/
├── data/
│   └── faqs.json
├── embed.py
├── search.py
├── evaluate.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Implementation

1. Created a dataset containing 50 FAQ questions and answers.
2. Generated 384-dimensional embeddings using all-MiniLM-L6-v2.
3. Stored FAQ embeddings and their corresponding details in Qdrant.
4. Implemented semantic search to retrieve the top 3 matching FAQs.
5. Evaluated search performance using 10 predefined test queries.

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Execution

Generate and store embeddings:

```bash
python embed.py
```

Run semantic search:

```bash
python search.py
```

Run evaluation:

```bash
python evaluate.py
```

## Evaluation Results

- Total test queries: 10
- Successful queries: 9
- Failed queries: 1
- Hit-rate@3: 90%

## Conclusion

Successfully implemented semantic search using Sentence Transformers and Qdrant. The system retrieves relevant FAQs based on semantic similarity and achieved a hit-rate@3 of 90% across 10 test queries.
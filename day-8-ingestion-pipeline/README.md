# Day 8 – PDF Ingestion Pipeline

## Overview

Developed a PDF ingestion pipeline to extract text and tables from multiple PDF documents, generate chunks using two different chunking strategies, and evaluate their retrieval performance using sample questions.

## Objectives

- Ingest multiple PDF documents.
- Extract text and tables using PyMuPDF.
- Implement fixed-size chunking with overlap.
- Implement heading-based chunking.
- Store source, page number, section, and chunk metadata.
- Compare both strategies using 10 sample questions.

## Technologies Used

- Python
- PyMuPDF
- Pandas
- JSON / JSONL
- CSV

## Project Structure

```text
day-8-ingestion-pipeline/
│
├── data/
│   ├── raw/
│   │   └── PDF source documents
│   │
│   └── processed/
│       ├── extracted_pages.jsonl
│       ├── extracted_tables.json
│       ├── chunks_strategy_a.jsonl
│       └── chunks_strategy_b.jsonl
│
├── inspect_pdfs.py
├── ingest.py
├── chunking.py
├── chunking_strategy_b.py
├── evaluation_questions.json
├── evaluate_strategies.py
├── comparison_results.csv
├── evaluation_details.csv
└── README.md
```

## Implementation

### 1. PDF Inspection and Ingestion

Processed three PDF documents using PyMuPDF.

- Total pages processed: 300
- Pages with extracted text: 271
- Pages without extracted text: 29
- Tables extracted: 54

Extracted page text and table information were saved separately in JSONL and JSON formats.

### 2. Strategy A – Fixed-size Chunking

- Chunk size: 500 characters
- Overlap: 100 characters
- Total chunks generated: 1,186

This strategy divides document text into fixed-length chunks with overlapping content to preserve context between consecutive chunks.

### 3. Strategy B – Heading-based Chunking

- Maximum chunk size: 1,000 characters
- Overlap: 150 characters
- Total chunks generated: 613

This strategy identifies numbered section headings and groups related text under those headings before dividing larger sections into smaller chunks.

### 4. Evaluation

Created 10 sample questions based on the three source documents.

Both strategies were evaluated using the same keyword-based retrieval method. The top three matching chunks were considered, and a hit was recorded when the expected source document appeared among the retrieved chunks.

## Comparison Results

| Metric | Fixed-size | Heading-based |
|---|---:|---:|
| Total chunks | 1,186 | 613 |
| Hits | 10/10 | 10/10 |
| Hit rate | 100% | 100% |
| Average chunk size | 449.98 | 770.80 |

Both strategies achieved a 100% source-level hit rate on the 10-question test set. Heading-based chunking generated fewer chunks while maintaining the same measured hit rate.

## Limitations

- OCR was not implemented, so text could not be extracted from 29 pages.
- Heading detection depends on the document's heading format and may not identify every section.
- Evaluation uses keyword matching and source-level hits rather than semantic relevance or answer-quality evaluation.
- Results are based on a limited set of 10 sample questions.

## How to Run

Install the required libraries:

```bash
python -m pip install pymupdf pandas
```

Run the scripts in this order:

```bash
python inspect_pdfs.py
python ingest.py
python chunking.py
python chunking_strategy_b.py
python evaluate_strategies.py
```

The evaluation generates:

- `comparison_results.csv`
- `evaluation_details.csv`

## Learning Outcomes

- Learned how to extract text and tables from PDF documents using PyMuPDF.
- Understood the difference between fixed-size and heading-based chunking.
- Learned how to preserve document metadata during ingestion.
- Practised evaluating retrieval strategies using sample questions and comparison metrics.
- Understood how chunk size and document structure affect the number of generated chunks.
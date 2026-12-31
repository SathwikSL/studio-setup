
# Day 9 - Retrieval Benchmark

## 1. Objective

Compare three retrieval strategies using a mixed English and Tamil
evaluation dataset.

The strategies evaluated are:

1. Dense Search
2. Hybrid Search (BM25 + Dense Search using RRF)
3. Hybrid Search + Cross-Encoder Reranker

## 2. Evaluation Dataset

- Total questions: 15
- English questions: 10
- Tamil questions: 5
- Total document chunks: 613
- Source documents: 3

### Source distribution

| Source Document | Questions |
|---|---:|
| 15rpr.pdf | 5 |
| Circular_wqly_2024-07-24.pdf | 5 |
| Policy-Document.pdf | 5 |
| Total | 15 |

## 3. Evaluation Metric

Source Hit@5 measures whether the expected source document
appears among the top five retrieved results.

Formula:

Hit@5 = (Correct source retrievals / Total questions) * 100

## 4. Benchmark Results

| Retrieval Strategy | Hits | Hit@5 |
|---|---:|---:|
| Dense Search | 11/15 | 73.33% |
| Hybrid Search | 13/15 | 86.67% |
| Hybrid + Reranker | 15/15 | 100.00% |

## 5. Language-wise Results

| Strategy | English | Tamil |
|---|---:|---:|
| Dense Search | 9/10 | 2/5 |
| Hybrid Search | 9/10 | 4/5 |
| Hybrid + Reranker | 10/10 | 5/5 |

## 6. Observations

- Dense search achieved 73.33% Source Hit@5.
- Hybrid search improved retrieval performance to 86.67%.
- Combining BM25 and dense retrieval using Reciprocal Rank Fusion
  helped recover relevant documents for Tamil queries.
- Cross-Encoder reranking improved the final ranking and achieved
  100% Source Hit@5 on the evaluation dataset.
- Tamil queries were more challenging for dense retrieval than
  English queries in this experiment.

## 7. Conclusion

The benchmark shows that combining keyword-based retrieval,
semantic retrieval, and Cross-Encoder reranking performed best
on the tested mixed-language dataset.

Hybrid Search + Reranker achieved 15 correct source retrievals
out of 15 questions.

Further evaluation with more documents, queries, and passage-level
relevance judgments is required to confirm general performance.

## 8. Limitations

- The evaluation contains only 15 questions.
- Only three source documents were tested.
- Source Hit@5 checks document retrieval, not answer correctness.
- Results may vary with different queries and datasets.

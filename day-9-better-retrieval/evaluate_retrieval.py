
import json
from pathlib import Path

from sentence_transformers import SentenceTransformer, CrossEncoder
from qdrant_client import QdrantClient

from bm25_search import load_chunks, build_bm25, search as bm25_search
from hybrid_search import dense_search, reciprocal_rank_fusion
from reranker import rerank_results


BASE_DIR = Path(__file__).resolve().parent

QUESTIONS_FILE = BASE_DIR / "evaluation_questions.json"
DB_PATH = BASE_DIR / "data" / "qdrant_db"

EMBEDDING_MODEL = (
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

RERANKER_MODEL = (
    "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"
)

TOP_K = 5
CANDIDATE_K = 20


def load_questions():
    """Load evaluation questions from the JSON file."""

    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_method(questions, retrieval_function, method_name):
    """Evaluate one retrieval method using Source Hit@5."""

    hits = 0
    results = []

    print(f"\n========== {method_name} ==========")

    for question in questions:
        query = question["question"]
        expected_source = question["expected_source"]

        retrieved_results = retrieval_function(query)

        retrieved_sources = [
            result["source"] for result in retrieved_results
        ]

        hit = expected_source in retrieved_sources

        if hit:
            hits += 1

        results.append({
            "id": question["id"],
            "question": query,
            "expected_source": expected_source,
            "retrieved_sources": retrieved_sources,
            "hit": hit
        })

        status = "HIT" if hit else "MISS"

        print(
            f"Q{question['id']:02d} | {status} | "
            f"Expected: {expected_source}"
        )

    hit_rate = (hits / len(questions)) * 100

    print(f"\nHits: {hits}/{len(questions)}")
    print(f"Source Hit@5: {hit_rate:.2f}%")

    return {
        "method": method_name,
        "hits": hits,
        "total": len(questions),
        "hit_rate": hit_rate,
        "details": results
    }


def main():
    print("Loading evaluation questions...")
    questions = load_questions()
    print(f"Total questions: {len(questions)}")

    print("\nLoading document chunks...")
    chunks = load_chunks()
    print(f"Total chunks: {len(chunks)}")

    print("\nBuilding BM25 index...")
    bm25 = build_bm25(chunks)

    print("\nLoading embedding model...")
    embedding_model = SentenceTransformer(EMBEDDING_MODEL)

    print("\nLoading reranker model...")
    reranker = CrossEncoder(RERANKER_MODEL)

    print("\nConnecting to Qdrant...")
    client = QdrantClient(path=str(DB_PATH))

    print("\nAll models and indexes are ready!")


    # Dense Search - Baseline
    def dense_retrieval(query):
        return dense_search(
            query, embedding_model, client, top_k=TOP_K
        )

    # Hybrid Search - BM25 + Dense + RRF
    def hybrid_retrieval(query):
        keyword_results = bm25_search(
            query, chunks, bm25, top_k=CANDIDATE_K
        )

        semantic_results = dense_search(
            query, embedding_model, client, top_k=CANDIDATE_K
        )

        return reciprocal_rank_fusion(
            keyword_results,
            semantic_results,
            top_k=TOP_K
        )

    # Hybrid Search + Reranker
    def hybrid_rerank_retrieval(query):
        keyword_results = bm25_search(
            query, chunks, bm25, top_k=CANDIDATE_K
        )

        semantic_results = dense_search(
            query, embedding_model, client, top_k=CANDIDATE_K
        )

        candidates = reciprocal_rank_fusion(
            keyword_results,
            semantic_results,
            top_k=CANDIDATE_K
        )

        return rerank_results(
            query, candidates, reranker, top_k=TOP_K
        )

    # Run evaluation for all three methods
    all_results = []

    all_results.append(
        evaluate_method(questions, dense_retrieval, "Dense Search")
    )

    all_results.append(
        evaluate_method(questions, hybrid_retrieval, "Hybrid Search")
    )

    all_results.append(
        evaluate_method(
            questions,
            hybrid_rerank_retrieval,
            "Hybrid + Reranker"
        )
    )

    client.close()

if __name__ == "__main__":
    main()
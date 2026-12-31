
from pathlib import Path

from sentence_transformers import CrossEncoder
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

from bm25_search import load_chunks, build_bm25, search as bm25_search
from hybrid_search import dense_search, reciprocal_rank_fusion


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "qdrant_db"

COLLECTION_NAME = "day9_document_chunks"

EMBEDDING_MODEL = (
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

RERANKER_MODEL = (
    "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"
)


def rerank_results(query, candidates, reranker, top_k=5):
    """Rerank retrieved chunks using a Cross-Encoder."""

    pairs = [
        (query, result["text"])
        for result in candidates
    ]

    scores = reranker.predict(pairs)

    ranked_results = []

    for result, score in zip(candidates, scores):
        item = result.copy()
        item["rerank_score"] = float(score)
        ranked_results.append(item)

    ranked_results.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return ranked_results[:top_k]


def main():
    print("Loading document chunks...")
    chunks = load_chunks()
    print(f"Total chunks: {len(chunks)}")

    print("\nBuilding BM25 index...")
    bm25 = build_bm25(chunks)

    print("\nLoading multilingual embedding model...")
    embedding_model = SentenceTransformer(EMBEDDING_MODEL)

    print("\nLoading multilingual Cross-Encoder...")
    reranker = CrossEncoder(RERANKER_MODEL)

    client = QdrantClient(path=str(DB_PATH))

    print("\nHybrid retrieval + reranking is ready!")

    while True:
        query = input("\nEnter query (or 'exit'): ")

        if query.lower() == "exit":
            break

        # Retrieve top 20 using BM25
        keyword_results = bm25_search(
            query, chunks, bm25, top_k=20
        )

        # Retrieve top 20 using dense search
        semantic_results = dense_search(
            query, embedding_model, client, top_k=20
        )

        # Combine both rankings and keep top 20
        candidates = reciprocal_rank_fusion(
            keyword_results,
            semantic_results,
            top_k=20
        )

        print(f"\nCandidates before reranking: {len(candidates)}")

        # Rerank candidates and select final top 5
        final_results = rerank_results(
            query, candidates, reranker, top_k=5
        )

        print("\n========== HYBRID + RERANKED RESULTS ==========")

        for rank, result in enumerate(final_results, start=1):
            print(f"\nRank: {rank}")
            print(f"Chunk ID: {result['chunk_id']}")
            print(f"Source: {result['source']}")
            print(f"Page: {result['page']}")
            print(f"Section: {result['section']}")
            print(f"RRF Score: {result['rrf_score']:.6f}")
            print(f"Reranker Score: {result['rerank_score']:.4f}")
            print(f"Text: {result['text'][:500]}...")

    client.close()


if __name__ == "__main__":
    main()


from pathlib import Path

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

from bm25_search import load_chunks, build_bm25, search as bm25_search


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "qdrant_db"

COLLECTION_NAME = "day9_document_chunks"
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

RRF_K = 60


def dense_search(query, model, client, top_k=20):
    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    )

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding.tolist(),
        limit=top_k
    ).points

    return [
        {
            "chunk_id": result.payload["chunk_id"],
            "source": result.payload["source"],
            "page": result.payload["page"],
            "section": result.payload["section"],
            "text": result.payload["text"],
            "score": result.score
        }
        for result in results
    ]


def reciprocal_rank_fusion(bm25_results, dense_results, top_k=5):
    fused_scores = {}
    chunk_details = {}

    for ranking in (bm25_results, dense_results):
        for rank, result in enumerate(ranking, start=1):
            chunk_id = result["chunk_id"]

            fused_scores[chunk_id] = (
                fused_scores.get(chunk_id, 0)
                + 1 / (RRF_K + rank)
            )

            chunk_details[chunk_id] = result

    ranked_ids = sorted(
        fused_scores,
        key=fused_scores.get,
        reverse=True
    )

    final_results = []

    for chunk_id in ranked_ids[:top_k]:
        result = chunk_details[chunk_id].copy()
        result["rrf_score"] = fused_scores[chunk_id]
        final_results.append(result)

    return final_results


def main():
    print("Loading document chunks...")
    chunks = load_chunks()
    print(f"Total chunks: {len(chunks)}")

    print("\nBuilding BM25 index...")
    bm25 = build_bm25(chunks)

    print("\nLoading multilingual model...")
    model = SentenceTransformer(MODEL_NAME)

    client = QdrantClient(path=str(DB_PATH))

    print("\nHybrid retrieval is ready!")

    while True:
        query = input("\nEnter query (or 'exit'): ")

        if query.lower() == "exit":
            break

        keyword_results = bm25_search(
            query, chunks, bm25, top_k=20
        )

        semantic_results = dense_search(
            query, model, client, top_k=20
        )

        hybrid_results = reciprocal_rank_fusion(
            keyword_results,
            semantic_results,
            top_k=5
        )

        print("\n========== HYBRID SEARCH RESULTS ==========")

        for rank, result in enumerate(hybrid_results, start=1):
            print(f"\nRank: {rank}")
            print(f"Chunk ID: {result['chunk_id']}")
            print(f"Source: {result['source']}")
            print(f"Page: {result['page']}")
            print(f"Section: {result['section']}")
            print(f"RRF Score: {result['rrf_score']:.6f}")
            print(f"Text: {result['text'][:500]}...")

    client.close()


if __name__ == "__main__":
    main()

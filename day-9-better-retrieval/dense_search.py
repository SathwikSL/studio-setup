
import json
from pathlib import Path

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models


BASE_DIR = Path(__file__).resolve().parent
CHUNKS_FILE = BASE_DIR / "data" / "chunks.jsonl"
DB_PATH = BASE_DIR / "data" / "qdrant_db"

COLLECTION_NAME = "day9_document_chunks"
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def load_chunks():
    chunks = []

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def build_index():
    print("Loading document chunks...")
    chunks = load_chunks()
    print(f"Total chunks loaded: {len(chunks)}")

    print("\nLoading multilingual embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    print("\nGenerating document embeddings...")
    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    print(f"Embedding shape: {embeddings.shape}")

    print("\nCreating Qdrant database...")
    client = QdrantClient(path=str(DB_PATH))

    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )

    print("\nStoring embeddings in Qdrant...")

    batch_size = 64

    for start in range(0, len(chunks), batch_size):
        batch_chunks = chunks[start:start + batch_size]
        batch_embeddings = embeddings[start:start + batch_size]

        points = []

        for index, (chunk, embedding) in enumerate(
            zip(batch_chunks, batch_embeddings)
        ):
            points.append(
                models.PointStruct(
                    id=start + index,
                    vector=embedding.tolist(),
                    payload={
                        "chunk_id": chunk.get("chunk_id"),
                        "source": chunk.get("source"),
                        "page": chunk.get("page"),
                        "section": chunk.get("section"),
                        "text": chunk.get("text")
                    }
                )
            )

        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )

        print(f"Stored {min(start + batch_size, len(chunks))}/{len(chunks)}")

    print("\nDense index created successfully!")
    client.close()


def search(query, top_k=5):
    model = SentenceTransformer(MODEL_NAME)
    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    )

    client = QdrantClient(path=str(DB_PATH))

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding.tolist(),
        limit=top_k
    ).points

    client.close()

    return results


if __name__ == "__main__":
    build_index()

    while True:
        query = input("\nEnter your search query (or 'exit'): ")

        if query.lower() == "exit":
            break

        results = search(query, top_k=5)

        print("\n========== DENSE SEARCH RESULTS ==========")

        for rank, result in enumerate(results, start=1):
            payload = result.payload

            print(f"\nRank: {rank}")
            print(f"Chunk ID: {payload.get('chunk_id')}")
            print(f"Source: {payload.get('source')}")
            print(f"Page: {payload.get('page')}")
            print(f"Section: {payload.get('section')}")
            print(f"Similarity Score: {result.score:.4f}")
            print(f"Text: {payload.get('text', '')[:500]}...")

from pathlib import Path

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / ".qdrant"

COLLECTION_NAME = "faq_collection"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def main():
    # Load embedding model
    model = SentenceTransformer(MODEL_NAME)

    # Connect to Qdrant
    client = QdrantClient(path=str(DB_PATH))

    print("\n===== FAQ SEMANTIC SEARCH =====")

    while True:
        query = input("\nEnter your question (or type exit): ")

        if query.lower() == "exit":
            print("Exiting search...")
            break

        if not query.strip():
            print("Please enter a valid question.")
            continue

        # Generate query embedding
        query_vector = model.encode(
            query,
            normalize_embeddings=True
        ).tolist()

        # Search Qdrant
        results = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=3,
            with_payload=True
        ).points

        print("\nTop 3 matching FAQs:\n")

        for rank, result in enumerate(results, start=1):
            print(f"{rank}. {result.payload['faq_id']}")
            print(f"   Question: {result.payload['question']}")
            print(f"   Answer: {result.payload['answer']}")
            print(f"   Similarity: {result.score:.4f}")
            print()

    client.close()


if __name__ == "__main__":
    main()
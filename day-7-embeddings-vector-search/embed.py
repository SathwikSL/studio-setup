import json
from pathlib import Path

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models


# Project paths
BASE_DIR = Path(__file__).resolve().parent
FAQ_FILE = BASE_DIR / "data" / "faqs.json"
DB_PATH = BASE_DIR / ".qdrant"

COLLECTION_NAME = "faq_collection"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def main():
    # Load FAQ data
    with open(FAQ_FILE, "r", encoding="utf-8") as file:
        faqs = json.load(file)

    print(f"Loaded {len(faqs)} FAQs.")

    # Load embedding model
    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    # Generate embeddings for FAQ questions
    questions = [faq["question"] for faq in faqs]

    embeddings = model.encode(
        questions,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    print(f"Generated embeddings: {embeddings.shape}")

    # Connect to local Qdrant database
    client = QdrantClient(path=str(DB_PATH))

    vector_size = model.get_embedding_dimension()

    # Create collection if it does not exist
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=vector_size,
                distance=models.Distance.COSINE
            )
        )

    # Store embeddings and FAQ information
    points = []

    for index, faq in enumerate(faqs):
        points.append(
            models.PointStruct(
                id=index + 1,
                vector=embeddings[index].tolist(),
                payload={
                    "faq_id": faq["id"],
                    "question": faq["question"],
                    "answer": faq["answer"]
                }
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )

    print(f"Successfully stored {len(points)} FAQ embeddings in Qdrant.")

    client.close()


if __name__ == "__main__":
    main()
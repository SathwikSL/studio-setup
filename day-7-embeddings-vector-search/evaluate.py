from pathlib import Path

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / ".qdrant"

COLLECTION_NAME = "faq_collection"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


# Test queries and their expected FAQ IDs
test_queries = [
    {
        "query": "I forgot my login password",
        "expected_id": "FAQ01"
    },
    {
        "query": "I need to update my email address",
        "expected_id": "FAQ02"
    },
    {
        "query": "My account is locked after several login attempts",
        "expected_id": "FAQ03"
    },
    {
        "query": "I cannot install a new application",
        "expected_id": "FAQ11"
    },
    {
        "query": "My computer is extremely slow",
        "expected_id": "FAQ14"
    },
    {
        "query": "I cannot connect to the office wireless network",
        "expected_id": "FAQ21"
    },
    {
        "query": "I cannot connect to the company VPN",
        "expected_id": "FAQ23"
    },
    {
        "query": "My work email is not sending messages",
        "expected_id": "FAQ30"
    },
    {
        "query": "I accidentally removed an important document",
        "expected_id": "FAQ37"
    },
    {
        "query": "Someone sent me a suspicious email",
        "expected_id": "FAQ41"
    }
]


def main():
    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)
    client = QdrantClient(path=str(DB_PATH))

    successful_queries = 0
    total_queries = len(test_queries)

    print("\n===== HIT-RATE@3 EVALUATION =====\n")

    for index, test in enumerate(test_queries, start=1):

        query = test["query"]
        expected_id = test["expected_id"]

        query_vector = model.encode(
            query,
            normalize_embeddings=True
        ).tolist()

        results = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=3,
            with_payload=True
        ).points

        retrieved_ids = [
            result.payload["faq_id"]
            for result in results
        ]

        hit = expected_id in retrieved_ids

        if hit:
            successful_queries += 1

        print(f"Test {index}: {query}")
        print(f"Expected FAQ: {expected_id}")
        print(f"Retrieved FAQs: {retrieved_ids}")
        print(f"Result: {'PASS' if hit else 'FAIL'}")
        print("-" * 50)

    hit_rate = (successful_queries / total_queries) * 100

    print("\n===== FINAL EVALUATION =====")
    print(f"Total queries: {total_queries}")
    print(f"Successful queries: {successful_queries}")
    print(f"Failed queries: {total_queries - successful_queries}")
    print(f"Hit-rate@3: {hit_rate:.2f}%")

    client.close()


if __name__ == "__main__":
    main()
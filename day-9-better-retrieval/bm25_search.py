import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi


# Locate the processed chunks file
BASE_DIR = Path(__file__).resolve().parent
CHUNKS_FILE = BASE_DIR / "data" / "chunks.jsonl"


def tokenize(text):
    """Convert text into lowercase word tokens."""
    return re.findall(r"\w+", text.lower(), flags=re.UNICODE)


def load_chunks():
    """Load all Day 8 chunks from the JSONL file."""
    chunks = []

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def build_bm25(chunks):
    """Build the BM25 keyword-search index."""
    tokenized_documents = [
        tokenize(chunk["text"]) for chunk in chunks
    ]

    return BM25Okapi(tokenized_documents)


def search(query, chunks, bm25, top_k=5):
    """Retrieve the most relevant chunks using BM25."""
    query_tokens = tokenize(query)
    scores = bm25.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    results = []

    for index in ranked_indices[:top_k]:
        chunk = chunks[index]

        results.append({
            "chunk_id": chunk.get("chunk_id"),
            "source": chunk.get("source"),
            "page": chunk.get("page"),
            "section": chunk.get("section"),
            "score": float(scores[index]),
            "text": chunk.get("text", "")
        })

    return results


if __name__ == "__main__":
    chunks = load_chunks()
    bm25 = build_bm25(chunks)

    print(f"Total chunks loaded: {len(chunks)}")

    query = input("\nEnter your search query: ")

    results = search(query, chunks, bm25, top_k=5)

    print("\n========== BM25 SEARCH RESULTS ==========")

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print(f"Chunk ID: {result['chunk_id']}")
        print(f"Source: {result['source']}")
        print(f"Page: {result['page']}")
        print(f"Section: {result['section']}")
        print(f"BM25 Score: {result['score']:.4f}")
        print(f"Text: {result['text'][:500]}...")
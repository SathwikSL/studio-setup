
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "processed" / "extracted_pages.jsonl"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "chunks_strategy_a.jsonl"

CHUNK_SIZE = 500
OVERLAP = 100


def fixed_size_chunk(text):
    chunks = []
    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - OVERLAP

    return chunks


def main():
    total_chunks = 0

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        pages = [json.loads(line) for line in file]

    with open(OUTPUT_FILE, "w", encoding="utf-8") as output:
        for page_record in pages:
            text = page_record["text"]

            if not text.strip():
                continue

            chunks = fixed_size_chunk(text)

            for index, chunk in enumerate(chunks, start=1):
                record = {
                    "chunk_id": f"{page_record['source']}_p{page_record['page']}_c{index}",
                    "source": page_record["source"],
                    "page": page_record["page"],
                    "section": "Not identified",
                    "chunk_number": index,
                    "chunk_size": len(chunk),
                    "text": chunk
                }

                output.write(
                    json.dumps(record, ensure_ascii=False) + "\n"
                )

                total_chunks += 1

    print("\n========== STRATEGY A SUMMARY ==========")
    print(f"Strategy: Fixed-size chunking")
    print(f"Chunk size: {CHUNK_SIZE} characters")
    print(f"Overlap: {OVERLAP} characters")
    print(f"Total chunks created: {total_chunks}")
    print(f"Output saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

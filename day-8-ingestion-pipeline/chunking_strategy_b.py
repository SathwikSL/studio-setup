
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "processed" / "extracted_pages.jsonl"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "chunks_strategy_b.jsonl"

MAX_CHUNK_SIZE = 1000
OVERLAP = 150

# Detect main numbered sections: 4.1, 4.2, 4.3, etc.
HEADING_PATTERN = re.compile(r"^\s*(\d+\.\d+)\s*$")


def split_long_section(text):
    chunks = []
    start = 0

    while start < len(text):
        end = start + MAX_CHUNK_SIZE
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - OVERLAP

    return chunks


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        pages = [json.loads(line) for line in file]

    total_chunks = 0
    current_section = "Introduction"

    with open(OUTPUT_FILE, "w", encoding="utf-8") as output:

        for page_record in pages:
            source = page_record["source"]
            page_number = page_record["page"]
            lines = page_record["text"].splitlines()

            section_text = []

            def save_section():
                nonlocal total_chunks

                text = "\n".join(section_text).strip()

                if not text:
                    return

                chunks = split_long_section(text)

                for index, chunk in enumerate(chunks, start=1):
                    record = {
                        "chunk_id": (
                            f"{source}_p{page_number}_"
                            f"section_{total_chunks + 1}"
                        ),
                        "source": source,
                        "page": page_number,
                        "section": current_section,
                        "chunk_number": index,
                        "chunk_size": len(chunk),
                        "text": chunk
                    }

                    output.write(
                        json.dumps(record, ensure_ascii=False) + "\n"
                    )

                    total_chunks += 1

            i = 0

            while i < len(lines):
                line = lines[i].strip()

                if HEADING_PATTERN.match(line):
                    # Save content belonging to the previous section
                    save_section()
                    section_text = []

                    heading_number = line

                    # Use the next non-empty line as the heading title
                    title = ""

                    j = i + 1
                    while j < len(lines):
                        if lines[j].strip():
                            title = lines[j].strip()
                            break
                        j += 1

                    if title and len(title) <= 120:
                        current_section = f"{heading_number} - {title}"
                        i = j + 1
                    else:
                        current_section = heading_number
                        i += 1

                    continue

                if line:
                    section_text.append(line)

                i += 1

            save_section()

    print("\n========== STRATEGY B SUMMARY ==========")
    print("Strategy: Heading-based chunking")
    print(f"Maximum chunk size: {MAX_CHUNK_SIZE} characters")
    print(f"Overlap: {OVERLAP} characters")
    print(f"Total chunks created: {total_chunks}")
    print(f"Output saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

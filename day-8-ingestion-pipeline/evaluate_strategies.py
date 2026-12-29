
import json
import re
import csv
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent

QUESTIONS_FILE = BASE_DIR / "evaluation_questions.json"
STRATEGY_A_FILE = BASE_DIR / "data" / "processed" / "chunks_strategy_a.jsonl"
STRATEGY_B_FILE = BASE_DIR / "data" / "processed" / "chunks_strategy_b.jsonl"

TOP_K = 3


def load_jsonl(file_path):
    chunks = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            chunks.append(json.loads(line))

    return chunks


def tokenize(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def retrieve_chunks(question, chunks):
    keywords = question["keywords"]
    ranked_chunks = []

    for chunk in chunks:
        chunk_text = chunk["text"].lower()

        score = sum(
            1 for keyword in keywords
            if keyword.lower() in chunk_text
        )

        if score > 0:
            ranked_chunks.append((score, chunk))

    ranked_chunks.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return ranked_chunks[:TOP_K]


def evaluate_strategy(strategy_name, chunks):
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    hits = 0
    details = []

    for question in questions:
        retrieved = retrieve_chunks(question, chunks)

        hit = any(
            chunk["source"] == question["expected_source"]
            for score, chunk in retrieved
        )

        if hit:
            hits += 1

        details.append({
            "question_id": question["id"],
            "strategy": strategy_name,
            "expected_source": question["expected_source"],
            "hit": hit,
            "retrieved_sources": ", ".join(
                chunk["source"] for score, chunk in retrieved
            ),
            "top_score": retrieved[0][0] if retrieved else 0
        })

        print(
            f"Q{question['id']}: "
            f"{'HIT' if hit else 'MISS'}"
        )

    hit_rate = (hits / len(questions)) * 100

    average_chunk_size = (
        sum(chunk["chunk_size"] for chunk in chunks)
        / len(chunks)
    )

    print(f"\n{strategy_name} Results")
    print(f"Hits: {hits}/{len(questions)}")
    print(f"Hit rate: {hit_rate:.2f}%")
    print(f"Average chunk size: {average_chunk_size:.2f}")

    return {
        "strategy": strategy_name,
        "total_chunks": len(chunks),
        "hits": hits,
        "hit_rate": round(hit_rate, 2),
        "average_chunk_size": round(average_chunk_size, 2)
    }, details


def main():
    strategy_a_chunks = load_jsonl(STRATEGY_A_FILE)
    strategy_b_chunks = load_jsonl(STRATEGY_B_FILE)

    print("\n========== STRATEGY A ==========")
    result_a, details_a = evaluate_strategy(
        "Fixed-size Chunking",
        strategy_a_chunks
    )

    print("\n========== STRATEGY B ==========")
    result_b, details_b = evaluate_strategy(
        "Heading-based Chunking",
        strategy_b_chunks
    )

    results = [result_a, result_b]

    output_file = BASE_DIR / "comparison_results.csv"

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "strategy",
                "total_chunks",
                "hits",
                "hit_rate",
                "average_chunk_size"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    details_file = BASE_DIR / "evaluation_details.csv"

    with open(details_file, "w", newline="", encoding="utf-8") as file:
        fieldnames = [
            "question_id",
            "strategy",
            "expected_source",
            "hit",
            "retrieved_sources",
            "top_score"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(details_a + details_b)

    print("\n========== FINAL COMPARISON ==========")

    for result in results:
        print(result)

    print(f"\nComparison saved to: {output_file}")
    print(f"Evaluation details saved to: {details_file}")


if __name__ == "__main__":
    main()

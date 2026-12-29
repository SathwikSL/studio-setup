
import json
from pathlib import Path

import pymupdf

BASE_DIR = Path(__file__).resolve().parent
PDF_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

TEXT_OUTPUT = OUTPUT_DIR / "extracted_pages.jsonl"
TABLE_OUTPUT = OUTPUT_DIR / "extracted_tables.json"


def ingest_pdfs():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found.")
        return

    total_pages = 0
    total_tables = 0
    pages_with_text = 0
    pages_without_text = 0

    with open(TEXT_OUTPUT, "w", encoding="utf-8") as text_file:
        all_tables = []

        for pdf_file in pdf_files:
            print(f"\nProcessing: {pdf_file.name}")

            doc = pymupdf.open(pdf_file)

            for page_number, page in enumerate(doc, start=1):
                extracted_text = page.get_text("text").strip()

                page_record = {
                    "source": pdf_file.name,
                    "page": page_number,
                    "text": extracted_text
                }

                text_file.write(
                    json.dumps(page_record, ensure_ascii=False) + "\n"
                )

                total_pages += 1

                if extracted_text:
                    pages_with_text += 1
                else:
                    pages_without_text += 1

                try:
                    tables = page.find_tables().tables

                    for table_index, table in enumerate(tables, start=1):
                        table_data = table.extract()

                        all_tables.append({
                            "source": pdf_file.name,
                            "page": page_number,
                            "table_number": table_index,
                            "data": table_data
                        })

                        total_tables += 1

                except Exception as error:
                    print(
                        f"Table extraction issue on "
                        f"{pdf_file.name}, page {page_number}: {error}"
                    )

            doc.close()

    with open(TABLE_OUTPUT, "w", encoding="utf-8") as table_file:
        json.dump(all_tables, table_file, indent=4, ensure_ascii=False)

    print("\n========== INGESTION SUMMARY ==========")
    print(f"PDF files processed: {len(pdf_files)}")
    print(f"Total pages processed: {total_pages}")
    print(f"Pages with text: {pages_with_text}")
    print(f"Pages without text: {pages_without_text}")
    print(f"Tables extracted: {total_tables}")
    print(f"Text saved to: {TEXT_OUTPUT}")
    print(f"Tables saved to: {TABLE_OUTPUT}")


if __name__ == "__main__":
    ingest_pdfs()

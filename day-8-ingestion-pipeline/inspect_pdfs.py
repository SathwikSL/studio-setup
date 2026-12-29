
from pathlib import Path
import pymupdf

BASE_DIR = Path(__file__).resolve().parent
PDF_DIR = BASE_DIR / "data" / "raw"


def inspect_pdfs():
    pdf_files = list(PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found!")
        return

    print(f"Found {len(pdf_files)} PDF files.")

    for pdf_file in pdf_files:
        print("\n" + "=" * 60)
        print(f"FILE: {pdf_file.name}")
        print("=" * 60)

        try:
            doc = pymupdf.open(pdf_file)

            total_chars = 0
            total_tables = 0

            for page_number, page in enumerate(doc, start=1):
                text = page.get_text("text")
                total_chars += len(text)

                try:
                    tables = page.find_tables().tables
                    total_tables += len(tables)
                except Exception:
                    tables = []

                print(f"Page {page_number}:")
                print(f"  Text characters: {len(text)}")
                print(f"  Tables found: {len(tables)}")

            print(f"\nTotal pages: {len(doc)}")
            print(f"Total text characters: {total_chars}")
            print(f"Total tables found: {total_tables}")

            if total_chars == 0:
                print("WARNING: No selectable text found. PDF may be scanned.")

            doc.close()

        except Exception as error:
            print(f"Error reading PDF: {error}")


if __name__ == "__main__":
    inspect_pdfs()

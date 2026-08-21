"""
Stage 1: Extract text from a PDF resume.

Install dependency first:
    pip install pdfplumber

Usage:
    python pdf_extractor.py path/to/resume.pdf
"""

import sys
import pdfplumber


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract and return all text from a PDF file."""
    full_text = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            if text:
                full_text.append(text)
            else:
                print(f"[Warning] No text found on page {page_num} "
                      f"(might be a scanned/image-based page).")

    return "\n".join(full_text)


def main():
    if len(sys.argv) < 2:
        print("Usage: python pdf_extractor.py path/to/resume.pdf")
        sys.exit(1)

    pdf_path = sys.argv[1]

    print(f"Extracting text from: {pdf_path}\n")
    resume_text = extract_text_from_pdf(pdf_path)

    print("----- EXTRACTED TEXT -----\n")
    print(resume_text)
    print("\n----- END -----")

    # Save to a .txt file for easy reuse in Stage 2
    output_path = pdf_path.rsplit(".", 1)[0] + "_extracted.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(resume_text)

    print(f"\nSaved extracted text to: {output_path}")


if __name__ == "__main__":
    main()
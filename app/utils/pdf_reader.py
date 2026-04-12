"""
pdf_reader.py

Handles extracting text from a PDF and cleaning it up.
We use PyPDF2 because it's lightweight and handles standard text-based PDFs well.
Scanned PDFs (image-only) won't work — we tell the user that in the UI.
"""

import re
import PyPDF2


def extract_text_from_pdf(pdf_file) -> str:
    """
    Read a PDF file page by page and return all text as one clean string.

    Args:
        pdf_file: File-like object (from Streamlit's st.file_uploader).

    Returns:
        Cleaned text string, or empty string if extraction fails.
    """
    pages = []
    try:
        reader = PyPDF2.PdfReader(pdf_file)
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
    except Exception as e:
        print(f"[pdf_reader] Error reading PDF: {e}")

    raw_text = "\n".join(pages)
    return _clean_text(raw_text)


def _clean_text(text: str) -> str:
    """
    Normalize whitespace so downstream functions get consistent input.

    PDF extraction often produces extra spaces, weird newlines, and blank lines.
    Fixing this once here means every function that receives the text is clean.
    """
    text = re.sub(r"\n{3,}", "\n\n", text)   # collapse 3+ blank lines → 2
    text = re.sub(r"[ \t]+", " ", text)       # collapse multiple spaces/tabs → 1
    lines = [line.strip() for line in text.splitlines()]
    return "\n".join(lines).strip()

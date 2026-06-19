import fitz  # PyMuPDF


def extract_pages_text(pdf_bytes: bytes) -> list[str]:
    """
    Splits a PDF into a list of strings, one per page (extracted text).
    """
    if not pdf_bytes:
        raise ValueError("Uploaded PDF file is empty.")

    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as error:
        raise ValueError(f"Invalid PDF file: {error}") from error

    pages = []
    for page in doc:
        text = page.get_text("text")
        pages.append(text.strip())
    doc.close()
    return pages

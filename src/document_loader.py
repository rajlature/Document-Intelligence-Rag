
from pathlib import Path
from pypdf import PdfReader


def load_pdf(file_path):
    """
    Extract text from a PDF page by page.

    Args:
        file_path: Path to the PDF document.

    Returns:
        A list of dictionaries containing page text and metadata.
    """

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    reader = PdfReader(str(pdf_path))

    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if not text or not text.strip():
            continue

        documents.append({
            "text": text.strip(),
            "metadata": {
                "source": pdf_path.name,
                "page": page_number
            }
        })

    return documents

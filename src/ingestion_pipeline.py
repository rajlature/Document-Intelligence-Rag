# src/ingestion_pipeline.py
from pathlib import Path

from src.document_loader import load_pdf
from src.text_chunker import chunk_documents
from src.embeddings import generate_embeddings
from src.vector_store import store_embeddings


def ingest_document(pdf_path: str) -> dict:
    """Index one PDF into ChromaDB and return a summary of what happened."""
    path = Path(pdf_path)

    # 1. Basic validation, so failures are clear instead of cryptic
    if not path.exists():
        raise FileNotFoundError(f"File not found: {pdf_path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    # 2. Extract text page by page
    pages = load_pdf(str(path))
    if not pages:
        raise ValueError("No extractable text found (scanned PDF? it may need OCR).")

    # 3. Split into overlapping chunks
    chunks = chunk_documents(pages)

    # 4. Convert chunks to vectors
    embedded_chunks = generate_embeddings(chunks)

    # 5. Save into ChromaDB
    stored = store_embeddings(embedded_chunks)

    return {
        "source": path.name,
        "pages_processed": len(pages),
        "chunks_created": len(chunks),
        "embeddings_generated": len(embedded_chunks),
        "records_stored": stored,
        "status": "Success",
    }
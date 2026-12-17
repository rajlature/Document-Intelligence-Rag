# src/text_chunker.py

def chunk_text(text, chunk_size=500, overlap=100):
    """
    Split text into overlapping fixed-size chunks.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    if not text or not text.strip():
        return []

    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def chunk_documents(documents, chunk_size=500, overlap=100):

    chunked_documents = []

    for document in documents:

        text = document["text"]
        metadata = document["metadata"]

        chunks = chunk_text(
            text,
            chunk_size=chunk_size,
            overlap=overlap
        )

        for index, chunk in enumerate(chunks):

            chunked_documents.append({
                "text": chunk,
                "metadata": {
                    **metadata,
                    "chunk_index": index
                }
            })

    return chunked_documents
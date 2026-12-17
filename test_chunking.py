# test_chunking.py

from src.document_loader import load_pdf
from src.text_chunker import chunk_documents

pdf_path = "data/sample_documents/employee_handbook.pdf"

documents = load_pdf(pdf_path)

chunks = chunk_documents(
    documents,
    chunk_size=500,
    overlap=100
)

print("Total original pages:", len(documents))
print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\n-------------------------")
    print("Source:", chunk["metadata"]["source"])
    print("Page:", chunk["metadata"]["page"])
    print("Chunk:", chunk["metadata"]["chunk_index"])
    print("Text:", chunk["text"][:150])

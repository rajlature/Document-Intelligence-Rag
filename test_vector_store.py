# test_
from src.document_loader import load_pdf
from src.text_chunker import chunk_documents
from src.embeddings import generate_embeddings

from src.vector_store import (
    store_embeddings,
    get_collection,
    get_collection_count
)


# 1. Load PDF
documents = load_pdf(
    "data/sample_documents/employee_handbook.pdf"
)

# 2. Create chunks
chunks = chunk_documents(
    documents,
    chunk_size=500,
    overlap=100
)

# 3. Generate Gemini embeddings
embedded_documents = generate_embeddings(chunks)

# 4. Store embeddings in ChromaDB
stored = store_embeddings(embedded_documents)

print("New or updated records:", stored)
print("Total records in database:", get_collection_count())


# 5. Test retrieval using an existing vector
collection = get_collection()

query_vector = embedded_documents[0]["embedding"]

results = collection.query(
    query_embeddings=[query_vector],
    n_results=3
)

print("\nRetrieved documents:")

for i, document in enumerate(results["documents"][0]):

    print("\n-----------------------")
    print("Document:", document[:200])
    print("Metadata:", results["metadatas"][0][i])
    print("Distance:", results["distances"][0][i])

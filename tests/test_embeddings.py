
from src.document_loader import load_pdf
from src.text_chunker import chunk_documents
from src.embeddings import generate_embeddings


# Step 1: Load PDF
documents = load_pdf(
    "data/sample_documents/employee_handbook.pdf"
)

# Step 2: Create chunks
chunks = chunk_documents(
    documents,
    chunk_size=500,
    overlap=100
)

# Step 3: Generate embeddings
embedded_documents = generate_embeddings(chunks)

# Step 4: Inspect results
print("Total chunks:", len(embedded_documents))

for document in embedded_documents[:3]:

    print("\n-------------------------")

    print("Source:", document["metadata"]["source"])
    print("Page:", document["metadata"]["page"])
    print("Chunk:", document["metadata"]["chunk_index"])

    print("Embedding dimensions:",
          len(document["embedding"]))

    print("First 5 vector values:",
          document["embedding"][:5])

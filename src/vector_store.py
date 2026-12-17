# src/vector_store.py

import chromadb


# Initialize persistent database
client = chromadb.PersistentClient(
    path="chroma_db"
)


# Create or access a collection
def get_collection():

    collection = client.get_or_create_collection(
        name="document_knowledge",
        metadata={"hnsw:space": "cosine"}
    )

    return collection


def store_embeddings(embedded_documents):

    if not embedded_documents:
        return 0

    collection = get_collection()

    ids = []
    embeddings = []
    documents = []
    metadatas = []

    expected_dimension = len(
        embedded_documents[0]["embedding"]
    )

    for item in embedded_documents:

        embedding = item["embedding"]

        if len(embedding) != expected_dimension:
            raise ValueError("Inconsistent embedding dimensions.")

        metadata = item["metadata"]

        unique_id = (
            f'{metadata["source"]}'
            f'::page-{metadata["page"]}'
            f'::chunk-{metadata["chunk_index"]}'
        )

        ids.append(unique_id)
        embeddings.append(embedding)
        documents.append(item["text"])
        metadatas.append(metadata)

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )

    return len(ids)


def get_collection_count():

    collection = get_collection()

    return collection.count()


def list_documents():
    """Return {source_filename: number_of_chunks} for everything indexed."""
    collection = get_collection()

    if collection.count() == 0:
        return {}

    data = collection.get(include=["metadatas"])

    counts = {}
    for metadata in data["metadatas"]:
        source = metadata["source"]
        counts[source] = counts.get(source, 0) + 1

    return counts


def delete_document(source):
    """Delete every chunk belonging to one document. Returns chunks removed."""
    collection = get_collection()

    before = collection.count()
    collection.delete(where={"source": source})

    return before - collection.count()
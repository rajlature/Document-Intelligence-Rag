from src.embeddings import generate_query_embedding
from src.vector_store import get_collection

MAX_DISTANCE = 0.40  # chunks farther than this are treated as irrelevant


def search_documents(query, n_results=3, max_distance=MAX_DISTANCE):
    if n_results <= 0:
        raise ValueError("n_results must be positive.")

    query_embedding = generate_query_embedding(query)

    collection = get_collection()

    if collection.count() == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )

    retrieved_documents = []

    for i, document in enumerate(results["documents"][0]):
        distance = results["distances"][0][i]

        # keep only chunks that are close enough to the question
        if distance <= max_distance:
            retrieved_documents.append({
                "text": document,
                "metadata": results["metadatas"][0][i],
                "distance": distance
            })

    return retrieved_documents
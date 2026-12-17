# test_distances.py
from src.retriever import search_documents

questions = [
    # in the documents
    "What is the concept of time?",
    "What technologies are associated with the ETL project?",
    "What is Perception of Time?",
    # not in the documents
    "What is your salary?",
    "How do I bake a chocolate cake?",
    "Who won the cricket world cup?",
]

for q in questions:
    results = search_documents(q, n_results=3)
    distances = [round(r["distance"], 3) for r in results]
    print(f"{q}\n   distances: {distances}\n")
from src.generator import generate_answer
from src.retriever import search_documents

# Same-topic questions the book does NOT answer. Distances may pass the threshold.
QUESTIONS = [
    "What does the book say about Kanban boards?",
    "What does the book say about Scrum sprints?",
    "What does the book say about the Bullet Journal method?",
        "How can I customize my time management system to suit my needs?",
]

for question in QUESTIONS:
    retrieved = search_documents(question, n_results=3)
    print(f"\nQ: {question}")

    if not retrieved:
        print("   Rejected by the distance threshold (no Gemini call).")
        continue

    print(f"   Passed threshold, closest distance {retrieved[0]['distance']:.3f}. Asking Gemini...")
    print("   A:", generate_answer(question, retrieved))
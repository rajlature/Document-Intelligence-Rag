from src.retriever import search_documents
from src.generator import generate_answer

question = "What is the concept of time?"

# Stage 1: Retrieve relevant document chunks
retrieved_documents = search_documents(question, n_results=3)

print("\nUser Question:")
print(question)

print("\nAI Generated Answer:")

# Stage 2: Generate an answer only if relevant chunks were found
if not retrieved_documents:
    print("I couldn't find relevant information in the uploaded documents.")
else:
    answer = generate_answer(question, retrieved_documents)
    print(answer)
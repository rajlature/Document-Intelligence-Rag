from src.retriever import search_documents

question = "What is your salary?"

results = search_documents(question, n_results=3)

print("\nUser question:", question)
print("\nRetrieved results:")

for i, result in enumerate(results, start=1):
    print(f"\n--- Result {i} ---")
    print("Text:", result["text"])
    print("Source:", result["metadata"]["source"])
    print("Page:", result["metadata"]["page"])
    print("Chunk:", result["metadata"]["chunk_index"])
    print("Distance:", result["distance"])
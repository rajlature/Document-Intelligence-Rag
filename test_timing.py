import time

from src.embeddings import generate_query_embedding
from src.generator import generate_answer
from src.retriever import search_documents

question = "What technologies are associated with the ETL project?"

t0 = time.time()
vector = generate_query_embedding(question)
print(f"1. Query embedding: {time.time() - t0:.1f}s")

t0 = time.time()
retrieved = search_documents(question)
print(f"2. Full retrieval (embedding + search): {time.time() - t0:.1f}s")

t0 = time.time()
answer = generate_answer(question, retrieved)
print(f"3. Answer generation: {time.time() - t0:.1f}s")

print(f"\nChunks retrieved: {len(retrieved)}")
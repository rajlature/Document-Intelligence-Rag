import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

client = genai.Client(api_key=API_KEY)

EMBEDDING_MODEL = "gemini-embedding-001"


def _embed_with_retry(contents, max_retries=6):
    """Call Gemini, retrying on temporary errors (per-minute limit, overload)."""
    wait = 10
    for attempt in range(max_retries):
        try:
            return client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=contents,
            )
        except (errors.ServerError, errors.ClientError) as e:
            daily_limit = "PerDay" in str(e)  # daily quota: waiting won't help
            retryable = (e.code == 429 or e.code >= 500) and not daily_limit
            if retryable and attempt < max_retries - 1:
                print(f"Gemini busy (error {e.code}). Waiting {wait}s (retry {attempt + 1})...")
                time.sleep(wait)
                wait = min(wait * 2, 65)
            else:
                raise


def generate_embeddings(chunks, batch_size=40, pause_seconds=25, on_batch=None):
    """Embed chunks in batches.

    If on_batch is given, it is called with each batch's embedded documents
    as soon as that batch is ready (for example, to save it to the database).
    """
    if batch_size <= 0:
        raise ValueError("Batch size must be positive.")

    if not chunks:
        return []

    embedded_documents = []

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]
        texts = [chunk["text"] for chunk in batch]

        if any(not text.strip() for text in texts):
            raise ValueError("Empty text found in chunks.")

        response = _embed_with_retry(texts)

        batch_documents = []
        for chunk, emb in zip(batch, response.embeddings):
            batch_documents.append({
                "text": chunk["text"],
                "metadata": chunk["metadata"],
                "embedding": emb.values,
            })

        embedded_documents.extend(batch_documents)

        # hand this batch to the caller right away
        if on_batch:
            on_batch(batch_documents)

        done = min(start + batch_size, len(chunks))
        print(f"Embedded {done}/{len(chunks)} chunks")

        # Stay under the free-tier limit (about 100 texts per minute)
        if done < len(chunks):
            time.sleep(pause_seconds)

    return embedded_documents


def generate_query_embedding(query):
    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    response = _embed_with_retry(query)

    return response.embeddings[0].values
import time

from google.genai import errors

from src.embeddings import client

GENERATION_MODEL = "gemini-3.8-flash"


def _generate_with_retry(prompt, max_retries=5):
    """Call Gemini, retrying on temporary errors (per-minute limit, overload)."""
    wait = 5
    for attempt in range(max_retries):
        try:
            return client.models.generate_content(
                model=GENERATION_MODEL,
                contents=prompt,
            )
        except (errors.ServerError, errors.ClientError) as e:
            daily_limit = "PerDay" in str(e)  # daily quota: waiting won't help
            retryable = (e.code == 429 or e.code >= 500) and not daily_limit
            if retryable and attempt < max_retries - 1:
                print(f"Gemini busy (error {e.code}). Waiting {wait}s (retry {attempt + 1})...")
                time.sleep(wait)
                wait = min(wait * 2, 60)
            else:
                raise


def generate_answer(question, retrieved_documents):
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not retrieved_documents:
        return "I couldn't find relevant information in the documents."

    # Prepare context from retrieved chunks
    context_parts = []

    for index, document in enumerate(retrieved_documents, start=1):
        metadata = document["metadata"]

        context_parts.append(
            f"""
            Context {index}:
            Source: {metadata["source"]}
            Page: {metadata["page"]}
            Content:
            {document["text"]}
            """
        )

    context = "\n".join(context_parts)

    prompt = f"""
    You are a document question-answering assistant.

    Answer the user's question using ONLY the information
    provided in the context below.

    Rules:
    1. Do not invent facts or information.
    2. If the context does not contain the answer,
       clearly say that the information is not available.
    3. Keep the answer clear and concise.
    4. Include source and page citations for your answer
       using this format: [Source: filename, Page: number].

    CONTEXT:
    {context}

    USER QUESTION:
    {question}

    ANSWER:
    """

    response = _generate_with_retry(prompt)

    if not response.text:
        return "The model returned no answer. Please try rephrasing your question."

    return response.text
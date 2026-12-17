from pathlib import Path

import streamlit as st
from google.genai import errors

from src.generator import generate_answer
from src.ingestion_pipeline import ingest_document
from src.retriever import search_documents
from src.vector_store import delete_document, list_documents

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="Document Intelligence Assistant", page_icon="📄")
st.title("📄 Document Intelligence Assistant")

# --- Session state: survives Streamlit reruns ---
if "messages" not in st.session_state:
    st.session_state.messages = []      # chat history (for display only)
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0   # changing this resets the uploader


def format_sources(retrieved_documents):
    """Unique 'file - Page N' labels for the chunks used as context."""
    labels = []
    for doc in retrieved_documents:
        meta = doc["metadata"]
        label = f"{meta['source']} - Page {meta['page']}"
        if label not in labels:
            labels.append(label)
    return labels


# --- Sidebar: upload, list and delete documents ---
with st.sidebar:
    st.header("Documents")
    uploaded = st.file_uploader(
        "Upload a PDF",
        type=["pdf"],
        key=f"uploader-{st.session_state.uploader_key}",
    )

    if uploaded is not None:
        safe_name = Path(uploaded.name).name

        # Index only if this filename isn't already in the database
        if safe_name not in list_documents():
            save_path = UPLOAD_DIR / safe_name
            save_path.write_bytes(uploaded.getbuffer())

            with st.spinner("Indexing... large PDFs can take several minutes."):
                try:
                    ingest_document(str(save_path))
                except Exception as e:
                    st.error(f"Could not index this file: {e}")

    st.subheader("Indexed documents")
    documents = list_documents()

    if not documents:
        st.caption("No documents indexed yet.")

    for source, chunk_count in documents.items():
        name_col, button_col = st.columns([4, 1])
        name_col.write(f"{source} ({chunk_count} chunks)")
        if button_col.button("🗑", key=f"delete-{source}", help=f"Delete {source}"):
            delete_document(source)
            # reset the uploader so the deleted file isn't re-indexed automatically
            st.session_state.uploader_key += 1
            st.rerun()

# --- Chat history ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Sources"):
                for label in message["sources"]:
                    st.write(label)

# --- New question ---
question = st.chat_input("Ask a question about your documents")

if question:
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        sources = []
        try:
            with st.spinner("Searching documents..."):
                retrieved = search_documents(question, n_results=3)

            if not retrieved:
                answer = "I couldn't find relevant information in the uploaded documents."
            else:
                with st.spinner("Generating answer..."):
                    answer = generate_answer(question, retrieved)
                # Only show sources when the answer actually cites them
                if "[Source:" in answer:
                    sources = format_sources(retrieved)
        except errors.ServerError:
            answer = "The AI service is busy right now. Please try again in a minute."
        except errors.ClientError as e:
            if e.code == 429 and "PerDay" in str(e):
                answer = "The daily free-tier limit was reached. Please try again tomorrow."
            elif e.code == 429:
                answer = "Too many requests per minute. Please wait a minute and try again."
            else:
                answer = "The AI service rejected the request. Please check your API key and settings."
        except Exception:
            answer = "Something went wrong while answering. Please try again."

        st.markdown(answer)
        if sources:
            with st.expander("Sources"):
                for label in sources:
                    st.write(label)

    st.session_state.messages.append({"role": "user", "content": question})
    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": sources}
    )
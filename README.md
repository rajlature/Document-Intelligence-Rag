# Document Intelligence RAG Assistant

Upload PDF documents, ask questions in plain language, and get answers that are generated only from the documents' content, with the source file and page for each answer.

Built from scratch in Python with Google Gemini and ChromaDB. It does not use LangChain or LlamaIndex, so every stage of the Retrieval-Augmented Generation (RAG) pipeline is visible in the code.

![App home](docs/images/app-home.png)

![Answer with sources](docs/images/app-answer.png)

## Features

- Upload PDFs and index them from the web interface
- Page-level metadata, so every answer can point back to a file and page
- Semantic search with Gemini embeddings and a persistent ChromaDB vector store
- Answers grounded in the retrieved text, with `[Source: file, Page: n]` citations
- A distance threshold that stops unrelated questions from reaching the language model
- Indexed-document list in the sidebar, with delete
- Handling for Gemini rate limits and temporary errors (retry with backoff; daily-quota errors fail fast with a clear message)
- Unit tests that run without calling any API, plus a small retrieval and grounding evaluation

## 🚀 Live Demo

**Try the Document Intelligence RAG Assistant:** [Open Live Demo](https://lnkd.in/p/gTfxMU_U)
Upload a PDF, ask questions in natural language, and explore document-grounded answers with source file and page citations.
> Note: Demo availability and usage may depend on hosting and API limits.

## How it works

```mermaid
flowchart LR
    subgraph Indexing
        A[PDF upload] --> B[PyPDF text extraction<br/>per page]
        B --> C[Chunking<br/>500 chars, 100 overlap]
        C --> D[Gemini embeddings<br/>gemini-embedding-001]
        D --> E[(ChromaDB<br/>cosine distance)]
    end
    subgraph Answering
        Q[Question] --> QE[Query embedding]
        QE --> S[Top-3 search]
        E --> S
        S --> T{Distance<br/>within 0.40?}
        T -- no --> N[Not found message<br/>no LLM call]
        T -- yes --> P[Prompt with context<br/>and citation rules]
        P --> G[Gemini generation]
        G --> R[Answer + sources]
    end
```

1. **Ingestion** reads each PDF page by page (skipping pages with no extractable text), splits the text into overlapping 500-character chunks, embeds them in batches, and stores the vectors with their source, page and chunk index. Records are written with `upsert`, so re-indexing the same file does not create duplicates.
2. **Retrieval** embeds the question, finds the three closest chunks, and discards any chunk whose cosine distance is above 0.40.
3. **Generation** sends the surviving chunks to Gemini with instructions to answer only from that context, say so when the answer is not there, and cite file and page.

## Tech stack

| Purpose | Tool |
|---|---|
| Language | Python |
| PDF text extraction | PyPDF |
| Embeddings and generation | Google Gemini API (`gemini-embedding-001`; the generation model is set in `src/generator.py`) |
| Vector database | ChromaDB (local, persistent) |
| Web interface | Streamlit |
| Tests | pytest |

## Project structure

```
document-intelligence-rag/
├── app.py                    # Streamlit interface
├── src/
│   ├── document_loader.py    # PDF -> pages with metadata
│   ├── text_chunker.py       # fixed-size overlapping chunks
│   ├── embeddings.py         # Gemini embeddings with retry
│   ├── vector_store.py       # ChromaDB storage, listing, deletion
│   ├── retriever.py          # semantic search + distance threshold
│   ├── generator.py          # prompt construction + Gemini answer
│   └── ingestion_pipeline.py # one call: PDF -> indexed
├── tests/                    # pytest suite (Gemini and ChromaDB faked)
├── evaluation/               # retrieval and grounding evaluation scripts
├── requirements.txt
└── .env.example
```

## Setup

Developed and tested on Python 3.14 on Windows.

```powershell
git clone https://github.com/rajlature/Document-Intelligence-Rag.git
cd Document-Intelligence-Rag

python -m venv venv
.\venv\Scripts\Activate.ps1        # macOS/Linux: source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in the project root (see `.env.example`):

```
GEMINI_API_KEY=your_api_key_here
```

You can get a key from [Google AI Studio](https://aistudio.google.com/). Never commit `.env`.

## Run

```powershell
streamlit run app.py
```

Upload a PDF in the sidebar, wait for indexing to finish, then ask questions in the chat box. Full questions work better than single keywords (see Limitations).

## Tests

```powershell
python -m pytest
```

The suite covers the chunker, vector store, retriever, generator, embeddings batching, the ingestion pipeline and the retry logic. Gemini and ChromaDB are replaced with fakes, so the tests need no API key, cost no quota and run in seconds. One test is marked `xfail` and documents a known chunking quirk (see Limitations).

## Evaluation

The evaluation scripts in `evaluation/` were run on a 41-page third-party time-management ebook. The PDF is not included in this repository, so the scripts will not reproduce without a document and expected pages of your own (edit `evaluation/questions.py`).

**Retrieval** (`python -m evaluation.run_retrieval_eval`): 15 answerable questions with expected pages, 10 unanswerable questions.

| Measure | Result |
|---|---|
| Correct page ranked first | 15 / 15 |
| Unanswerable questions rejected by the 0.40 threshold | 9 / 10 |
| Worst distance among correct hits | 0.355 |
| Closest unanswerable question | 0.374 (a same-topic question the book does not cover) |

**Grounding** (`python -m evaluation.run_grounding_check`): on three same-topic questions the book does not answer, one was stopped by the threshold and the two that reached Gemini were correctly answered with "the information is not available".

How to read these numbers:

- It is one document and 25 questions that I wrote, so it shows the pipeline behaves sensibly, not that it generalizes.
- Distance measures topical similarity, not whether the answer exists. A question on a topic close to the document can pass the threshold, and then the prompt is the only safeguard. The margin between answerable and unanswerable questions was 0.019 on this sample.
- The source ebook contains unfinished sections whose text consists of drafting instructions, so questions about those sections can retrieve instructions instead of content.

## Limitations

- **Free-tier limits.** On the free Gemini tier I observed about 100 embedding requests per minute and 20 generated answers per day. Indexing a long PDF takes several minutes because batches are paced to stay under the limit, and heavy testing can exhaust the daily answer quota. Check Google's current limits for your key.
- **Character-based chunking** can split words and sentences, and a short tail can produce a redundant extra chunk.
- **Short queries** such as a single keyword embed poorly and may retrieve nothing relevant.
- **Same-filename uploads** are skipped, not replaced: delete the old document first. Two different files with the same name would share record IDs.
- **No conversation memory.** Each question is answered independently, so follow-ups like "what database does it use?" do not work.
- **Scanned PDFs** (images of text) are not supported because there is no OCR.
- **Sources list.** The sources shown under an answer are the pages of all retrieved chunks, which can include pages the answer text did not cite.
- **Local use only.** There is no authentication or per-user document separation, so do not expose it publicly with private documents.

## Roadmap

- Replace-on-reupload and stable document identifiers
- Conversation memory for follow-up questions
- Sentence-aware chunking and Gemini's retrieval-specific embedding task types, re-measured with the evaluation scripts
- Saving each embedding batch as it completes, so an interrupted upload keeps its progress
- Deployment

## Sample documents

No documents are included in this repository. Use PDFs you have the right to use; anything you upload is stored locally in `data/uploads/` and indexed in `chroma_db/`, both of which are excluded from Git.

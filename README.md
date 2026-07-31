# RAG FastAPI

A production-ready **Retrieval-Augmented Generation (RAG)** API built with FastAPI, ChromaDB, and support for both **Mistral AI** and **OpenAI** providers. Includes a built-in dark-themed Web UI for document ingestion and chat.

![Python](https://img.shields.io/badge/Python-3.14+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.141+-green?logo=fastapi)
![ChromaDB](https://img.shields.io/badge/ChromaDB-1.5+-orange)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## Features

- **Document ingestion** — PDF, TXT, Markdown via file upload or raw text paste
- **Semantic search** — ChromaDB vector store with persistent storage
- **Streaming responses** — Server-Sent Events (SSE) for real-time answers
- **Multi-provider LLM** — Switch between Mistral AI and OpenAI via `.env`
- **API key authentication** — Optional header-based auth
- **Web UI** — Built-in chat interface served at `/`
- **OpenAPI docs** — Swagger UI at `/docs`, ReDoc at `/redoc`

---

## Project Structure

```
RAG_FastAPI/
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── health.py       # GET /health
│   │       ├── ingest.py       # POST /ingest/file, /ingest/text, DELETE /clear
│   │       └── query.py        # POST /query, /query/stream
│   ├── core/
│   │   ├── config.py           # RAGConfig dataclass + Settings
│   │   └── security.py         # API key verification dependency
│   ├── loaders/
│   │   ├── base.py             # DocumentChunk, DocumentLoader ABC
│   │   └── document.py         # PDFLoader, TextLoader
│   ├── models/
│   │   └── schemas.py          # Pydantic request/response models
│   ├── services/
│   │   ├── embeddings.py       # EmbeddingService (Mistral / OpenAI)
│   │   ├── llm.py              # LLMService (Mistral / OpenAI)
│   │   ├── vector_store.py     # ChromaDB wrapper
│   │   └── rag.py              # RAGService — orchestrates everything
│   └── main.py                 # FastAPI app factory
├── static/
│   └── index.html              # Web UI
├── main.py                     # Entrypoint
├── Dockerfile
├── pyproject.toml
└── .env.example
```

---

## Quickstart

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/RAG_FastAPI.git
cd RAG_FastAPI
```

### 2. Create a virtual environment

```bash
# Using uv (recommended)
uv venv
source .venv/bin/activate

# Or using standard venv
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
# Using uv
uv pip install -r pyproject.toml

# Or using pip
pip install -e .
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your credentials (see [Configuration](#configuration)).

### 5. Run the server

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8001
```

| URL | Description |
|-----|-------------|
| `http://127.0.0.1:8001` | Web UI |
| `http://127.0.0.1:8001/docs` | Swagger UI |
| `http://127.0.0.1:8001/redoc` | ReDoc |

---

## Configuration

Copy `.env.example` to `.env` and fill in the values:

```env
# ── LLM Provider ──────────────────────────────────────────
# Options: mistral | openai
LLM_PROVIDER=mistral
EMBEDDING_PROVIDER=mistral

# ── API Keys ───────────────────────────────────────────────
MISTRAL_API_KEY=your_mistral_key
OPENAI_API_KEY=your_openai_key       # only needed if using openai

# ── Authentication ─────────────────────────────────────────
REQUIRE_AUTH=false
API_KEYS=your_api_key_1,your_api_key_2

# ── Vector Store ───────────────────────────────────────────
CHROMA_PERSIST_DIRECTORY=./chroma_db

# ── Server ─────────────────────────────────────────────────
APP_HOST=127.0.0.1
APP_PORT=8001
LOG_LEVEL=INFO
```

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `mistral` | LLM backend: `mistral` or `openai` |
| `EMBEDDING_PROVIDER` | `mistral` | Embedding backend: `mistral` or `openai` |
| `MISTRAL_API_KEY` | — | Required when provider is `mistral` |
| `OPENAI_API_KEY` | — | Required when provider is `openai` |
| `REQUIRE_AUTH` | `false` | Enable API key authentication |
| `API_KEYS` | — | Comma-separated list of valid API keys |
| `CHROMA_PERSIST_DIRECTORY` | `./chroma_db` | Path to persist the vector store |
| `APP_PORT` | `8001` | Port to run the server on |
| `LOG_LEVEL` | `INFO` | Logging level |

---

## API Reference

All endpoints require the `X-API-Key` header when `REQUIRE_AUTH=true`.

### Health

```
GET /health
```

Returns service status.

---

### Ingest a File

```
POST /ingest/file
Content-Type: multipart/form-data

file: <binary>
```

Supported formats: `.pdf`, `.txt`, `.md`

**Response:**
```json
{
  "document_name": "report.pdf",
  "chunks_ingested": 42,
  "document_id": "a3f9...",
  "status": "success"
}
```

---

### Ingest Raw Text

```
POST /ingest/text
Content-Type: multipart/form-data

text: <string>
source: clipboard        # optional label
```

---

### Query

```
POST /query
Content-Type: application/json

{
  "question": "What is the refund policy?",
  "top_k": 5
}
```

**Response:**
```json
{
  "question": "What is the refund policy?",
  "answer": "The refund policy states...",
  "sources": [
    { "content": "...", "source": "report.pdf", "score": 0.312 }
  ],
  "model": "mistral-small-latest",
  "retrieved_count": 3
}
```

---

### Streaming Query

```
POST /query/stream
Content-Type: application/json

{
  "question": "Summarise the document",
  "top_k": 5
}
```

Returns a `text/event-stream` (SSE) response. Each event is a text chunk; the stream ends with `data: [DONE]`.

---

### Clear All Documents

```
DELETE /clear
```

Removes all documents from the vector store.

---

## Docker

### Build and run

```bash
docker build -t rag-fastapi .
docker run -p 8001:8001 --env-file .env rag-fastapi
```

### With Docker Compose (optional)

```yaml
# docker-compose.yml
services:
  api:
    build: .
    ports:
      - "8001:8001"
    env_file: .env
    volumes:
      - ./chroma_db:/app/chroma_db
```

```bash
docker compose up
```

---

## Web UI

The built-in UI is served at `http://127.0.0.1:8001/` and provides:

- Drag-and-drop or click-to-upload file ingestion
- Paste raw text to ingest
- Streaming chat with source attribution
- Clear all documents button

---

## Supported Providers

| Provider | LLM Model | Embedding Model |
|----------|-----------|-----------------|
| Mistral AI | `mistral-small-latest` | `mistral-embed` |
| OpenAI | `gpt-4o-mini` | `text-embedding-3-small` |

Switch providers by changing `LLM_PROVIDER` and `EMBEDDING_PROVIDER` in `.env`.

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `fastapi` | Web framework |
| `uvicorn` | ASGI server |
| `chromadb` | Vector store |
| `langchain-mistralai` | Mistral LLM + embeddings |
| `langchain-openai` | OpenAI LLM + embeddings |
| `pypdf` | PDF parsing |
| `python-dotenv` | Environment variable loading |
| `python-multipart` | File upload support |

---

## License

MIT

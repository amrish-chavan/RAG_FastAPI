# RAG FastAPI - Setup & Run Guide

A production-ready Retrieval-Augmented Generation (RAG) API with FastAPI.
This guide covers setup, configuration, and running the modular version of the project.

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
│   │   └── security.py         # API key verification
│   ├── loaders/
│   │   ├── base.py             # DocumentChunk, DocumentLoader ABC
│   │   └── document.py         # PDFLoader, TextLoader
│   ├── models/
│   │   └── schemas.py          # Pydantic request/response models
│   ├── services/
│   │   ├── embeddings.py       # EmbeddingService (Mistral / OpenAI)
│   │   ├── llm.py              # LLMService (Mistral / OpenAI)
│   │   ├── vector_store.py     # ChromaDB wrapper
│   │   └── rag.py              # RAGService - orchestrates everything
│   └── main.py                 # FastAPI app factory
├── static/
│   └── index.html              # Web UI
├── main.py                     # Entrypoint (imports from app.main)
├── chroma_db/                 # Vector store persistence (auto-created)
├── .env.example               # Example configuration
├── Dockerfile
├── pyproject.toml
└── README.md                  # Project documentation
```

---

## Prerequisites

- Python 3.10+
- Git

---

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/RAG_FastAPI.git
cd RAG_FastAPI
```

---

### 2. Create Virtual Environment

#### Using UV (Recommended)
```bash
uv venv .venv
source .venv/bin/activate  # Linux/Mac
```

#### Using Standard venv
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
```

---

### 3. Install Dependencies

#### Using pip
```bash
pip install -e .
```

#### Manual Installation
```bash
# Core dependencies
pip install fastapi[standard] uvicorn langchain chromadb pypdf python-multipart python-dotenv sqlalchemy

# Provider packages (choose at least one)
pip install langchain-mistralai    # For Mistral (recommended)
pip install langchain-openai      # For OpenAI
```

---

### 4. Configure Environment Variables

Copy the example configuration:
```bash
cp .env.example .env
```

Edit `.env` with your API keys:
```bash
nano .env
```

---

### 5. Run the API

#### Development Mode
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Production Mode
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

---

### 6. Access the API

| URL | Description |
|-----|-------------|
| `http://localhost:8000` | Web UI (chat interface) |
| `http://localhost:8000/docs` | Swagger UI (interactive API docs) |
| `http://localhost:8000/redoc` | ReDoc (alternative docs) |

---

## Configuration

### Environment Variables (`.env`)

```env
# Provider Settings: mistral | openai
LLM_PROVIDER=mistral
EMBEDDING_PROVIDER=mistral

# API Keys
MISTRAL_API_KEY=your_mistral_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

# Authentication
REQUIRE_AUTH=false
API_KEYS=your_api_key_1,your_api_key_2

# Vector Store
CHROMA_PERSIST_DIRECTORY=./chroma_db

# Server
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=INFO
```

### Provider Options

| Provider | LLM Model | Embedding Model |
|----------|-----------|-----------------|
| Mistral | `mistral-small-latest` | `mistral-embed` |
| OpenAI | `gpt-4o-mini` | `text-embedding-3-small` |

---

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/health
```

### Ingest File
```bash
curl -X POST -F "file=@document.pdf" http://localhost:8000/ingest/file
```

### Ingest Text
```bash
curl -X POST -F "text=Your text" -F "source=clipboard" http://localhost:8000/ingest/text
```

### Query
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"question": "What is RAG?"}' \
  http://localhost:8000/query
```

### Streaming Query
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"question": "Explain RAG"}' \
  http://localhost:8000/query/stream
```

### Clear Documents
```bash
curl -X DELETE http://localhost:8000/clear
```

---

## Docker

### Build & Run
```bash
docker build -t rag-fastapi .
docker run -p 8000:8000 --env-file .env rag-fastapi
```

### With Persistent Storage
```bash
docker run -p 8000:8000 --env-file .env \
  -v $(pwd)/chroma_db:/app/chroma_db \
  rag-fastapi
```

---

## Docker Compose

```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    volumes:
      - ./chroma_db:/app/chroma_db
```

Run:
```bash
docker compose up -d
```

---

## Notes

- Get Mistral API key from: [https://console.mistral.ai/](https://console.mistral.ai/)
- Get OpenAI API key from: [https://platform.openai.com/](https://platform.openai.com/)
- Authentication is optional (disabled by default)
- When `REQUIRE_AUTH=true`, include `X-API-KEY` header

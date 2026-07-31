import hashlib
import logging
from pathlib import Path

from app.core.config import RAGConfig, Settings
from app.loaders.base import DocumentChunk
from app.loaders.document import PDFLoader, TextLoader
from app.models.schemas import IngestResponse, QueryResponse
from app.services.llm import LLMService
from app.services.vector_store import VectorStore

logger = logging.getLogger(__name__)


class RAGService:
    def __init__(self, config: RAGConfig | None = None):
        self.config = config or RAGConfig(persist_directory=Settings.CHROMA_PERSIST_DIRECTORY)
        self.vector_store = VectorStore(self.config)
        self.llm = LLMService()
        self.loaders = {
            "pdf": PDFLoader(self.config),
            "txt": TextLoader(self.config),
            "text": TextLoader(self.config),
            "md": TextLoader(self.config),
            "markdown": TextLoader(self.config),
        }
        logger.info("RAGService initialized")

    def ingest_file(self, file_path: str) -> IngestResponse:
        resolved = Path(file_path).resolve()
        ext = resolved.suffix.lower().lstrip(".")
        loader = self.loaders.get(ext)
        if not loader:
            raise ValueError(f"Unsupported file type: {ext}")
        chunks = loader.load(str(resolved))
        self.vector_store.add_chunks(chunks)
        return IngestResponse(
            document_name=resolved.name,
            chunks_ingested=len(chunks),
            document_id=hashlib.sha256(str(resolved).encode()).hexdigest()
        )

    def ingest_text(self, text: str, source: str = "clipboard") -> IngestResponse:
        doc_id = hashlib.sha256(text.encode()).hexdigest()
        step = self.config.chunk_size - self.config.chunk_overlap
        chunks = [
            DocumentChunk(
                content=text[s:s + self.config.chunk_size],
                metadata={"source": source, "file_type": "text"},
                doc_id=doc_id,
                chunk_index=i
            )
            for i, s in enumerate(range(0, len(text), step))
        ]
        self.vector_store.add_chunks(chunks)
        return IngestResponse(document_name=source, chunks_ingested=len(chunks), document_id=doc_id)

    def query(self, question: str, top_k: int = 5) -> QueryResponse:
        docs = self.vector_store.search(query=question, k=top_k)
        if not docs:
            return QueryResponse(
                question=question, answer="No relevant documents found.",
                sources=[], model=self.config.llm_model, retrieved_count=0
            )
        context = "\n\n".join(f"Source: {d['metadata']['source']}\nContent: {d['content']}" for d in docs)
        answer = self.llm.generate(prompt=question, context=context)
        return QueryResponse(
            question=question,
            answer=answer,
            sources=[{
                "content": d["content"][:200] + ("..." if len(d["content"]) > 200 else ""),
                "source": d["metadata"]["source"],
                "score": d["score"]
            } for d in docs],
            model=self.config.llm_model,
            retrieved_count=len(docs)
        )

    def stream_query(self, question: str, top_k: int = 5):
        docs = self.vector_store.search(query=question, k=top_k)
        if not docs:
            yield "No relevant documents found."
            return
        context = "\n\n".join(f"Source: {d['metadata']['source']}\nContent: {d['content']}" for d in docs)
        yield from self.llm.stream_generate(prompt=question, context=context)

    def clear(self):
        self.vector_store.clear()

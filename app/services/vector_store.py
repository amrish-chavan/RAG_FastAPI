from typing import Any, Dict, List

from app.core.config import RAGConfig
from app.loaders.base import DocumentChunk
from app.services.embeddings import EmbeddingService


class VectorStore:
    def __init__(self, config: RAGConfig):
        self.config = config
        try:
            import chromadb
            self._client = chromadb.PersistentClient(path=config.persist_directory)
            self._collection = self._client.get_or_create_collection(name=config.collection_name)
        except ImportError:
            raise ImportError("chromadb required: pip install chromadb")

    def add_chunks(self, chunks: List[DocumentChunk]) -> int:
        embedder = EmbeddingService()
        self._collection.add(
            ids=[f"{c.doc_id}_{c.chunk_index}" for c in chunks],
            embeddings=embedder.embed_texts([c.content for c in chunks]),
            documents=[c.content for c in chunks],
            metadatas=[c.metadata for c in chunks]
        )
        return len(chunks)

    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        embedder = EmbeddingService()
        results = self._collection.query(
            query_embeddings=[embedder.embed_text(query)],
            n_results=k
        )
        return [
            {
                "id": results["ids"][0][i],
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "score": float(results["distances"][0][i])
            }
            for i in range(len(results["ids"][0]))
        ]

    def clear(self):
        self._client.delete_collection(self.config.collection_name)
        self._collection = self._client.create_collection(name=self.config.collection_name)

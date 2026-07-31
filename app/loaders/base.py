import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

from app.core.config import RAGConfig


@dataclass
class DocumentChunk:
    content: str
    metadata: Dict[str, Any]
    doc_id: str
    chunk_index: int


class DocumentLoader(ABC):
    @abstractmethod
    def load(self, file_path: str) -> List[DocumentChunk]:
        pass


def _chunk_text(text: str, config: RAGConfig, doc_id: str, metadata: Dict) -> List[DocumentChunk]:
    chunks = []
    step = config.chunk_size - config.chunk_overlap
    for idx, start in enumerate(range(0, len(text), step)):
        chunks.append(DocumentChunk(
            content=text[start:start + config.chunk_size],
            metadata=metadata,
            doc_id=doc_id,
            chunk_index=idx
        ))
    return chunks

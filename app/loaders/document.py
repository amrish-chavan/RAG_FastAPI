import hashlib
from pathlib import Path
from typing import List

from app.core.config import RAGConfig
from app.loaders.base import DocumentChunk, DocumentLoader, _chunk_text


class PDFLoader(DocumentLoader):
    def __init__(self, config: RAGConfig):
        self.config = config
        try:
            import pypdf  # noqa: F401
        except ImportError:
            raise ImportError("PDFLoader requires pypdf: pip install pypdf")

    def load(self, file_path: str) -> List[DocumentChunk]:
        import pypdf

        doc_id = hashlib.md5(file_path.encode()).hexdigest()
        chunks = []

        with open(file_path, "rb") as f:
            reader = pypdf.PdfReader(f)
            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                chunks.extend(_chunk_text(
                    text, self.config, doc_id,
                    {"source": file_path, "page": i + 1, "file_type": "pdf"}
                ))
        return chunks


class TextLoader(DocumentLoader):
    def __init__(self, config: RAGConfig):
        self.config = config

    def load(self, file_path: str) -> List[DocumentChunk]:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

        doc_id = hashlib.md5(file_path.encode()).hexdigest()
        ext = Path(file_path).suffix.lstrip(".")
        return _chunk_text(
            text, self.config, doc_id,
            {"source": file_path, "file_type": ext or "text"}
        )

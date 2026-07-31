from typing import List

from app.core.config import Settings


class EmbeddingService:
    def __init__(self, provider: str = None, model: str = None):
        self.provider = provider or Settings.EMBEDDING_PROVIDER

        if self.provider == "mistral":
            from langchain_mistralai import MistralAIEmbeddings
            self._embeddings = MistralAIEmbeddings(
                model=model or "mistral-embed",
                api_key=Settings.MISTRAL_API_KEY
            )
        elif self.provider == "openai":
            from langchain_openai import OpenAIEmbeddings
            self._embeddings = OpenAIEmbeddings(
                model=model or "text-embedding-3-small",
                openai_api_key=Settings.OPENAI_API_KEY
            )
        else:
            raise ValueError(f"Unsupported embedding provider: {self.provider}")

    def embed_text(self, text: str) -> List[float]:
        return self._embeddings.embed_query(text)

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        return self._embeddings.embed_documents(texts)

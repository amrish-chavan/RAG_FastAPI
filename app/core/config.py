import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class RAGConfig:
    chunk_size: int = 1000
    chunk_overlap: int = 200
    embedding_model: str = "mistral-embed"
    llm_model: str = "mistral-small-latest"
    top_k: int = 5
    temperature: float = 0.7
    persist_directory: str = "./chroma_db"
    collection_name: str = "rag_documents"


class Settings:
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    MISTRAL_API_KEY: str = os.getenv("MISTRAL_API_KEY", "")
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "mistral")
    EMBEDDING_PROVIDER: str = os.getenv("EMBEDDING_PROVIDER", "mistral")
    CHROMA_PERSIST_DIRECTORY: str = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.getenv("APP_PORT", "8001"))
    API_KEYS: list = [k.strip() for k in os.getenv("API_KEYS", "").split(",") if k.strip()]
    REQUIRE_AUTH: bool = os.getenv("REQUIRE_AUTH", "false").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def validate(cls):
        if cls.LLM_PROVIDER == "openai" and not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        if cls.LLM_PROVIDER == "mistral" and not cls.MISTRAL_API_KEY:
            raise ValueError("MISTRAL_API_KEY is required when LLM_PROVIDER=mistral")

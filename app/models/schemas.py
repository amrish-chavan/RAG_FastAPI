from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DocumentIngestRequest(BaseModel):
    document_type: str = Field(..., description="Type: pdf, text, database")
    connection_string: Optional[str] = None
    query: Optional[str] = None


class QueryRequest(BaseModel):
    question: str = Field(..., description="The question to ask")
    top_k: Optional[int] = Field(5, description="Number of documents to retrieve")
    stream: Optional[bool] = Field(False)


class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: List[Dict[str, Any]] = Field(default_factory=list)
    model: str
    retrieved_count: int


class IngestResponse(BaseModel):
    document_name: str
    chunks_ingested: int
    document_id: str
    status: str = "success"


class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"
    components: Dict[str, str] = Field(default_factory=dict)


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None

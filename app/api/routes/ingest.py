import os
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app.core.security import verify_api_key
from app.models.schemas import IngestResponse
from app.services.rag import RAGService

router = APIRouter()
_rag: RAGService = None


def get_rag() -> RAGService:
    return _rag


def init_rag(rag: RAGService):
    global _rag
    _rag = rag


@router.post("/ingest/file", response_model=IngestResponse, dependencies=[Depends(verify_api_key)])
async def ingest_file(file: UploadFile = File(...)):
    temp_path = f"/tmp/{file.filename}"
    try:
        with open(temp_path, "wb") as f:
            f.write(await file.read())
        return get_rag().ingest_file(temp_path)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@router.post("/ingest/text", response_model=IngestResponse, dependencies=[Depends(verify_api_key)])
async def ingest_text(text: str = Form(...), source: str = Form("clipboard")):
    return get_rag().ingest_text(text=text, source=source)


@router.delete("/clear", dependencies=[Depends(verify_api_key)])
async def clear_documents():
    get_rag().clear()
    return {"status": "success", "message": "All documents cleared"}

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.api.routes.ingest import get_rag
from app.core.security import verify_api_key
from app.models.schemas import QueryRequest, QueryResponse

router = APIRouter()


@router.post("/query", response_model=QueryResponse, dependencies=[Depends(verify_api_key)])
async def query(request: QueryRequest):
    return get_rag().query(question=request.question, top_k=request.top_k or 5)


@router.post("/query/stream", dependencies=[Depends(verify_api_key)])
async def query_stream(request: QueryRequest):
    async def generate():
        for chunk in get_rag().stream_query(question=request.question, top_k=request.top_k or 5):
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import health, ingest, query
from app.api.routes.ingest import init_rag
from app.core.config import Settings
from app.models.schemas import ErrorResponse
from app.services.rag import RAGService

logging.basicConfig(
    level=getattr(logging, Settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title="RAG API",
        description="Production-Ready Retrieval-Augmented Generation API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(health.router, tags=["Health"])
    app.include_router(ingest.router, tags=["Ingestion"])
    app.include_router(query.router, tags=["Query"])

    # Static files (Web UI)
    app.mount("/static", StaticFiles(directory="static"), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_ui():
        return FileResponse("static/index.html")

    @app.on_event("startup")
    async def startup():
        Settings.validate()
        init_rag(RAGService())
        logger.info("RAG API started")

    @app.exception_handler(Exception)
    async def generic_exception_handler(request, exc):
        logger.error(f"Unhandled error: {exc}")
        return JSONResponse(status_code=500, content=ErrorResponse(error="Internal server error", detail=str(exc)).dict())

    return app

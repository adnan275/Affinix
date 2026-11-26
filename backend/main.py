from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.core.config import settings
from backend.data.seed_db import seed_database
from backend.search.index_manager import IndexManager

from backend.api.routes_search import router as search_router
from backend.api.routes_jobs import router as jobs_router
from backend.api.routes_candidates import router as candidates_router
from backend.api.routes_agent import router as agent_router
from backend.api.routes_eval import router as eval_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_database()
    IndexManager.get_instance().rebuild_index()
    yield

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search_router)
app.include_router(jobs_router)
app.include_router(candidates_router)
app.include_router(agent_router)
app.include_router(eval_router)

@app.get("/api/health")
def healthcheck():
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "total_jobs_indexed": len(IndexManager.get_instance().jobs_cache)
    }

frontend_dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=str(frontend_dist / "assets")), name="static_assets")

    @app.get("/{full_path:path}")
    def serve_frontend_spa(full_path: str):
        file_path = frontend_dist / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(
            frontend_dist / "index.html",
            headers={"Cache-Control": "no-cache, no-store, must-revalidate"}
        )

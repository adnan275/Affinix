from fastapi import APIRouter, Query
from typing import Optional
from backend.models.schemas import SearchResponse, SearchQuery
from backend.search.index_manager import IndexManager
from backend.agent.memory import MemoryManager

router = APIRouter(prefix="/api/search", tags=["Search"])

@router.post("", response_model=SearchResponse)
def search_jobs(payload: SearchQuery):
    mgr = IndexManager.get_instance()
    filters = {}
    if payload.seniority:
        filters["seniority"] = payload.seniority
    if payload.work_mode:
        filters["work_mode"] = payload.work_mode
    if payload.min_salary:
        filters["min_salary"] = payload.min_salary
    if payload.location:
        filters["location"] = payload.location

    candidate_profile = None
    if payload.candidate_id:
        mem = MemoryManager(candidate_id=payload.candidate_id)
        candidate_profile = mem.get_candidate_profile()

    results = mgr.search_jobs(
        query=payload.query,
        mode=payload.mode,
        filters=filters,
        candidate_profile=candidate_profile,
        limit=payload.limit
    )

    return SearchResponse(
        total=len(results),
        mode=payload.mode,
        query=payload.query,
        results=results
    )

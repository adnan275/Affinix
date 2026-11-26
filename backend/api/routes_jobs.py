import uuid
import json
import random
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from backend.core.database import db_session, get_db_connection
from backend.models.schemas import JobResponse, JobCreate
from backend.search.index_manager import IndexManager

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])

@router.get("", response_model=List[JobResponse])
def list_jobs(limit: int = 50, status: str = "active"):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE status = ? ORDER BY created_at DESC LIMIT ?;", (status, limit))
    rows = cursor.fetchall()
    conn.close()

    results = []
    for r in rows:
        d = dict(r)
        if isinstance(d.get("skills"), str):
            try:
                d["skills"] = json.loads(d["skills"])
            except Exception:
                d["skills"] = []
        results.append(JobResponse(**d))
    return results

@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE id = ?;", (job_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Job not found")
    d = dict(row)
    if isinstance(d.get("skills"), str):
        try:
            d["skills"] = json.loads(d["skills"])
        except Exception:
            d["skills"] = []
    return JobResponse(**d)

@router.post("", response_model=JobResponse)
def create_job(payload: JobCreate):
    job_id = payload.id or f"job-custom-{uuid.uuid4().hex[:6]}"
    with db_session() as conn:
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO jobs (id, title, company, description, requirements, skills, seniority_level, work_mode, location, salary_min, salary_max, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            job_id, payload.title, payload.company, payload.description, payload.requirements,
            json.dumps(payload.skills), payload.seniority_level, payload.work_mode, payload.location,
            payload.salary_min, payload.salary_max, payload.status
        ))

    mgr = IndexManager.get_instance()
    job_dict = payload.model_dump()
    job_dict["id"] = job_id
    mgr.add_or_update_job(job_dict)

    return JobResponse(**job_dict)

@router.post("/simulate-ingest")
def simulate_ingest_stream():
    templates = [
        {
            "title": "Autonomous AI Agent Engineer",
            "company": "Nexus Brain",
            "description": "Design autonomous LLM agents with multi-hop tool execution, episodic memory retrieval, and self-eval loops.",
            "requirements": "Proficiency in Python, LangChain, semantic vectors, asyncio, and fast inference engines.",
            "skills": ["Python", "LLM", "RAG", "Docker", "FastAPI"],
            "seniority_level": "Senior",
            "work_mode": "Remote",
            "location": "San Francisco, CA",
            "salary_min": 170000,
            "salary_max": 220000
        },
        {
            "title": "High-Throughput Go Backend Developer",
            "company": "Krypton Layer",
            "description": "Build resilient gRPC streaming microservices with Kafka message queues and PostgreSQL transactional data stores.",
            "requirements": "Strong Go experience, concurrent worker pools, Redis caching, and Docker deployments.",
            "skills": ["Go", "Distributed Systems", "Kafka", "PostgreSQL", "Docker"],
            "seniority_level": "Mid",
            "work_mode": "Remote",
            "location": "Austin, TX",
            "salary_min": 135000,
            "salary_max": 175000
        },
        {
            "title": "Principal Vector Search & Retrieval Scientist",
            "company": "DeepIndex",
            "description": "Develop hybrid search pipelines combining BM25 keyword matching with learned dense embeddings and reciprocal rank fusion.",
            "requirements": "Information retrieval background, BM25 tuning, PyTorch, Milvus/Qdrant, and NDCG benchmark evaluation.",
            "skills": ["Search Relevance", "BM25", "Python", "Vector Databases", "Embeddings"],
            "seniority_level": "Staff",
            "work_mode": "Remote",
            "location": "New York, NY",
            "salary_min": 210000,
            "salary_max": 265000
        }
    ]

    selected = random.choice(templates)
    job_id = f"job-stream-{uuid.uuid4().hex[:6]}"
    
    with db_session() as conn:
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO jobs (id, title, company, description, requirements, skills, seniority_level, work_mode, location, salary_min, salary_max, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active')
        """, (
            job_id, selected["title"], selected["company"], selected["description"], selected["requirements"],
            json.dumps(selected["skills"]), selected["seniority_level"], selected["work_mode"], selected["location"],
            selected["salary_min"], selected["salary_max"]
        ))

    mgr = IndexManager.get_instance()
    job_dict = dict(selected)
    job_dict["id"] = job_id
    job_dict["status"] = "active"
    mgr.add_or_update_job(job_dict)

    return {
        "status": "ingested",
        "job": job_dict,
        "indexed_total": len(mgr.jobs_cache)
    }

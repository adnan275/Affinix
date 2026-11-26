import uuid
import re
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from backend.core.database import db_session, get_db_connection
from backend.models.schemas import (
    CandidateResponse,
    CandidateCreate,
    ResumeParseRequest,
    ResumeParseResponse,
    CandidateSkill
)
from backend.agent.tools import KNOWN_SKILLS

router = APIRouter(prefix="/api/candidates", tags=["Candidates"])

@router.get("", response_model=List[CandidateResponse])
def list_candidates():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates ORDER BY created_at DESC;")
    rows = cursor.fetchall()
    
    candidates = []
    for r in rows:
        c = dict(r)
        cursor.execute("SELECT skill_name, proficiency, years_experience FROM candidate_skills WHERE candidate_id = ?;", (c["id"],))
        c["skills"] = [CandidateSkill(**dict(sk)) for sk in cursor.fetchall()]
        candidates.append(CandidateResponse(**c))
        
    conn.close()
    return candidates

@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_candidate(candidate_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates WHERE id = ?;", (candidate_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Candidate not found")
        
    c = dict(row)
    cursor.execute("SELECT skill_name, proficiency, years_experience FROM candidate_skills WHERE candidate_id = ?;", (c["id"],))
    c["skills"] = [CandidateSkill(**dict(sk)) for sk in cursor.fetchall()]
    conn.close()
    return CandidateResponse(**c)

@router.post("/parse-resume", response_model=ResumeParseResponse)
def parse_resume(payload: ResumeParseRequest):
    text = payload.raw_text.lower()
    
    email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", payload.raw_text)
    email = email_match.group(0) if email_match else "applicant@example.com"
    
    first_line = payload.raw_text.strip().split("\n")[0].strip()
    name = first_line if len(first_line.split()) in (2, 3) else "Engineering Candidate"

    years_match = re.search(r"(\d+)\+?\s+years?", text)
    years = int(years_match.group(1)) if years_match else 3

    found_skills = []
    for sk in KNOWN_SKILLS:
        if re.search(r"\b" + re.escape(sk) + r"\b", text):
            found_skills.append(sk)

    suggested_roles = []
    if any(s in found_skills for s in ["llm", "rag", "pytorch", "transformers", "vector databases"]):
        suggested_roles.append("AI / LLM Engineer")
    if any(s in found_skills for s in ["go", "distributed systems", "kafka", "microservices"]):
        suggested_roles.append("Backend Distributed Systems Engineer")
    if any(s in found_skills for s in ["react", "typescript", "tailwind css", "next.js"]):
        suggested_roles.append("Full Stack Developer")
    if not suggested_roles:
        suggested_roles.append("Software Engineer")

    headline = f"{suggested_roles[0]} with {years}+ years building scalable systems"
    summary = f"Results-driven engineer skilled in {', '.join(found_skills[:4])}. Focused on building high performance software."

    return ResumeParseResponse(
        full_name=name,
        email=email,
        headline=headline,
        summary=summary,
        years_experience=years,
        skills=found_skills,
        suggested_roles=suggested_roles
    )

@router.post("", response_model=CandidateResponse)
def create_candidate(payload: CandidateCreate):
    cand_id = payload.id or f"cand-{uuid.uuid4().hex[:6]}"
    with db_session() as conn:
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO candidates (id, full_name, email, headline, summary, years_experience, preferred_role, preferred_work_mode, expected_salary, location)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            cand_id, payload.full_name, payload.email, payload.headline, payload.summary,
            payload.years_experience, payload.preferred_role, payload.preferred_work_mode,
            payload.expected_salary, payload.location
        ))
        
        for sk in payload.skills:
            cursor.execute("""
            INSERT INTO candidate_skills (candidate_id, skill_name, proficiency, years_experience)
            VALUES (?, ?, ?, ?)
            """, (cand_id, sk.skill_name, sk.proficiency, sk.years_experience))

    return get_candidate(cand_id)

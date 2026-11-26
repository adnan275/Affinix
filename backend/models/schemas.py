from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class JobBase(BaseModel):
    title: str
    company: str
    description: str
    requirements: str
    skills: List[str]
    seniority_level: str
    work_mode: str
    location: str
    salary_min: int
    salary_max: int
    status: str = "active"

class JobCreate(JobBase):
    id: Optional[str] = None

class JobResponse(JobBase):
    id: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

class CandidateSkill(BaseModel):
    skill_name: str
    proficiency: str = "intermediate"
    years_experience: float = 1.0

class CandidateBase(BaseModel):
    full_name: str
    email: str
    headline: str
    summary: str
    years_experience: int
    preferred_role: str
    preferred_work_mode: str
    expected_salary: int
    location: str

class CandidateCreate(CandidateBase):
    id: Optional[str] = None
    skills: List[CandidateSkill] = []

class CandidateResponse(CandidateBase):
    id: str
    skills: List[CandidateSkill] = []
    created_at: Optional[str] = None

class SearchQuery(BaseModel):
    query: str
    mode: str = "hybrid"
    seniority: Optional[str] = None
    work_mode: Optional[str] = None
    min_salary: Optional[int] = None
    location: Optional[str] = None
    limit: int = 10
    candidate_id: Optional[str] = None

class MatchBreakdown(BaseModel):
    semantic_score: float
    bm25_score: float
    skill_overlap_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    experience_fit_score: float
    salary_fit_score: float
    final_score: float
    reasoning: str

class ScoredJob(BaseModel):
    job: JobResponse
    score: float
    breakdown: Optional[MatchBreakdown] = None

class SearchResponse(BaseModel):
    total: int
    mode: str
    query: str
    results: List[ScoredJob]

class AgentToolCall(BaseModel):
    name: str
    arguments: Dict[str, Any]
    output: Optional[Any] = None

class AgentMessage(BaseModel):
    role: str
    content: str
    tool_calls: Optional[List[AgentToolCall]] = None
    created_at: Optional[str] = None

class AgentChatRequest(BaseModel):
    session_id: Optional[str] = None
    candidate_id: Optional[str] = None
    message: str

class AgentChatResponse(BaseModel):
    session_id: str
    reply: str
    structured_reasoning: Optional[Dict[str, Any]] = None
    tool_calls: List[AgentToolCall] = []
    active_memory: List[Dict[str, Any]] = []

class ResumeParseRequest(BaseModel):
    raw_text: str

class ResumeParseResponse(BaseModel):
    full_name: str
    email: str
    headline: str
    summary: str
    years_experience: int
    skills: List[str]
    suggested_roles: List[str]

class EvalMetricResult(BaseModel):
    run_id: str
    run_name: str
    total_queries: int
    mrr: float
    precision_at_3: float
    precision_at_5: float
    recall_at_5: float
    ndcg_at_5: float
    faithfulness_score: float
    avg_latency_ms: float
    details: List[Dict[str, Any]] = []

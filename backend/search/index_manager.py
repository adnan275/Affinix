import json
from typing import Dict, Any, List, Optional
from backend.core.database import db_session, get_db_connection
from backend.search.bm25 import BM25Index
from backend.search.embeddings import VectorIndex, DenseVectorEncoder
from backend.search.hybrid_retriever import HybridRetriever
from backend.search.reranker import CandidateJobReranker
from backend.models.schemas import ScoredJob, JobResponse

class IndexManager:
    _instance: Optional["IndexManager"] = None

    def __init__(self):
        self.bm25 = BM25Index()
        self.encoder = DenseVectorEncoder(dim=128)
        self.vector = VectorIndex(encoder=self.encoder)
        self.retriever = HybridRetriever(self.bm25, self.vector)
        self.reranker = CandidateJobReranker()
        self.jobs_cache: Dict[str, Dict[str, Any]] = {}
        self.rebuild_index()

    @classmethod
    def get_instance(cls) -> "IndexManager":
        if cls._instance is None:
            cls._instance = IndexManager()
        return cls._instance

    def _format_job_text(self, job: Dict[str, Any]) -> str:
        skills = job.get("skills", [])
        if isinstance(skills, str):
            try:
                skills = json.loads(skills)
            except Exception:
                skills = []
        skills_text = " ".join(skills)
        return f"{job.get('title', '')} {job.get('company', '')} {job.get('description', '')} {job.get('requirements', '')} {skills_text} {job.get('seniority_level', '')} {job.get('location', '')}"

    def rebuild_index(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM jobs WHERE status = 'active';")
        rows = cursor.fetchall()
        conn.close()

        self.jobs_cache.clear()
        for row in rows:
            job_dict = dict(row)
            if isinstance(job_dict.get("skills"), str):
                try:
                    job_dict["skills"] = json.loads(job_dict["skills"])
                except Exception:
                    job_dict["skills"] = []
            doc_id = job_dict["id"]
            self.jobs_cache[doc_id] = job_dict
            text = self._format_job_text(job_dict)
            self.bm25.index_document(doc_id, text)
            self.vector.index_document(doc_id, text)

    def add_or_update_job(self, job_dict: Dict[str, Any]):
        doc_id = job_dict["id"]
        if isinstance(job_dict.get("skills"), str):
            try:
                job_dict["skills"] = json.loads(job_dict["skills"])
            except Exception:
                job_dict["skills"] = []
        self.jobs_cache[doc_id] = job_dict
        text = self._format_job_text(job_dict)
        self.bm25.index_document(doc_id, text)
        self.vector.index_document(doc_id, text)

    def remove_job(self, job_id: str):
        self.jobs_cache.pop(job_id, None)
        self.bm25.remove_document(job_id)
        self.vector.remove_document(job_id)

    def search_jobs(
        self,
        query: str,
        mode: str = "hybrid",
        filters: Optional[Dict[str, Any]] = None,
        candidate_profile: Optional[Dict[str, Any]] = None,
        limit: int = 10
    ) -> List[ScoredJob]:
        scored_tuples = self.retriever.retrieve(
            query=query,
            mode=mode,
            top_k=limit * 2,
            metadata_filter=filters,
            job_metadata_lookup=self.jobs_cache
        )

        results: List[ScoredJob] = []
        for doc_id, base_score, sub_scores in scored_tuples:
            job_data = self.jobs_cache.get(doc_id)
            if not job_data:
                continue

            job_resp = JobResponse(
                id=job_data["id"],
                title=job_data["title"],
                company=job_data["company"],
                description=job_data["description"],
                requirements=job_data["requirements"],
                skills=job_data["skills"],
                seniority_level=job_data["seniority_level"],
                work_mode=job_data["work_mode"],
                location=job_data["location"],
                salary_min=job_data["salary_min"],
                salary_max=job_data["salary_max"],
                status=job_data.get("status", "active"),
                created_at=job_data.get("created_at"),
                updated_at=job_data.get("updated_at")
            )

            breakdown = None
            final_score = base_score
            if candidate_profile:
                breakdown = self.reranker.evaluate_fit(
                    candidate=candidate_profile,
                    job=job_data,
                    semantic_score=sub_scores.get("semantic", 0.5),
                    bm25_score=sub_scores.get("bm25", 0.5)
                )
                final_score = breakdown.final_score

            results.append(ScoredJob(
                job=job_resp,
                score=round(final_score, 4),
                breakdown=breakdown
            ))

        if candidate_profile:
            results.sort(key=lambda x: x.score, reverse=True)

        return results[:limit]

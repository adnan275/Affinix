from typing import List, Dict, Any, Set

BENCHMARK_QUERIES: List[Dict[str, Any]] = [
    {
        "query": "Senior AI engineer LLM agents and RAG pipelines",
        "expected_job_ids": ["job-ai-01", "job-ai-03", "job-nlp-01"],
        "category": "ai_llm"
    },
    {
        "query": "Distributed systems Go backend Kafka and microservices",
        "expected_job_ids": ["job-be-01", "job-be-02"],
        "category": "distributed_systems"
    },
    {
        "query": "FastAPI Python backend developer PostgreSQL",
        "expected_job_ids": ["job-be-02", "job-ai-01"],
        "category": "backend_python"
    },
    {
        "query": "Full stack React TypeScript Tailwind developer",
        "expected_job_ids": ["job-fs-02", "job-fs-01", "job-fe-01"],
        "category": "frontend_fullstack"
    },
    {
        "query": "Kubernetes Terraform Docker platform engineer",
        "expected_job_ids": ["job-devops-01", "job-ai-02"],
        "category": "devops_platform"
    },
    {
        "query": "Recommendation systems two tower model vector search",
        "expected_job_ids": ["job-ds-01", "job-nlp-01", "job-ai-01"],
        "category": "data_science_recsys"
    },
    {
        "query": "Search relevance BM25 hybrid embeddings information retrieval",
        "expected_job_ids": ["job-nlp-01", "job-ai-01", "job-ds-01"],
        "category": "search_nlp"
    },
    {
        "query": "Machine learning infra PyTorch CUDA vLLM inference",
        "expected_job_ids": ["job-ai-02", "job-ai-01"],
        "category": "ml_infra"
    },
    {
        "query": "UI design system components accessible React",
        "expected_job_ids": ["job-fe-01", "job-fs-02"],
        "category": "frontend_ui"
    },
    {
        "query": "Technical Product Manager AI developer platform",
        "expected_job_ids": ["job-pm-01"],
        "category": "product_management"
    }
]

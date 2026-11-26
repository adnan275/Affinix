from fastapi import APIRouter
from typing import List, Dict, Any
from backend.models.schemas import EvalMetricResult
from backend.evaluation.eval_runner import EvaluationRunner

router = APIRouter(prefix="/api/eval", tags=["Evaluation"])

@router.post("/run", response_model=EvalMetricResult)
def trigger_eval_run(run_name: str = "Standard Retrieval & RAG Benchmark", mode: str = "hybrid"):
    runner = EvaluationRunner()
    result = runner.run_benchmark(run_name=run_name, mode=mode)
    return result

@router.get("/history")
def get_eval_history(limit: int = 10):
    runner = EvaluationRunner()
    return runner.get_eval_history(limit=limit)

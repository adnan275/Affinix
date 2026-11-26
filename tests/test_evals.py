import pytest
from backend.evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
    ndcg_at_k,
    evaluate_faithfulness
)
from backend.evaluation.eval_runner import EvaluationRunner
from backend.data.seed_db import seed_database

@pytest.fixture(autouse=True)
def setup_db():
    seed_database()

def test_metrics_calculation():
    retrieved = ["docA", "docB", "docC", "docD"]
    ground_truth = {"docB", "docX"}

    rr = reciprocal_rank(retrieved, ground_truth)
    assert rr == 0.5

    p2 = precision_at_k(retrieved, ground_truth, k=2)
    assert p2 == 0.5

    r4 = recall_at_k(retrieved, ground_truth, k=4)
    assert r4 == 0.5

    ndcg = ndcg_at_k(retrieved, ground_truth, k=4)
    assert ndcg > 0.0

def test_faithfulness_metric():
    sources = ["Senior AI Engineer role requiring Python and PyTorch."]
    text = "Requires Python and PyTorch for AI engineering."
    score = evaluate_faithfulness(text, sources)
    assert score >= 0.7

def test_evaluation_runner():
    runner = EvaluationRunner()
    result = runner.run_benchmark(run_name="Test Benchmark", mode="hybrid")
    assert result.total_queries > 0
    assert result.mrr > 0.5
    assert result.precision_at_3 > 0.3
    assert result.faithfulness_score > 0.5

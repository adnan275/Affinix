import time
import uuid
import json
from typing import Dict, Any, List
from backend.core.database import db_session, get_db_connection
from backend.search.index_manager import IndexManager
from backend.evaluation.benchmark import BENCHMARK_QUERIES
from backend.evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
    ndcg_at_k,
    evaluate_faithfulness
)
from backend.models.schemas import EvalMetricResult

class EvaluationRunner:
    def __init__(self):
        self.index_mgr = IndexManager.get_instance()

    def run_benchmark(self, run_name: str = "Standard Retrieval & RAG Benchmark", mode: str = "hybrid") -> EvalMetricResult:
        run_id = f"eval-{uuid.uuid4().hex[:8]}"
        mrr_total = 0.0
        p3_total = 0.0
        p5_total = 0.0
        r5_total = 0.0
        ndcg_total = 0.0
        faithfulness_total = 0.0
        latencies = []
        detailed_records = []

        total_queries = len(BENCHMARK_QUERIES)

        for item in BENCHMARK_QUERIES:
            query = item["query"]
            ground_truth = set(item["expected_job_ids"])

            start_t = time.perf_counter()
            search_results = self.index_mgr.search_jobs(query=query, mode=mode, limit=5)
            elapsed_ms = (time.perf_counter() - start_t) * 1000.0
            latencies.append(elapsed_ms)

            retrieved_ids = [r.job.id for r in search_results]

            rr = reciprocal_rank(retrieved_ids, ground_truth)
            p3 = precision_at_k(retrieved_ids, ground_truth, k=3)
            p5 = precision_at_k(retrieved_ids, ground_truth, k=5)
            r5 = recall_at_k(retrieved_ids, ground_truth, k=5)
            ndcg5 = ndcg_at_k(retrieved_ids, ground_truth, k=5)

            context_texts = [f"{r.job.title} {r.job.description}" for r in search_results]
            synthetic_gen = f"Recommended roles matching {query} include {search_results[0].job.title if search_results else 'Engineer'} at {search_results[0].job.company if search_results else 'Company'}."
            faithfulness = evaluate_faithfulness(synthetic_gen, context_texts)

            mrr_total += rr
            p3_total += p3
            p5_total += p5
            r5_total += r5
            ndcg_total += ndcg5
            faithfulness_total += faithfulness

            detailed_records.append({
                "query": query,
                "category": item["category"],
                "retrieved": retrieved_ids,
                "expected": list(ground_truth),
                "reciprocal_rank": round(rr, 3),
                "precision_at_3": round(p3, 3),
                "precision_at_5": round(p5, 3),
                "recall_at_5": round(r5, 3),
                "ndcg_at_5": round(ndcg5, 3),
                "faithfulness": faithfulness,
                "latency_ms": round(elapsed_ms, 2)
            })

        avg_mrr = round(mrr_total / total_queries, 4) if total_queries > 0 else 0.0
        avg_p3 = round(p3_total / total_queries, 4) if total_queries > 0 else 0.0
        avg_p5 = round(p5_total / total_queries, 4) if total_queries > 0 else 0.0
        avg_r5 = round(r5_total / total_queries, 4) if total_queries > 0 else 0.0
        avg_ndcg5 = round(ndcg_total / total_queries, 4) if total_queries > 0 else 0.0
        avg_faithfulness = round(faithfulness_total / total_queries, 4) if total_queries > 0 else 0.0
        avg_latency = round(sum(latencies) / len(latencies), 2) if latencies else 0.0

        with db_session() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO eval_runs (id, run_name, test_suite_name, total_queries, mrr, precision_at_3, precision_at_5, recall_at_5, ndcg_at_5, faithfulness_score, avg_latency_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                run_id, f"{run_name} ({mode.upper()})", "Core Benchmark Suite v1",
                total_queries, avg_mrr, avg_p3, avg_p5, avg_r5, avg_ndcg5, avg_faithfulness, avg_latency
            ))

            for rec in detailed_records:
                cursor.execute("""
                INSERT INTO eval_query_results (run_id, query_text, retrieved_job_ids_json, expected_job_ids_json, precision_at_k, recall_at_k, ndcg, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    run_id, rec["query"], json.dumps(rec["retrieved"]), json.dumps(rec["expected"]),
                    rec["precision_at_5"], rec["recall_at_5"], rec["ndcg_at_5"], rec["category"]
                ))

        return EvalMetricResult(
            run_id=run_id,
            run_name=f"{run_name} ({mode.upper()})",
            total_queries=total_queries,
            mrr=avg_mrr,
            precision_at_3=avg_p3,
            precision_at_5=avg_p5,
            recall_at_5=avg_r5,
            ndcg_at_5=avg_ndcg5,
            faithfulness_score=avg_faithfulness,
            avg_latency_ms=avg_latency,
            details=detailed_records
        )

    def get_eval_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM eval_runs ORDER BY created_at DESC LIMIT ?;", (limit,))
        runs = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return runs

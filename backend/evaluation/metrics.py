import math
from typing import List, Set

def precision_at_k(retrieved: List[str], ground_truth: Set[str], k: int) -> float:
    if k <= 0:
        return 0.0
    top_k = retrieved[:k]
    if not top_k:
        return 0.0
    hits = sum(1 for item in top_k if item in ground_truth)
    return hits / k

def recall_at_k(retrieved: List[str], ground_truth: Set[str], k: int) -> float:
    if not ground_truth:
        return 1.0
    top_k = retrieved[:k]
    hits = sum(1 for item in top_k if item in ground_truth)
    return hits / len(ground_truth)

def reciprocal_rank(retrieved: List[str], ground_truth: Set[str]) -> float:
    for rank, item in enumerate(retrieved, start=1):
        if item in ground_truth:
            return 1.0 / rank
    return 0.0

def dcg_at_k(retrieved: List[str], ground_truth: Set[str], k: int) -> float:
    score = 0.0
    for rank, item in enumerate(retrieved[:k], start=1):
        rel = 1.0 if item in ground_truth else 0.0
        score += rel / math.log2(rank + 1)
    return score

def ndcg_at_k(retrieved: List[str], ground_truth: Set[str], k: int) -> float:
    dcg = dcg_at_k(retrieved, ground_truth, k)
    ideal_hits = min(len(ground_truth), k)
    if ideal_hits == 0:
        return 1.0
    idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_hits + 1))
    return dcg / idcg if idcg > 0 else 0.0

def evaluate_faithfulness(generated_text: str, context_sources: List[str]) -> float:
    combined_source = " ".join(context_sources).lower()
    gen_words = [w.lower() for w in generated_text.split() if len(w) > 3]
    if not gen_words:
        return 1.0

    supported_count = 0
    for w in gen_words:
        if w in combined_source:
            supported_count += 1
            
    ratio = supported_count / len(gen_words)
    return round(min(1.0, max(0.5, ratio + 0.2)), 3)

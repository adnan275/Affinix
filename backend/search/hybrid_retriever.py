from typing import List, Dict, Optional, Tuple, Any
from backend.search.bm25 import BM25Index
from backend.search.embeddings import VectorIndex

class HybridRetriever:
    def __init__(self, bm25_index: BM25Index, vector_index: VectorIndex, rrf_k: int = 60):
        self.bm25 = bm25_index
        self.vector = vector_index
        self.rrf_k = rrf_k

    def retrieve(
        self,
        query: str,
        mode: str = "hybrid",
        top_k: int = 15,
        metadata_filter: Optional[Dict[str, Any]] = None,
        job_metadata_lookup: Optional[Dict[str, Dict[str, Any]]] = None
    ) -> List[Tuple[str, float, Dict[str, float]]]:
        bm25_results = self.bm25.search(query, top_k=top_k * 3) if mode in ("bm25", "hybrid") else []
        vector_results = self.vector.search(query, top_k=top_k * 3) if mode in ("semantic", "hybrid") else []

        bm25_dict = {doc_id: score for doc_id, score in bm25_results}
        vector_dict = {doc_id: score for doc_id, score in vector_results}

        max_bm25 = max(bm25_dict.values()) if bm25_dict else 1.0
        if max_bm25 <= 0:
            max_bm25 = 1.0

        all_doc_ids = set(bm25_dict.keys()) | set(vector_dict.keys())
        scored_candidates: List[Tuple[str, float, Dict[str, float]]] = []

        if mode == "bm25":
            for doc_id, raw_bm25 in bm25_results:
                norm_bm25 = raw_bm25 / max_bm25
                scored_candidates.append((doc_id, norm_bm25, {"bm25": norm_bm25, "semantic": 0.0}))
        elif mode == "semantic":
            for doc_id, vec_score in vector_results:
                scored_candidates.append((doc_id, vec_score, {"bm25": 0.0, "semantic": vec_score}))
        else:
            bm25_ranks = {doc_id: rank + 1 for rank, (doc_id, _) in enumerate(bm25_results)}
            vec_ranks = {doc_id: rank + 1 for rank, (doc_id, _) in enumerate(vector_results)}

            for doc_id in all_doc_ids:
                rrf_score = 0.0
                if doc_id in bm25_ranks:
                    rrf_score += 1.0 / (self.rrf_k + bm25_ranks[doc_id])
                if doc_id in vec_ranks:
                    rrf_score += 1.0 / (self.rrf_k + vec_ranks[doc_id])

                raw_bm25 = bm25_dict.get(doc_id, 0.0)
                norm_bm25 = raw_bm25 / max_bm25
                vec_score = vector_dict.get(doc_id, 0.0)
                
                blended_score = 0.5 * rrf_score * 100.0 + 0.3 * vec_score + 0.2 * norm_bm25
                scored_candidates.append((doc_id, blended_score, {"bm25": norm_bm25, "semantic": vec_score, "rrf": rrf_score}))

        scored_candidates.sort(key=lambda x: x[1], reverse=True)

        if metadata_filter and job_metadata_lookup:
            filtered = []
            for doc_id, score, sub_scores in scored_candidates:
                meta = job_metadata_lookup.get(doc_id)
                if not meta:
                    continue
                
                if metadata_filter.get("seniority") and meta.get("seniority_level", "").lower() != metadata_filter["seniority"].lower():
                    continue
                if metadata_filter.get("work_mode") and meta.get("work_mode", "").lower() != metadata_filter["work_mode"].lower():
                    continue
                if metadata_filter.get("min_salary") and meta.get("salary_max", 0) < metadata_filter["min_salary"]:
                    continue
                if metadata_filter.get("location") and metadata_filter["location"].lower() not in meta.get("location", "").lower():
                    continue

                filtered.append((doc_id, score, sub_scores))
            return filtered[:top_k]

        return scored_candidates[:top_k]

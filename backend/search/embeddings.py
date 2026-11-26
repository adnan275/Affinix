import math
import re
from typing import List, Dict, Tuple
import numpy as np

class DenseVectorEncoder:
    def __init__(self, dim: int = 128):
        self.dim = dim

    def _hash_token(self, token: str) -> int:
        h = 2166136261
        for char in token:
            h = (h ^ ord(char)) * 16777619 & 0xFFFFFFFF
        return h % self.dim

    def encode(self, text: str) -> np.ndarray:
        text = text.lower()
        tokens = re.findall(r"\b[a-z0-9+#.-]+\b", text)
        vec = np.zeros(self.dim, dtype=np.float32)
        if not tokens:
            return vec

        for idx, token in enumerate(tokens):
            dim_idx = self._hash_token(token)
            weight = 1.0 + 0.5 * math.log(1.0 + len(token))
            vec[dim_idx] += weight
            
            if idx < len(tokens) - 1:
                bigram = f"{token}_{tokens[idx+1]}"
                bi_idx = self._hash_token(bigram)
                vec[bi_idx] += weight * 1.5

        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec

class VectorIndex:
    def __init__(self, encoder: DenseVectorEncoder = None):
        self.encoder = encoder or DenseVectorEncoder()
        self.vectors: Dict[str, np.ndarray] = {}

    def index_document(self, doc_id: str, text: str):
        vec = self.encoder.encode(text)
        self.vectors[doc_id] = vec

    def remove_document(self, doc_id: str):
        self.vectors.pop(doc_id, None)

    def search(self, query: str, top_k: int = 10) -> List[Tuple[str, float]]:
        if not self.vectors:
            return []
        q_vec = self.encoder.encode(query)
        q_norm = np.linalg.norm(q_vec)
        if q_norm == 0:
            return []

        results = []
        for doc_id, doc_vec in self.vectors.items():
            sim = float(np.dot(q_vec, doc_vec))
            sim = max(0.0, min(1.0, (sim + 1.0) / 2.0))
            results.append((doc_id, sim))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

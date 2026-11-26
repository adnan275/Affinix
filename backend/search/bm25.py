import math
import re
from typing import List, Dict, Tuple, Set

STOPWORDS: Set[str] = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are",
    "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but",
    "by", "could", "did", "do", "does", "doing", "down", "during", "each", "few", "for", "from",
    "further", "had", "has", "have", "having", "he", "her", "here", "hers", "herself", "him",
    "himself", "his", "how", "i", "if", "in", "into", "is", "it", "its", "itself", "me", "more",
    "most", "my", "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other",
    "ought", "our", "ours", "ourselves", "out", "over", "own", "same", "she", "should", "so",
    "some", "such", "than", "that", "the", "their", "theirs", "them", "themselves", "then",
    "there", "these", "they", "this", "those", "through", "to", "too", "under", "until", "up",
    "very", "was", "we", "were", "what", "when", "where", "which", "while", "who", "whom",
    "why", "with", "would", "you", "your", "yours", "yourself", "yourselves"
}

def tokenize(text: str) -> List[str]:
    text = text.lower()
    tokens = re.findall(r"\b[a-z0-9+#.-]+\b", text)
    cleaned = []
    for t in tokens:
        t = t.strip(".-")
        if t and t not in STOPWORDS and len(t) > 1:
            cleaned.append(t)
    return cleaned

class BM25Index:
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus_size: int = 0
        self.avg_doc_len: float = 0.0
        self.doc_lengths: Dict[str, int] = {}
        self.inverted_index: Dict[str, Dict[str, int]] = {}
        self.doc_tokens: Dict[str, List[str]] = {}

    def index_document(self, doc_id: str, text: str):
        if doc_id in self.doc_lengths:
            self.remove_document(doc_id)
            
        tokens = tokenize(text)
        doc_len = len(tokens)
        self.doc_tokens[doc_id] = tokens
        self.doc_lengths[doc_id] = doc_len
        self.corpus_size += 1
        
        freq_map: Dict[str, int] = {}
        for token in tokens:
            freq_map[token] = freq_map.get(token, 0) + 1
            
        for token, count in freq_map.items():
            if token not in self.inverted_index:
                self.inverted_index[token] = {}
            self.inverted_index[token][doc_id] = count
            
        total_len = sum(self.doc_lengths.values())
        self.avg_doc_len = total_len / self.corpus_size if self.corpus_size > 0 else 0.0

    def remove_document(self, doc_id: str):
        if doc_id not in self.doc_lengths:
            return
        tokens = self.doc_tokens.pop(doc_id, [])
        self.doc_lengths.pop(doc_id, None)
        self.corpus_size -= 1
        
        for token in set(tokens):
            if token in self.inverted_index and doc_id in self.inverted_index[token]:
                del self.inverted_index[token][doc_id]
                if not self.inverted_index[token]:
                    del self.inverted_index[token]
                    
        total_len = sum(self.doc_lengths.values())
        self.avg_doc_len = total_len / self.corpus_size if self.corpus_size > 0 else 0.0

    def calculate_idf(self, term: str) -> float:
        n_q = len(self.inverted_index.get(term, {}))
        if n_q == 0:
            return 0.0
        return math.log(1.0 + (self.corpus_size - n_q + 0.5) / (n_q + 0.5))

    def search(self, query: str, top_k: int = 10) -> List[Tuple[str, float]]:
        query_tokens = tokenize(query)
        if not query_tokens or self.corpus_size == 0:
            return []

        scores: Dict[str, float] = {}
        for term in query_tokens:
            if term not in self.inverted_index:
                continue
            idf = self.calculate_idf(term)
            postings = self.inverted_index[term]
            
            for doc_id, tf in postings.items():
                doc_len = self.doc_lengths.get(doc_id, 1)
                denominator = tf + self.k1 * (1.0 - self.b + self.b * (doc_len / (self.avg_doc_len or 1.0)))
                term_score = idf * (tf * (self.k1 + 1.0)) / (denominator if denominator > 0 else 1.0)
                scores[doc_id] = scores.get(doc_id, 0.0) + term_score

        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
        return ranked[:top_k]

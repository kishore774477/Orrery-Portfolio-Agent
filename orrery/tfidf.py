"""A hand-rolled TF-IDF retrieval index -- no vector database, no
embedding model, consistent with every other "from scratch" algorithm
in this series (Mentora's BKT, Vayal's Penman-Monteith, Udhavi's CRDT):
term frequency times inverse document frequency, cosine similarity
between the query vector and each chunk vector. It is not as good as a
real embedding-based retriever at matching paraphrases with no shared
vocabulary, and that honest limitation is exactly why the optional
Qwen call exists for synthesizing an answer, not for retrieval itself.
"""
import math
import re
from collections import Counter

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being", "and", "or", "of", "to", "in",
    "on", "for", "with", "this", "that", "it", "its", "as", "by", "at", "from", "which", "what", "how",
    "does", "do", "did", "has", "have", "had", "not", "no", "but", "if", "than", "so", "can", "could",
}


def tokenize(text: str) -> list:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 1]


class TFIDFIndex:
    def __init__(self, chunks: list):
        self.chunks = chunks
        self._term_counts = [Counter(tokenize(c["text"])) for c in chunks]
        self._idf = self._compute_idf()
        self._chunk_vectors = [self._vectorize(tc) for tc in self._term_counts]
        self._chunk_norms = [self._norm(v) for v in self._chunk_vectors]

    def _compute_idf(self) -> dict:
        n_docs = len(self._term_counts)
        df = Counter()
        for tc in self._term_counts:
            for term in tc:
                df[term] += 1
        return {term: math.log((n_docs + 1) / (count + 1)) + 1 for term, count in df.items()}

    def _vectorize(self, term_counts: Counter) -> dict:
        return {term: count * self._idf.get(term, 0.0) for term, count in term_counts.items()}

    @staticmethod
    def _norm(vector: dict) -> float:
        return math.sqrt(sum(v * v for v in vector.values())) or 1.0

    def _query_vector(self, query: str) -> dict:
        term_counts = Counter(tokenize(query))
        return {term: count * self._idf.get(term, 0.0) for term, count in term_counts.items()}

    def search(self, query: str, k: int = 5) -> list:
        if not self.chunks:
            return []
        q_vec = self._query_vector(query)
        q_norm = self._norm(q_vec)
        scores = []
        for i, c_vec in enumerate(self._chunk_vectors):
            dot = sum(weight * c_vec.get(term, 0.0) for term, weight in q_vec.items())
            denom = q_norm * self._chunk_norms[i]
            score = dot / denom if denom else 0.0
            scores.append((score, i))
        scores.sort(key=lambda pair: pair[0], reverse=True)
        return [{"score": round(score, 4), "chunk": self.chunks[i]} for score, i in scores[:k] if score > 0]

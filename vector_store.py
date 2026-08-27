"""
Stage 2: Lightweight In-Memory & Persisted Vector Store for NWIS
Embeds structured drilling events (description, symptom, action_taken, formation)
and performs top-K cosine similarity retrieval with metadata traceability.
"""
import math
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import sqlite3


@dataclass
class SearchResult:
    event_id: int
    well_id: str
    event_type: str
    depth_m: Optional[float]
    formation: Optional[str]
    description: str
    symptom: Optional[str]
    action_taken: Optional[str]
    source_doc: str
    source_page: Optional[int]
    source_snippet: Optional[str]
    similarity_score: float
    combined_text: str


class VectorStore:
    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
        self.vocabulary: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}
        self.doc_vectors: List[Dict[int, float]] = []

    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into lowercase alphanumeric tokens."""
        if not text:
            return []
        text = text.lower()
        # Preserve specific drilling numbers/terms like 12-1/4, 3180m, kg-07
        tokens = re.findall(r'\b[a-z0-9_\-\./]+\b', text)
        return [t for t in tokens if len(t) > 1]

    def _compute_tf(self, tokens: List[str]) -> Dict[str, float]:
        tf = {}
        for token in tokens:
            tf[token] = tf.get(token, 0) + 1
        total = len(tokens) if tokens else 1
        return {t: count / total for t, count in tf.items()}

    def build_index(self, records: List[Dict[str, Any]]) -> int:
        """Builds TF-IDF vector index over document records."""
        self.documents = records
        self.vocabulary = {}
        self.idf = {}
        self.doc_vectors = []

        if not records:
            return 0

        # Build vocabulary & document frequencies
        doc_tokens_list = []
        doc_freq = {}
        n_docs = len(records)

        for record in records:
            # Combine all semantic fields for comprehensive retrieval
            combined = (
                f"{record.get('well_id', '')} {record.get('event_type', '')} "
                f"{record.get('formation', '')} {record.get('depth_m', '')}m "
                f"{record.get('description', '')} {record.get('symptom', '') or ''} "
                f"{record.get('action_taken', '') or ''} {record.get('source_snippet', '') or ''}"
            )
            record['_combined_text'] = combined
            tokens = self._tokenize(combined)
            doc_tokens_list.append(tokens)

            unique_tokens = set(tokens)
            for t in unique_tokens:
                doc_freq[t] = doc_freq.get(t, 0) + 1

        # Build vocabulary dictionary
        for idx, token in enumerate(doc_freq.keys()):
            self.vocabulary[token] = idx
            # Standard smoothed IDF
            self.idf[token] = math.log((1 + n_docs) / (1 + doc_freq[token])) + 1.0

        # Compute document TF-IDF normalized vectors
        for tokens in doc_tokens_list:
            tf = self._compute_tf(tokens)
            vec = {}
            vec_length_sq = 0.0
            for token, tf_val in tf.items():
                if token in self.vocabulary:
                    t_idx = self.vocabulary[token]
                    tfidf = tf_val * self.idf[token]
                    vec[t_idx] = tfidf
                    vec_length_sq += tfidf * tfidf

            # Normalize vector to unit length
            norm = math.sqrt(vec_length_sq) if vec_length_sq > 0 else 1.0
            normalized_vec = {idx: val / norm for idx, val in vec.items()}
            self.doc_vectors.append(normalized_vec)

        return len(self.documents)

    def load_from_db(self, db_path: str = "nwis.db") -> int:
        """Loads all drilling events directly from SQLite database and indexes them."""
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.*, w.operator, w.field_name, w.latitude, w.longitude
            FROM events e
            LEFT JOIN wells w ON e.well_id = w.well_id
        """)
        rows = cursor.fetchall()
        records = [dict(r) for r in rows]
        conn.close()

        return self.build_index(records)

    def search(self, query: str, top_k: int = 3) -> List[SearchResult]:
        """Searches vector index using cosine similarity and returns top-K results."""
        if not self.documents or not query:
            return []

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        query_tf = self._compute_tf(query_tokens)
        query_vec = {}
        query_len_sq = 0.0

        for token, tf_val in query_tf.items():
            if token in self.vocabulary:
                t_idx = self.vocabulary[token]
                tfidf = tf_val * self.idf[token]
                query_vec[t_idx] = tfidf
                query_len_sq += tfidf * tfidf

        query_norm = math.sqrt(query_len_sq) if query_len_sq > 0 else 1.0
        query_vec = {idx: val / query_norm for idx, val in query_vec.items()}

        scores = []
        for doc_idx, doc_vec in enumerate(self.doc_vectors):
            dot_product = 0.0
            for t_idx, q_val in query_vec.items():
                if t_idx in doc_vec:
                    dot_product += q_val * doc_vec[t_idx]

            # Boost exact keyword matches for depths and well names
            doc = self.documents[doc_idx]
            combined_lower = doc['_combined_text'].lower()
            for qt in query_tokens:
                if qt in combined_lower and len(qt) > 3:
                    dot_product += 0.05

            score = min(1.0, dot_product)
            scores.append((score, doc_idx))

        scores.sort(key=lambda x: x[0], reverse=True)

        results = []
        for score, doc_idx in scores[:top_k]:
            if score <= 0.001 and len(results) >= 1:
                break
            doc = self.documents[doc_idx]
            results.append(SearchResult(
                event_id=doc.get('event_id', 0),
                well_id=doc.get('well_id', 'UNKNOWN'),
                event_type=doc.get('event_type', 'other'),
                depth_m=doc.get('depth_m'),
                formation=doc.get('formation'),
                description=doc.get('description', ''),
                symptom=doc.get('symptom'),
                action_taken=doc.get('action_taken'),
                source_doc=doc.get('source_doc', ''),
                source_page=doc.get('source_page'),
                source_snippet=doc.get('source_snippet'),
                similarity_score=round(score, 3),
                combined_text=doc.get('_combined_text', '')
            ))

        return results

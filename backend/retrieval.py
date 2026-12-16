"""Hybrid retrieval Nalar Warga: embedding semantik + BM25 + Reciprocal Rank Fusion.

Tidak ada fallback ke pencocokan kata: bila model embedding atau vektor tidak
tersedia, ``ready`` bernilai False dan backend melaporkan ``retrieval="unavailable"``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

MODEL_NAME = "intfloat/multilingual-e5-small"
STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "untuk", "dengan", "adalah", "itu", "ini",
    "apa", "bagaimana", "mengapa", "dalam", "pada", "sebagai", "atau", "juga",
    "akan", "tidak", "bisa", "saya", "kita", "para", "oleh", "agar", "karena",
    "the", "and", "of", "to", "a", "an", "is", "are",
}
TOKEN_RE = re.compile(r"[a-z0-9]+")
RRF_K = 60
CANDIDATES = 50


class RetrievalUnavailable(RuntimeError):
    """Model embedding / indeks tidak siap dipakai."""


def tokenize(text: str) -> list[str]:
    return [token for token in TOKEN_RE.findall((text or "").lower())
            if len(token) > 2 and token not in STOPWORDS]


def _normalize_rows(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return (matrix / norms).astype(np.float32)


class HybridRetriever:
    def __init__(self, kb_path: Path, embeddings_path: Path,
                 model_name: str = MODEL_NAME, device=None, embed_fn=None):
        self.kb_path = Path(kb_path)
        self.embeddings_path = Path(embeddings_path)
        self.model_name = model_name
        self.device = device
        self.ready = False
        self.chunks: list[dict] = []
        self.embeddings = np.zeros((0, 384), dtype=np.float32)
        self.bm25 = None
        self._embed_fn = embed_fn
        self._model = None
        self.error = ""
        try:
            self._load()
            self.ready = True
        except Exception as exc:  # simpan alasan untuk /health, jangan crash backend
            self.error = f"{type(exc).__name__}: {exc}"
            self.ready = False

    def _load(self):
        if not self.kb_path.exists():
            raise RetrievalUnavailable(f"KB tidak ditemukan: {self.kb_path}")
        if not self.embeddings_path.exists():
            raise RetrievalUnavailable(f"Embedding tidak ditemukan: {self.embeddings_path}")
        rows = []
        with self.kb_path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rows.append(json.loads(line))
        if not rows:
            raise RetrievalUnavailable("KB kosong")
        matrix = np.load(self.embeddings_path)
        if matrix.ndim != 2 or matrix.shape[0] != len(rows):
            raise RetrievalUnavailable(
                f"Shape embedding {matrix.shape} tidak cocok dengan {len(rows)} chunk")
        self.chunks = rows
        self.embeddings = _normalize_rows(np.asarray(matrix, dtype=np.float32))
        if self._embed_fn is None:
            from sentence_transformers import SentenceTransformer

            try:
                self._model = SentenceTransformer(self.model_name, device=self.device)
            except Exception as exc:
                raise RetrievalUnavailable(f"Model embedding gagal dimuat: {exc}") from exc
        try:
            from rank_bm25 import BM25Okapi
        except Exception as exc:
            raise RetrievalUnavailable(f"rank_bm25 tidak tersedia: {exc}") from exc
        corpus = [tokenize(row.get("text", "")) for row in rows]
        self.bm25 = BM25Okapi(corpus)

    def embed_query(self, query: str) -> np.ndarray:
        if self._embed_fn is not None:
            vector = np.asarray(self._embed_fn(["query: " + query])[0], dtype=np.float32)
        else:
            vector = np.asarray(self._model.encode(
                ["query: " + query], normalize_embeddings=True,
                convert_to_numpy=True)[0], dtype=np.float32)
        norm = float(np.linalg.norm(vector))
        return vector / norm if norm else vector

    def search(self, query: str, k: int = 4, min_semantic: float = 0.62) -> list[dict]:
        if not self.ready or not (query or "").strip():
            return []
        query_vector = self.embed_query(query)
        semantic_scores = self.embeddings @ query_vector
        top_semantic = np.argsort(-semantic_scores)[:CANDIDATES]
        semantic_rank = {int(idx): rank + 1 for rank, idx in enumerate(top_semantic)}

        bm25_scores = self.bm25.get_scores(tokenize(query))
        top_bm25 = np.argsort(-bm25_scores)[:CANDIDATES]
        bm25_rank = {int(idx): rank + 1 for rank, idx in enumerate(top_bm25)}

        candidates = set(semantic_rank) | set(bm25_rank)
        hits = []
        for idx in candidates:
            sem = float(semantic_scores[idx])
            b_rank = bm25_rank.get(idx, 999)
            if sem < min_semantic and b_rank > 10:
                continue
            score = 0.0
            if idx in semantic_rank:
                score += 1.0 / (RRF_K + semantic_rank[idx])
            if idx in bm25_rank:
                score += 1.0 / (RRF_K + b_rank)
            row = self.chunks[idx]
            hits.append({
                "chunk_id": row.get("chunk_id"),
                "text": row.get("text", ""),
                "source_title": row.get("source_title", ""),
                "source_url": row.get("source_url", ""),
                "source_file": row.get("source_file", ""),
                "page_start": row.get("page_start"),
                "page_end": row.get("page_end"),
                "access_date": row.get("access_date", ""),
                "module_id": row.get("module_id"),
                "semantic_score": round(sem, 4),
                "bm25_rank": b_rank if b_rank != 999 else None,
                "rrf_score": round(score, 6),
            })
        hits.sort(key=lambda hit: hit["rrf_score"], reverse=True)
        return hits[:k]

"""Test hybrid retrieval: RRF, filter semantik, dan status tidak tersedia."""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.retrieval import HybridRetriever

CHUNKS = [
    {"chunk_id": "c0", "text": "informasi publik ppid permohonan salinan dokumen pemerintah",
     "source_title": "UU 14/2008", "source_url": "https://peraturan.bpk.go.id/",
     "source_file": "data/interim/ocr/uu14.txt", "page_start": 1, "page_end": 1,
     "access_date": "2026-12-11", "module_id": 4},
    {"chunk_id": "c1", "text": "pemilu kampanye partai politik pemilih pemungutan suara",
     "source_title": "UU 7/2017", "source_url": "https://peraturan.bpk.go.id/",
     "source_file": "data/interim/ocr/uu7.txt", "page_start": 2, "page_end": 2,
     "access_date": "2026-12-11", "module_id": 3},
    {"chunk_id": "c2", "text": "transparansi anggaran akuntabilitas laporan keuangan",
     "source_title": "PP 61/2010", "source_url": "https://peraturan.bpk.go.id/",
     "source_file": "data/interim/ocr/pp61.txt", "page_start": 3, "page_end": 3,
     "access_date": "2026-12-11", "module_id": 4},
]


def make_retriever(tmp_path, query_vector=(1.0, 0.0, 0.0)):
    kb = tmp_path / "kb.jsonl"
    kb.write_text("\n".join(json.dumps(c) for c in CHUNKS) + "\n", encoding="utf-8")
    vectors = np.zeros((3, 384), dtype=np.float32)
    vectors[0, 0] = 1.0
    vectors[1, 1] = 1.0
    vectors[2, 0] = 0.9
    vectors[2, 1] = 0.1
    np.save(tmp_path / "emb.npy", vectors)

    def embed_fn(texts):
        vector = np.zeros(384, dtype=np.float32)
        vector[: len(query_vector)] = query_vector
        return np.asarray([vector], dtype=np.float32)

    return HybridRetriever(kb, tmp_path / "emb.npy", embed_fn=embed_fn)


def test_retrieval_rrf(tmp_path):
    retriever = make_retriever(tmp_path)
    assert retriever.ready
    hits = retriever.search("ppid permohonan salinan informasi", k=3)
    assert hits
    assert hits[0]["chunk_id"] == "c0"
    assert hits[0]["semantic_score"] > 0.9
    assert hits[0]["bm25_rank"] == 1
    assert hits[0]["rrf_score"] == round(2 / 61, 6)
    assert set(hits[0]) >= {
        "chunk_id", "text", "source_title", "source_url", "source_file", "page_start",
        "page_end", "access_date", "module_id", "semantic_score", "bm25_rank", "rrf_score"}


def test_bm25_only_hit_kept_when_rank_high(tmp_path):
    retriever = make_retriever(tmp_path)
    hits = retriever.search("kampanye pemilu", k=3)
    ids = [hit["chunk_id"] for hit in hits]
    assert "c1" in ids
    c1 = next(hit for hit in hits if hit["chunk_id"] == "c1")
    assert c1["semantic_score"] < 0.62
    assert c1["bm25_rank"] == 1


def test_unavailable_without_embeddings(tmp_path):
    kb = tmp_path / "kb.jsonl"
    kb.write_text(json.dumps(CHUNKS[0]) + "\n", encoding="utf-8")
    retriever = HybridRetriever(kb, tmp_path / "missing.npy", embed_fn=lambda texts: None)
    assert retriever.ready is False
    assert retriever.search("informasi publik") == []

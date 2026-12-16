"""Bangun knowledge base v2.1: chunk per halaman, modul, dedup, embeddings.

Output:
- ``data/kb/kb_all.jsonl`` + ``data/kb/embeddings_all.npy``
- ``data/kb/manifest.json``
- ``--eval-only``: ``kb_eval.jsonl`` + ``embeddings_eval.npy`` tanpa chunk test.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from pipeline import sources
from pipeline.audit_ocr import load_overrides
from pipeline.ocr_clean import (
    normalize_text,
    page_quality,
    repeated_header_lines,
    split_pages,
)

BASE_DIR = Path(__file__).resolve().parent.parent
KB_DIR = BASE_DIR / "data" / "kb"
KB_PATH = KB_DIR / "kb_all.jsonl"
EMB_PATH = KB_DIR / "embeddings_all.npy"
KB_EVAL_PATH = KB_DIR / "kb_eval.jsonl"
EMB_EVAL_PATH = KB_DIR / "embeddings_eval.npy"
MANIFEST_PATH = KB_DIR / "manifest.json"
MODEL_NAME = "intfloat/multilingual-e5-small"

SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9“\"(])")
BOILERPLATE = ("DAFTAR ISI", "KATA PENGANTAR", "HAK CIPTA", "ISBN", "SALINAN", "WWW.")
TARGET_MIN, TARGET_MAX, HARD_MAX = 700, 1000, 1200


def _now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _symbol_ratio(text: str) -> float:
    chars = [c for c in text if not c.isspace()]
    if not chars:
        return 1.0
    bad = sum(1 for c in chars if not c.isalnum() and c not in ".,;:!?()[]{}\"'“”‘’—–-/%&+=<>*#@_|")
    return bad / len(chars)


def split_sentences(text: str) -> list[str]:
    parts = SENTENCE_SPLIT.split(text or "")
    out = []
    for part in parts:
        sentence = re.sub(r"\s+", " ", part).strip()
        if len(sentence) < 60 or len(sentence) > 600:
            continue
        upper = sentence.upper()
        if any(mark in upper for mark in BOILERPLATE):
            continue
        if _symbol_ratio(sentence) > 0.25:
            continue
        out.append(sentence)
    return out


def is_skippable_page(text: str) -> bool:
    """Cover, daftar isi, dan daftar pustaka tidak dijadikan chunk."""
    stripped = (text or "").strip()
    if len(stripped) < 200:
        return True
    upper = stripped.upper()
    dot_leaders = upper.count("....") + upper.count("…")
    if "DAFTAR ISI" in upper and dot_leaders >= 5:
        return True
    if "DAFTAR PUSTAKA" in upper and len(stripped) < 4000:
        return True
    if dot_leaders >= 12:
        return True
    return False


def merge_sentences(sentences: list[str]) -> list[str]:
    """Gabungkan kalimat menjadi chunk 700-1.000 karakter, overlap 1 kalimat."""
    chunks: list[str] = []
    current: list[str] = []
    for sentence in sentences:
        candidate = " ".join(current + [sentence])
        if current and len(candidate) > TARGET_MAX:
            chunks.append(" ".join(current))
            overlap = [current[-1]] if len(current[-1]) + len(sentence) + 1 <= HARD_MAX else []
            current = overlap + [sentence]
        else:
            current.append(sentence)
        if len(" ".join(current)) > HARD_MAX:
            chunks.append(" ".join(current))
            current = []
    if current:
        tail = " ".join(current)
        if chunks and len(tail) < TARGET_MIN and len(chunks[-1]) + len(tail) + 1 <= HARD_MAX:
            chunks[-1] = chunks[-1] + " " + tail
        else:
            chunks.append(tail)
    return [c.strip() for c in chunks if len(c.strip()) >= 60]


def _keyword_counts(text: str) -> dict[int, int]:
    lowered = text.lower()
    return {module: sum(lowered.count(word) for word in words)
            for module, words in sources.MODULE_KEYWORDS.items()}


def assign_module(base_module: int, text: str, multi_module: bool) -> int:
    if not multi_module:
        return base_module
    counts = _keyword_counts(text)
    best_module = max(counts, key=counts.get)
    if best_module != base_module and counts[best_module] - counts.get(base_module, 0) >= 3:
        return best_module
    return base_module


def iter_source_pages(item, overrides):
    """Yield ``(page_no, cleaned_text, flagged, overridden)``."""
    path = sources.source_path(item)
    if not path.exists():
        return
    raw = path.read_text(encoding="utf-8", errors="replace")
    pages = split_pages(raw)
    repeated = repeated_header_lines(pages)
    for page_no, body in pages:
        override = overrides.get((item["doc_id"], page_no))
        cleaned = normalize_text(override if override is not None else body, repeated)
        quality = page_quality(cleaned)
        flagged = quality["flagged"] and override is None
        yield page_no, cleaned, flagged, override is not None


def collect_chunks():
    overrides = load_overrides()
    chunks = []
    stats = {"flagged_pages_skipped": 0, "overridden_pages": len(overrides),
             "pages_total": 0, "pages_used": 0, "skipped_front_matter": 0}
    for item in sources.all_sources():
        for page_no, text, flagged, overridden in iter_source_pages(item, overrides):
            stats["pages_total"] += 1
            if flagged:
                stats["flagged_pages_skipped"] += 1
                continue
            if is_skippable_page(text):
                stats["skipped_front_matter"] += 1
                continue
            sentences = split_sentences(text)
            page_chunks = merge_sentences(sentences)
            if not page_chunks:
                continue
            stats["pages_used"] += 1
            for index, chunk in enumerate(page_chunks, 1):
                module_id = assign_module(item["module_id"], chunk, item.get("multi_module", False))
                chunks.append({
                    "chunk_id": f"{item['doc_id']}-p{page_no:04d}-c{index:02d}",
                    "doc_id": item["doc_id"],
                    "module_id": module_id,
                    "source_title": item["source_title"],
                    "source_url": item["source_url"],
                    "source_file": item["source_file"],
                    "page_start": page_no,
                    "page_end": page_no,
                    "access_date": item["access_date"],
                    "text": chunk,
                    "chars": len(chunk),
                })
    return chunks, stats


def embed_texts(texts, model_name=MODEL_NAME, prefix="passage: ", batch_size=32):
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name)
    vectors = model.encode([prefix + t for t in texts], batch_size=batch_size,
                           normalize_embeddings=True, show_progress_bar=False,
                           convert_to_numpy=True)
    return np.asarray(vectors, dtype=np.float32)


def dedupe(chunks, vectorize=None):
    """Dedup exact (hash) lalu near-duplicate cosine >= 0.95, simpan yang pertama."""
    exact_seen = set()
    unique = []
    for chunk in chunks:
        key = hashlib.sha1(re.sub(r"\s+", " ", chunk["text"].lower()).strip()
                           .encode("utf-8")).hexdigest()
        if key in exact_seen:
            continue
        exact_seen.add(key)
        chunk["_hash"] = key
        unique.append(chunk)

    vectorize = vectorize or embed_texts
    vectors = vectorize([c["text"] for c in unique]) if unique else np.zeros((0, 384), np.float32)
    kept, dropped = [], 0
    kept_matrix = np.zeros_like(vectors)
    kept_count = 0
    for chunk, vector in zip(unique, vectors):
        if kept_count:
            sims = kept_matrix[:kept_count] @ vector
            if float(sims.max()) >= 0.95:
                dropped += 1
                continue
        kept.append(chunk)
        kept_matrix[kept_count] = vector
        kept_count += 1
    for chunk in kept:
        chunk.pop("_hash", None)
    return kept, dropped, kept_matrix[:kept_count].copy()


def write_jsonl(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def build(min_chunks=0):
    raw_chunks, stats = collect_chunks()
    chunks, near_dup, vectors = dedupe(raw_chunks)
    KB_DIR.mkdir(parents=True, exist_ok=True)
    write_jsonl(KB_PATH, chunks)
    np.save(EMB_PATH, vectors)
    by_module = dict(sorted(Counter(c["module_id"] for c in chunks).items()))
    by_source = dict(Counter(c["source_title"] for c in chunks).most_common())
    manifest = {
        "version": "2.1",
        "built_at": _now(),
        "embedding_model": MODEL_NAME,
        "chunking": {"target_min": TARGET_MIN, "target_max": TARGET_MAX, "max": HARD_MAX,
                     "overlap_sentences": 1},
        "total_chunks": len(chunks),
        "chunks_by_module": by_module,
        "chunks_by_source": by_source,
        "raw_chunks": len(raw_chunks),
        "exact_duplicates_removed": len(raw_chunks) - len(chunks) - near_dup,
        "near_duplicates_removed": near_dup,
        "flagged_pages_skipped": stats["flagged_pages_skipped"],
        "overridden_pages": stats["overridden_pages"],
        "pages_total": stats["pages_total"],
        "pages_used": stats["pages_used"],
        "skipped_front_matter_pages": stats["skipped_front_matter"],
        "embeddings_shape": list(vectors.shape),
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    return manifest


def build_eval_subset():
    """Salin KB tanpa chunk yang muncul di test split; embeddings tetap sejajar."""
    if not KB_PATH.exists() or not EMB_PATH.exists():
        raise FileNotFoundError("kb_all/embeddings_all belum ada; jalankan build_kb dulu")
    test_path = BASE_DIR / "data" / "sft_v21" / "test.jsonl"
    test_chunks = set()
    if test_path.exists():
        with test_path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    test_chunks.add(json.loads(line).get("chunk_id"))
    rows = [json.loads(line) for line in KB_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()]
    vectors = np.load(EMB_PATH)
    if len(rows) != len(vectors):
        raise RuntimeError(f"kb_all ({len(rows)}) dan embeddings ({len(vectors)}) tidak sejajar")
    keep = [i for i, row in enumerate(rows) if row["chunk_id"] not in test_chunks]
    eval_rows = [rows[i] for i in keep]
    eval_vectors = vectors[keep] if keep else np.zeros((0, vectors.shape[1]), np.float32)
    write_jsonl(KB_EVAL_PATH, eval_rows)
    np.save(EMB_EVAL_PATH, eval_vectors)
    return {"kb_all": len(rows), "kb_eval": len(eval_rows),
            "removed_test_chunks": len(rows) - len(eval_rows),
            "embedding_shape": list(eval_vectors.shape)}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Bangun knowledge base v2.1.")
    parser.add_argument("--min-chunks", type=int, default=0,
                        help="Exit 1 bila jumlah chunk di bawah nilai ini.")
    parser.add_argument("--eval-only", action="store_true",
                        help="Bangun kb_eval tanpa chunk test dari kb_all yang ada.")
    parser.add_argument("--no-embed", action="store_true",
                        help="Lewati near-duplicate embedding (hanya exact dedup).")
    args = parser.parse_args(argv)

    if args.eval_only:
        info = build_eval_subset()
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0

    if args.no_embed:
        globals()["embed_texts"] = lambda texts, **_: np.ones((len(texts), 384), np.float32)
    manifest = build(min_chunks=args.min_chunks)
    print(json.dumps({k: manifest[k] for k in
                      ("total_chunks", "chunks_by_module", "flagged_pages_skipped",
                       "near_duplicates_removed", "embeddings_shape")},
                     ensure_ascii=False, indent=2))
    if args.min_chunks and manifest["total_chunks"] < args.min_chunks:
        print(f"GAGAL: chunk {manifest['total_chunks']} < minimum {args.min_chunks}",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

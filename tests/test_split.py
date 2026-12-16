"""Test split dataset v2.1: satu QA per chunk, tanpa kebocoran, stratifikasi jenis."""

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline.split_dataset import SPLITS, one_per_chunk, split
from pipeline.validate_sft import QUESTION_TYPES


def make_row(module_id, chunk_id, qtype, confidence="high", **overrides):
    row = {
        "id": "",
        "module_id": module_id,
        "chunk_id": chunk_id,
        "question_type": qtype,
        "confidence": confidence,
        "topic": f"topik-{qtype.replace('_', '-')}",
        "question": f"Pertanyaan contoh untuk {qtype}?",
        "answer": "Jawaban contoh yang cukup panjang untuk kolom CSV.",
        "source_title": "UU 14/2008",
        "source_url": "https://peraturan.bpk.go.id/",
        "source_file": "data/interim/ocr/uu14.txt",
        "page_start": 1,
        "page_end": 1,
        "access_date": "2026-12-11",
        "evidence": ["Kutipan contoh yang panjangnya memadai untuk evidence."],
        "review_status": "auto_validated",
        "human_reviewed": False,
    }
    row.update(overrides)
    return row


def test_split_no_leakage(tmp_path):
    rows = []
    for module_id in (1, 3, 4):
        for index in range(80):
            qtype = sorted(QUESTION_TYPES)[index % len(QUESTION_TYPES)]
            rows.append(make_row(module_id, f"m{module_id}-chunk{index:03d}", qtype))
    rows_path = tmp_path / "rows_raw.jsonl"
    rows_path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    manifest = split(rows_path, tmp_path)
    assert manifest["total"] == 240
    assert manifest["splits"] == {"train": 192, "validation": 24, "test": 24}
    assert manifest["splits_by_module"]["test"] == {"1": 8, "3": 8, "4": 8}

    ids_by_split = {}
    for name in SPLITS:
        loaded = [json.loads(line) for line in
                  (tmp_path / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()]
        ids_by_split[name] = {row["chunk_id"] for row in loaded}
        assert all(row["id"].startswith("nw-v21-") for row in loaded)
    assert not (ids_by_split["train"] & ids_by_split["validation"])
    assert not (ids_by_split["train"] & ids_by_split["test"])
    assert not (ids_by_split["validation"] & ids_by_split["test"])

    all_ids = [row["id"] for name in SPLITS for row in
               (json.loads(line) for line in
                (tmp_path / f"{name}.jsonl").read_text(encoding="utf-8").splitlines())]
    assert len(all_ids) == len(set(all_ids))

    train_rows = [json.loads(line) for line in
                  (tmp_path / "train.jsonl").read_text(encoding="utf-8").splitlines()]
    train_types = Counter(row["question_type"] for row in train_rows)
    assert set(train_types) == set(QUESTION_TYPES)
    assert (tmp_path / "manifest.json").exists()


def test_one_per_chunk_prefers_high_confidence(tmp_path):
    rows = [
        make_row(1, "chunk-a", "definition", confidence="low"),
        make_row(1, "chunk-a", "definition", confidence="high"),
        make_row(1, "chunk-b", "procedure", confidence="medium"),
    ]
    selected, duplicates = one_per_chunk(rows)
    assert duplicates == 1
    assert len(selected) == 2
    kept = next(row for row in selected if row["chunk_id"] == "chunk-a")
    assert kept["confidence"] == "high"

"""Split dataset v2.1: satu QA per chunk, kuota per modul, stratifikasi jenis."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "sft_v21"
ROWS_PATH = DATA_DIR / "rows_raw.jsonl"
MANIFEST_PATH = DATA_DIR / "manifest.json"
SPLITS = ("train", "validation", "test")
TARGETS = {1: 1750, 3: 1750, 4: 1500}
CONFIDENCE_ORDER = {"high": 0, "medium": 1, "low": 2}
CSV_COLUMNS = [
    "id", "module_id", "question_type", "topic", "question", "answer",
    "source_title", "source_url", "source_file", "page_start", "page_end",
    "access_date", "chunk_id", "evidence", "confidence", "review_status",
    "human_reviewed",
]


def load_rows(path: Path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()
            if line.strip()]


def one_per_chunk(rows):
    best = {}
    duplicates = 0
    for row in rows:
        chunk_id = row.get("chunk_id")
        if chunk_id is None:
            continue
        current = best.get(chunk_id)
        if current is None:
            best[chunk_id] = row
            continue
        duplicates += 1
        if CONFIDENCE_ORDER.get(row.get("confidence"), 9) < CONFIDENCE_ORDER.get(
                current.get("confidence"), 9):
            best[chunk_id] = row
    return list(best.values()), duplicates


def split_counts(n):
    validation = round(n * 0.1)
    test = round(n * 0.1)
    train = n - validation - test
    return train, validation, test


def stratify_round_robin(rows, seed):
    by_type = defaultdict(list)
    for row in rows:
        by_type[row.get("question_type")].append(row)
    for qtype in by_type:
        random.Random(seed).shuffle(by_type[qtype])
    ordered = []
    types = sorted(by_type)
    index = 0
    while True:
        added = False
        for qtype in types:
            if index < len(by_type[qtype]):
                ordered.append(by_type[qtype][index])
                added = True
        if not added:
            break
        index += 1
    return ordered


def assign_module(module_id, module_rows):
    n = len(module_rows)
    train_n, val_n, test_n = split_counts(n)
    ordered = stratify_round_robin(module_rows, seed=42 + module_id)
    splits = {split: [] for split in SPLITS}
    for row in ordered:
        if len(splits["validation"]) < val_n:
            splits["validation"].append(row)
        elif len(splits["test"]) < test_n:
            splits["test"].append(row)
        elif len(splits["train"]) < train_n:
            splits["train"].append(row)
    return splits


def write_csv(path: Path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "id": row["id"],
                "module_id": row["module_id"],
                "question_type": row["question_type"],
                "topic": row["topic"],
                "question": row["question"],
                "answer": row["answer"],
                "source_title": row["source_title"],
                "source_url": row["source_url"],
                "source_file": row["source_file"],
                "page_start": row["page_start"],
                "page_end": row["page_end"],
                "access_date": row["access_date"],
                "chunk_id": row["chunk_id"],
                "evidence": " || ".join(row.get("evidence") or []),
                "confidence": row.get("confidence", ""),
                "review_status": row.get("review_status", ""),
                "human_reviewed": row.get("human_reviewed", False),
            })


def sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def split(rows_path=ROWS_PATH, data_dir=DATA_DIR):
    rows_path = Path(rows_path)
    data_dir = Path(data_dir)
    rows = load_rows(rows_path)
    selected, duplicates = one_per_chunk(rows)
    if not selected:
        raise SystemExit(f"Tidak ada baris valid di {rows_path}")

    ordered = sorted(selected, key=lambda r: (r["module_id"], r["chunk_id"]))
    for index, row in enumerate(ordered, 1):
        row["id"] = f"nw-v21-{index:05d}"

    per_module = {module: [r for r in ordered if r["module_id"] == module] for module in TARGETS}
    splits = {name: [] for name in SPLITS}
    for module_id, module_rows in per_module.items():
        if not module_rows:
            continue
        for name, chunk in assign_module(module_id, module_rows).items():
            splits[name].extend(chunk)

    for name in SPLITS:
        splits[name].sort(key=lambda r: (r["module_id"], r["chunk_id"]))

    data_dir.mkdir(parents=True, exist_ok=True)
    for name in SPLITS:
        path = data_dir / f"{name}.jsonl"
        with path.open("w", encoding="utf-8") as f:
            for row in splits[name]:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        write_csv(data_dir / f"{name}.csv", splits[name])

    all_rows = [row for name in SPLITS for row in splits[name]]
    audit_path = BASE_DIR / "outputs" / "reports" / "ocr_audit.json"
    flagged_pages = 0
    if audit_path.exists():
        flagged_pages = json.loads(audit_path.read_text(encoding="utf-8"))["totals"]["flagged_pages"]
    gen_path = BASE_DIR / "outputs" / "reports" / "sft_generation.json"
    teacher = ""
    if gen_path.exists():
        teacher = json.loads(gen_path.read_text(encoding="utf-8")).get("teacher", "")

    question_types_by_module = {}
    for module_id in TARGETS:
        subset = [row for row in all_rows if row["module_id"] == module_id]
        question_types_by_module[str(module_id)] = dict(
            Counter(row["question_type"] for row in subset))

    # Plafon = jumlah chunk tersedia per modul setelah dibatasi kuota, bukan angka desain.
    kb_manifest_path = BASE_DIR / "data" / "kb" / "manifest.json"
    kb_chunks = {}
    if kb_manifest_path.exists():
        kb_chunks = json.loads(kb_manifest_path.read_text(encoding="utf-8")).get(
            "chunks_by_module", {})
    target_ceiling = (sum(min(TARGETS[m], int(kb_chunks.get(str(m), 0) or 0))
                          for m in TARGETS) if kb_chunks else sum(TARGETS))

    manifest = {
        "version": "2.1",
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "target_ceiling": target_ceiling,
        "target_effective": len(all_rows),
        "total": len(all_rows),
        "splits": {name: len(splits[name]) for name in SPLITS},
        "modules": {str(k): v for k, v in Counter(row["module_id"] for row in all_rows).items()},
        "splits_by_module": {
            name: {str(k): v for k, v in
                   Counter(row["module_id"] for row in splits[name]).items()}
            for name in SPLITS
        },
        "question_types": dict(Counter(row["question_type"] for row in all_rows)),
        "question_types_by_module": question_types_by_module,
        "sources": dict(Counter(row["source_title"] for row in all_rows).most_common()),
        "human_reviewed": sum(1 for row in all_rows if row.get("human_reviewed")),
        "review_status": dict(Counter(row.get("review_status") for row in all_rows)),
        "teacher": teacher,
        "validation": "pending",
        "ocr_flagged_pages": flagged_pages,
        "deduplicated_same_chunk": duplicates,
        "files": {name: sha256(data_dir / f"{name}.jsonl") for name in SPLITS},
    }
    manifest_path = data_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description="Split dataset v2.1.")
    parser.add_argument("--input", default=str(ROWS_PATH))
    parser.add_argument("--dir", default=str(DATA_DIR))
    args = parser.parse_args(argv)
    manifest = split(Path(args.input), Path(args.dir))
    print(json.dumps({k: manifest[k] for k in
                      ("total", "splits", "modules", "question_types", "review_status",
                       "validation")}, ensure_ascii=False, indent=2))
    if manifest["total"] < 3000:
        print(f"PERINGATAN: total {manifest['total']} < 3000; dataset belum memenuhi target.",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

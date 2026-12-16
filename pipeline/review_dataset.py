"""Jalur review manusia dataset v2.1 (queue -> decisions.csv -> apply).

Review dilakukan SEBELUM split agar keputusan tidak merusak kuota test 500.
``accept``/``edit`` mengisi jejak audit; ``reject`` menghapus baris dari rows_raw
dan split harus dijalankan ulang.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = BASE_DIR / "data" / "sft_v21" / "rows_raw.jsonl"
COLUMNS = ["id", "module", "type", "question", "answer", "source", "page", "evidence",
           "decision", "note"]


def load_rows(path: Path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()
            if line.strip()]


def write_rows(path: Path, rows):
    with Path(path).open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def queue(path=DEFAULT_INPUT, split="none", n=100, out=None, seed=42):
    rows = load_rows(path)
    if split != "none":
        rows = [row for row in rows if row.get("split") == split]
    if not rows:
        raise SystemExit(f"Tidak ada baris untuk di-queue dari {path}")
    # Sampel merata per modul agar review tidak didominasi satu modul.
    by_module = {}
    for row in rows:
        by_module.setdefault(row.get("module_id"), []).append(row)
    for module_rows in by_module.values():
        random.Random(seed).shuffle(module_rows)
    ordered, index = [], 0
    while len(ordered) < len(rows):
        for module_id in sorted(by_module):
            if index < len(by_module[module_id]):
                ordered.append(by_module[module_id][index])
        index += 1
    sample = ordered[:n]
    out = Path(out) if out else BASE_DIR / "outputs" / "review" / "queue.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        for row in sample:
            writer.writerow([
                row.get("id") or row.get("chunk_id"),
                row.get("module_id"),
                row.get("question_type"),
                row.get("question", ""),
                row.get("answer", ""),
                row.get("source_title", ""),
                f"{row.get('page_start')}-{row.get('page_end')}",
                " || ".join(row.get("evidence") or []),
                "",
                "",
            ])
    return {"queued": len(sample), "out": str(out), "input": str(path)}


def apply(decisions_path, input_path=DEFAULT_INPUT, reviewer="manual-review",
          dry_run=False):
    input_path = Path(input_path)
    rows = load_rows(input_path)
    lookup = {(row.get("id") or row.get("chunk_id")): row for row in rows}
    decisions = {}
    with Path(decisions_path).open(encoding="utf-8", newline="") as f:
        for record in csv.DictReader(f):
            key = (record.get("id") or "").strip()
            decision = (record.get("decision") or "").strip().lower()
            if not key or decision not in ("accept", "edit", "reject"):
                continue
            decisions[key] = record

    accepted = edited = rejected = unknown = 0
    timestamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    rejected_keys = set()
    for key, record in decisions.items():
        row = lookup.get(key)
        if row is None:
            unknown += 1
            continue
        decision = record["decision"].strip().lower()
        note = (record.get("note") or "").strip()
        if decision == "reject":
            rejected_keys.add(key)
            rejected += 1
            continue
        if decision == "edit":
            question = (record.get("question") or "").strip()
            answer = (record.get("answer") or "").strip()
            if question:
                row["question"] = question
                row["messages"][1]["content"] = question
            if answer:
                row["answer"] = answer
                row["messages"][2]["content"] = answer
            edited += 1
        else:
            accepted += 1
        row["human_reviewed"] = True
        row["review_status"] = "human_reviewed"
        row["reviewed_by"] = reviewer
        row["reviewed_at"] = timestamp
        row["review_note"] = note or "Direview manusia melalui decisions.csv."

    remaining = [row for row in rows
                 if (row.get("id") or row.get("chunk_id")) not in rejected_keys]
    if not dry_run:
        write_rows(input_path, remaining)
    return {
        "input": str(input_path),
        "decisions": len(decisions),
        "accepted": accepted,
        "edited": edited,
        "rejected": rejected,
        "unknown_id": unknown,
        "remaining": len(remaining),
        "dry_run": dry_run,
        "next": "Jalankan python -m pipeline.split_dataset lalu validasi ulang.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Review dataset v2.1.")
    sub = parser.add_subparsers(dest="command", required=True)
    q = sub.add_parser("queue")
    q.add_argument("--input", default=str(DEFAULT_INPUT))
    q.add_argument("--split", default="none")
    q.add_argument("--n", type=int, default=100)
    q.add_argument("--out", default=str(BASE_DIR / "outputs" / "review" / "queue.csv"))
    q.add_argument("--seed", type=int, default=42)

    a = sub.add_parser("apply")
    a.add_argument("--decisions", required=True)
    a.add_argument("--input", default=str(DEFAULT_INPUT))
    a.add_argument("--reviewer", default="manual-review")
    a.add_argument("--dry-run", action="store_true")

    args = parser.parse_args(argv)
    if args.command == "queue":
        info = queue(args.input, args.split, args.n, args.out, args.seed)
    else:
        info = apply(args.decisions, args.input, args.reviewer, args.dry_run)
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Validasi final dataset v2.1 pada satu direktori split."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from pipeline.validate_sft import (
    BASE_DIR,
    REPORT_PATH,
    EmbeddingChecker,
    load_jsonl,
    validate_rows,
)

SPLITS = ("train", "validation", "test")


def validate_dir(data_dir: Path, strict=False, use_embeddings=True):
    data_dir = Path(data_dir)
    manifest_path = data_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    split_rows = {}
    for split in SPLITS:
        path = data_dir / f"{split}.jsonl"
        split_rows[split] = load_jsonl(path) if path.exists() else []
    rows = [row for split in SPLITS for row in split_rows[split]]
    embedder = EmbeddingChecker() if use_embeddings else None
    report = validate_rows(rows, embedder, strict_embeddings=strict)
    failures = list(report["failures"])

    locations = defaultdict(set)
    for split in SPLITS:
        for row in split_rows[split]:
            locations[row.get("chunk_id")].add(split)
    leaking = {chunk: sorted(s) for chunk, s in locations.items() if len(s) > 1}
    if leaking:
        failures.append({"index": None, "id": None,
                         "errors": [f"chunk_lintas_split:{len(leaking)}"]})

    ids = [row.get("id") for row in rows]
    if len(ids) != len(set(ids)):
        failures.append({"index": None, "id": None, "errors": ["id_duplikat"]})

    manifest_splits = manifest.get("splits") or {}
    for split in SPLITS:
        expected = manifest_splits.get(split)
        if expected is not None and expected != len(split_rows[split]):
            failures.append({"index": None, "id": None,
                             "errors": [f"jumlah_{split}:{len(split_rows[split])}!={expected}"]})

    eval_chunks = set()
    kb_eval = BASE_DIR / "data" / "kb" / "kb_eval.jsonl"
    if kb_eval.exists():
        eval_chunks = {row["chunk_id"] for row in load_jsonl(kb_eval)}
    leaked_test = sorted({row["chunk_id"] for row in split_rows["test"]} & eval_chunks)
    if leaked_test:
        failures.append({"index": None, "id": None,
                         "errors": [f"test_di_kb_eval:{len(leaked_test)}"]})

    report.update({
        "splits": {split: len(split_rows[split]) for split in SPLITS},
        "splits_by_module": {
            split: dict(Counter(row.get("module_id") for row in split_rows[split]))
            for split in SPLITS
        },
        "chunk_leakage": len(leaking),
        "ids_unique": len(ids) == len(set(ids)),
        "test_chunks_in_kb_eval": len(leaked_test),
        "manifest_validation": manifest.get("validation"),
        "checked_dir": str(data_dir),
    })
    report["failure_count"] = len(failures)
    report["failures"] = failures[:200]
    report["passed"] = len(rows) - len({f["index"] for f in failures if f["index"] is not None})
    report["checked_at"] = datetime.now(timezone.utc).astimezone().isoformat(
        timespec="seconds")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    if manifest_path.exists():
        manifest["validation"] = "fail" if failures else "pass"
        manifest["validated_at"] = report["checked_at"]
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate dataset v2.1 per direktori.")
    parser.add_argument("--dir", default=str(BASE_DIR / "data" / "sft_v21"))
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--no-embeddings", action="store_true")
    args = parser.parse_args(argv)
    report = validate_dir(Path(args.dir), strict=args.strict,
                          use_embeddings=not args.no_embeddings)
    print(json.dumps({k: report[k] for k in
                      ("total", "passed", "failure_count", "splits", "splits_by_module",
                       "chunk_leakage", "test_chunks_in_kb_eval", "embedding_checks")},
                     ensure_ascii=False, indent=2))
    if report["failure_count"]:
        print(f"VALIDASI GAGAL: {report['failure_count']} masalah "
              f"(detail: {REPORT_PATH.relative_to(BASE_DIR)})", file=sys.stderr)
        return 1
    print("VALIDASI LULUS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

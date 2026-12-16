"""Audit kualitas OCR dataset v2.1 -> outputs/reports/ocr_audit.json + CSV."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from pipeline import sources
from pipeline.ocr_clean import (
    clean_text,
    normalize_text,
    page_quality,
    repeated_header_lines,
    split_pages,
    suspicious_lines,
)

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "outputs" / "reports"
OVERRIDES_PATH = BASE_DIR / "data" / "sft_v21" / "ocr_overrides.json"


def load_overrides(path=OVERRIDES_PATH):
    if not Path(path).exists():
        return {}
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return {}
    rows = {}
    for item in data if isinstance(data, list) else []:
        try:
            rows[(item["doc_id"], int(item["page"]))] = item["text"]
        except Exception:
            continue
    return rows


def load_pages(item):
    path = sources.source_path(item)
    if not path.exists():
        return []
    raw = path.read_text(encoding="utf-8", errors="replace")
    return split_pages(raw)


def audit_document(item, overrides):
    pages = load_pages(item)
    repeated = repeated_header_lines(pages)
    rows = []
    flagged = []
    text_all = []
    for page_no, body in pages:
        override = overrides.get((item["doc_id"], page_no))
        cleaned = normalize_text(override if override is not None else body, repeated)
        quality = page_quality(cleaned)
        text_all.append(cleaned)
        if quality["flagged"] and override is None:
            flagged.append({"page": page_no, **quality})
        if quality["flagged"]:
            rows.extend(suspicious_lines(cleaned, limit=3))
    merged = "\n".join(text_all)
    return {
        "doc_id": item["doc_id"],
        "source_title": item["source_title"],
        "module_id": item["module_id"],
        "source_file": item["source_file"],
        "page_count": len(pages),
        "chars": len(merged),
        "flagged_pages": flagged,
        "flagged_count": len(flagged),
        "overridden_pages": sum(1 for (doc, _) in overrides if doc == item["doc_id"]),
        "suspicious_lines": rows[:20],
        "text": merged,
    }


def run(write_csv=True):
    overrides = load_overrides()
    docs = []
    for item in sources.all_sources():
        docs.append(audit_document(item, overrides))

    iti_before = 0
    iti_after = 0
    sistem_count = 0
    for item in sources.all_sources():
        path = sources.source_path(item)
        if path.exists():
            raw = path.read_text(encoding="utf-8", errors="replace")
            iti_before += raw.count("ITI IK") + raw.count("ITI\nIK")
            fixed = clean_text(raw)
            iti_after += fixed.count("ITI IK") + fixed.count("ITI\nIK")
            sistem_count += fixed.count("SISTEM POLITIK INDONESIA")

    report = {
        "version": "2.1",
        "documents": [{k: v for k, v in doc.items() if k != "text"} for doc in docs],
        "totals": {
            "documents": len(docs),
            "pages": sum(doc["page_count"] for doc in docs),
            "chars": sum(doc["chars"] for doc in docs),
            "flagged_pages": sum(doc["flagged_count"] for doc in docs),
            "overridden_pages": len(overrides),
        },
        "ocr_fixes": {
            "iti_ik_before": iti_before,
            "iti_ik_after_fix": iti_after,
            "sistem_politik_indonesia": sistem_count,
        },
        "overrides_file": str(OVERRIDES_PATH.relative_to(BASE_DIR)),
    }
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORT_DIR / "ocr_audit.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if write_csv:
        csv_path = REPORT_DIR / "ocr_flagged_pages.csv"
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["doc_id", "page", "length", "alpha_ratio", "bad_token_ratio",
                             "symbol_ratio", "score", "reasons"])
            for doc in docs:
                for page in doc["flagged_pages"]:
                    writer.writerow([doc["doc_id"], page["page"], page["length"],
                                     page["alpha_ratio"], page["bad_token_ratio"],
                                     page["symbol_ratio"], page["score"],
                                     "|".join(page["reasons"])])
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit OCR dataset v2.1.")
    parser.add_argument("--check", action="store_true",
                        help="Exit 1 bila penanda kualitas gagal (ITI IK, halaman kosong).")
    args = parser.parse_args(argv)
    report = run()
    totals = report["totals"]
    fixes = report["ocr_fixes"]
    print(json.dumps({"totals": totals, "ocr_fixes": fixes}, ensure_ascii=False, indent=2))
    if args.check:
        problems = []
        if fixes["iti_ik_after_fix"] != 0:
            problems.append(f"ITI IK tersisa: {fixes['iti_ik_after_fix']}")
        if fixes["sistem_politik_indonesia"] < 1:
            problems.append("SISTEM POLITIK INDONESIA tidak ditemukan setelah koreksi")
        empty = [doc["doc_id"] for doc in report["documents"] if doc["page_count"] == 0]
        if empty:
            problems.append(f"dokumen tanpa halaman: {', '.join(empty)}")
        if problems:
            print("CHECK GAGAL: " + "; ".join(problems), file=sys.stderr)
            return 1
        print("CHECK OK: koreksi judul diterapkan; semua dokumen punya halaman; "
              f"{totals['flagged_pages']} halaman flagged tercatat.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

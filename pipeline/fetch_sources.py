"""Unduh + ekstrak 5 sumber baru ke data/interim/ocr_v21 dan tulis manifest.

Aturan: satu URL gagal tidak menggagalkan build; kegagalan dicatat di manifest.
Halaman dengan teks <200 karakter dicoba di-OCR (Tesseract ``ind``); bila Tesseract
tidak tersedia, halaman dibiarkan pendek dan akan ditandai ``flagged`` oleh audit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from pipeline import sources
from pipeline.ocr_clean import normalize_text, page_quality, split_pages

BASE_DIR = Path(__file__).resolve().parent.parent
MANIFEST_PATH = BASE_DIR / "data" / "sft_v21" / "source_manifest.json"
RAW_DIR = sources.RAW_V21_DIR
OCR_DIR = sources.NEW_OCR_DIR
UA = {"User-Agent": "Mozilla/5.0 (Nalar Warga dataset pipeline)"}


def _now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _tesseract_ready() -> bool:
    if shutil.which("tesseract") is None:
        return False
    try:
        import pytesseract

        langs = pytesseract.get_languages(config="")
        return "ind" in langs
    except Exception:
        return False


def download(url: str, dest: Path, timeout=180) -> dict:
    """Unduh PDF; return status dict. Tidak melempar exception ke pemanggil."""
    import requests

    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with requests.get(url, headers=UA, timeout=timeout, stream=True) as r:
            if r.status_code != 200:
                return {"ok": False, "reason": f"HTTP {r.status_code}"}
            chunks = []
            total = 0
            for chunk in r.iter_content(1 << 20):
                if chunk:
                    chunks.append(chunk)
                    total += len(chunk)
                    if total > 80 * 1024 * 1024:
                        return {"ok": False, "reason": "file > 80 MB"}
            blob = b"".join(chunks)
    except Exception as exc:
        return {"ok": False, "reason": f"{type(exc).__name__}: {exc}"[:200]}
    if not blob.startswith(b"%PDF"):
        return {"ok": False, "reason": "bukan PDF (magic bytes)"}
    dest.write_bytes(blob)
    return {"ok": True, "bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()[:16]}


def extract_pdf(path: Path, doc_id: str, ocr_ready: bool) -> dict:
    """Ekstrak per halaman -> teks berpenanda. Return teks + statistik."""
    import fitz  # PyMuPDF

    pages_out = []
    ocr_pages = 0
    short_pages = 0
    failed_pages = 0
    with fitz.open(path) as doc:
        for index, page in enumerate(doc, 1):
            text = normalize_text(page.get_text("text") or "")
            if len(text) < 200 and ocr_ready:
                try:
                    import io

                    import pytesseract
                    from PIL import Image

                    pix = page.get_pixmap(dpi=200)
                    image = Image.open(io.BytesIO(pix.tobytes("png")))
                    ocr_text = normalize_text(pytesseract.image_to_string(image, lang="ind"))
                    if len(ocr_text) > len(text):
                        text = ocr_text
                        ocr_pages += 1
                except Exception:
                    failed_pages += 1
            if len(text) < 200:
                short_pages += 1
            pages_out.append((index, text))
    merged = "\n".join(f"<<<PAGE {n}>>>\n{body}" for n, body in pages_out)
    extraction = "ocr" if ocr_pages and ocr_pages == len(pages_out) else (
        "mixed" if ocr_pages else "text")
    return {
        "text": merged,
        "pages": len(pages_out),
        "chars": len(merged),
        "ocr_pages": ocr_pages,
        "short_pages": short_pages,
        "ocr_failed_pages": failed_pages,
        "extraction": extraction,
    }


def fetch_new(only=None, force=False) -> list[dict]:
    ocr_ready = _tesseract_ready()
    if not ocr_ready:
        print("PERINGATAN: Tesseract/ind tidak tersedia; halaman pindai tetap tanpa OCR.")
    results = []
    for item in sources.NEW_SOURCES:
        if only and item["doc_id"] != only:
            continue
        doc_id = item["doc_id"]
        pdf_path = RAW_DIR / f"{doc_id}.pdf"
        txt_path = OCR_DIR / f"{doc_id}.txt"
        if txt_path.exists() and not force:
            results.append({"doc_id": doc_id, "skipped": "ocr sudah ada"})
            print(f"[skip] {doc_id}: {txt_path.name} sudah ada")
            continue
        if not pdf_path.exists() or force:
            print(f"[unduh] {doc_id} ...")
            status = download(item["download_url"], pdf_path)
            if not status["ok"]:
                results.append({"doc_id": doc_id, "status": "failed", "reason": status["reason"]})
                print(f"[gagal] {doc_id}: {status['reason']}")
                continue
        try:
            stats = extract_pdf(pdf_path, doc_id, ocr_ready)
        except Exception as exc:
            results.append({"doc_id": doc_id, "status": "failed",
                            "reason": f"ekstraksi: {type(exc).__name__}: {exc}"[:200]})
            print(f"[gagal] {doc_id}: ekstraksi {exc}")
            continue
        OCR_DIR.mkdir(parents=True, exist_ok=True)
        txt_path.write_text(stats.pop("text"), encoding="utf-8")
        ok = stats["pages"] >= 5
        results.append({"doc_id": doc_id, "status": "ok" if ok else "failed", **stats})
        print(f"[ok] {doc_id}: {stats['pages']} halaman, {stats['chars']} karakter, "
              f"{stats['ocr_pages']} OCR, {stats['short_pages']} pendek")
    return results


def _stats_from_text(path: Path):
    if not path.exists():
        return None
    raw = path.read_text(encoding="utf-8", errors="replace")
    pages = split_pages(raw)
    chars = sum(len(body) for _, body in pages)
    flagged = sum(1 for _, body in pages if page_quality(normalize_text(body))["flagged"])
    return {"pages": len(pages), "chars": chars, "flagged_pages": flagged}


def build_manifest(fetch_results=None) -> dict:
    """Manifest 20 sumber: metadata kanonis + statistik OCR aktual."""
    fetched = {row["doc_id"]: row for row in (fetch_results or [])}
    entries = []
    for item in sources.all_sources():
        path = sources.source_path(item)
        stats = _stats_from_text(path)
        entry = {
            "doc_id": item["doc_id"],
            "source_title": item["source_title"],
            "source_url": item["source_url"],
            "source_file": item["source_file"],
            "module_id": item["module_id"],
            "access_date": item["access_date"],
        }
        if item["origin"] == "new":
            entry["download_url"] = item["download_url"]
        if stats is None:
            entry.update({"pages": 0, "chars": 0, "extraction": "none",
                          "status": "failed", "reason": "teks OCR tidak ditemukan"})
        else:
            entry.update(stats)
            entry["status"] = "ok" if stats["pages"] >= 5 else "failed"
            entry["extraction"] = fetched.get(item["doc_id"], {}).get("extraction", "text")
            if item["origin"] == "new" and item["doc_id"] in fetched:
                for key in ("ocr_pages", "short_pages", "ocr_failed_pages"):
                    if key in fetched[item["doc_id"]]:
                        entry[key] = fetched[item["doc_id"]][key]
        entries.append(entry)

    manifest = {
        "version": "2.1",
        "generated_at": _now(),
        "documents": entries,
        "totals": {
            "documents": len(entries),
            "ok": sum(1 for e in entries if e["status"] == "ok"),
            "failed": sum(1 for e in entries if e["status"] == "failed"),
            "pages": sum(e["pages"] for e in entries),
            "chars": sum(e["chars"] for e in entries),
        },
    }
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description="Unduh + ekstrak 5 sumber baru v2.1.")
    parser.add_argument("--only", help="Hanya satu doc_id.")
    parser.add_argument("--force", action="store_true", help="Unduh/ekstrak ulang.")
    parser.add_argument("--manifest-only", action="store_true",
                        help="Hanya hitung ulang manifest dari OCR yang ada.")
    args = parser.parse_args(argv)
    results = [] if args.manifest_only else fetch_new(only=args.only, force=args.force)
    manifest = build_manifest(results)
    print(json.dumps(manifest["totals"], ensure_ascii=False, indent=2))
    failed = [e["doc_id"] for e in manifest["documents"] if e["status"] == "failed"]
    if failed:
        print("Sumber gagal (dicatat di manifest): " + ", ".join(failed), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

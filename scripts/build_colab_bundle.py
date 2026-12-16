"""Bangun `nalar-warga-colab-final.zip` dari root repo (satu sumber kebenaran).

Isi bundle: notebook Colab, README, backend/, pipeline/, data OCR + KB + dataset SFT,
docs sumber, dan requirements. `colab/` hanya menyimpan notebook + README; semua
kode dan data diambil dari root supaya tidak ada salinan yang menyimpang.
"""

from __future__ import annotations

import argparse
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUNDLE = ROOT / "notebooks"

FILES = {
    BUNDLE / "NALAR_WARGA_LOCAL_LLM.ipynb": "NALAR_WARGA_LOCAL_LLM.ipynb",
    BUNDLE / "nalar-warga-final.ipynb": "nalar-warga-final.ipynb",
    ROOT / "requirements.txt": "requirements.txt",
    ROOT / "requirements-rag.txt": "requirements-rag.txt",
    ROOT / "requirements-runtime.txt": "requirements-runtime.txt",
    ROOT / ".env.example": ".env.example",
    ROOT / "docs" / "SOURCES.json": "docs/SOURCES.json",
    ROOT / "docs" / "TELEGRAM_SETUP.md": "docs/TELEGRAM_SETUP.md",
}

TREES = ("backend", "pipeline", "data/interim", "data/kb", "data/sft_v21")


def _iter_tree(rel: str):
    base = ROOT / rel
    if not base.exists():
        return
    for path in sorted(base.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix in {".pyc", ".tmp"}:
            continue
        if path.name == "rows_raw.jsonl":  # checkpoint generation mentah, bukan deliverable
            continue
        yield path, f"{rel}/{path.relative_to(base).as_posix()}"


def build(out: Path) -> list[str]:
    notebook = (BUNDLE / "NALAR_WARGA_LOCAL_LLM.ipynb").read_text(encoding="utf-8")
    if "v3-final" not in notebook:
        raise SystemExit("Notebook bukan revisi v3-final; perbarui notebook dulu.")
    missing = [str(src) for src in FILES if not src.exists()]
    if missing:
        raise SystemExit("File wajib tidak ditemukan: " + ", ".join(missing))
    entries: list[tuple[Path, str]] = list(FILES.items())
    for tree in TREES:
        entries.extend(_iter_tree(tree))

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".zip.new")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for src, arc in entries:
            z.write(src, "nalar-warga-colab/" + arc)
        z.writestr("nalar-warga-colab/BUNDLE_VERSION.txt",
                   f"revisi: v3-final\nbuilt: {datetime.now():%Y-%m-%d %H:%M}\n")
    tmp.replace(out)
    return [arc for _, arc in entries]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(ROOT.parent / "nalar-warga-colab-final.zip"))
    parser.add_argument("--list", action="store_true", help="Cetak semua entri bundle.")
    args = parser.parse_args(argv)
    out = Path(args.out)
    arcs = build(out)
    with zipfile.ZipFile(out) as z:
        corrupt = z.testzip()
        count = sum(1 for name in z.namelist() if not name.endswith("/"))
    size = out.stat().st_size / 1024 ** 2
    print(f"{out} | {count} file | {size:.1f} MiB | corrupt={corrupt}")
    if args.list:
        for arc in arcs:
            print(" ", ascii(arc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

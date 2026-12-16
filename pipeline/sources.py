"""Sumber kanonis dataset Nalar Warga v2.1.

15 sumber lama sudah diekstrak ke ``data/interim/ocr``. Lima sumber baru diunduh
lewat ``pipeline.fetch_sources`` ke ``data/interim/ocr_v21``. File ini adalah satu
sumber kebenaran untuk judul, URL, modul utama, dan tanggal akses.
"""

from __future__ import annotations

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OLD_OCR_DIR = BASE_DIR / "data" / "interim" / "ocr"
NEW_OCR_DIR = BASE_DIR / "data" / "interim" / "ocr_v21"
RAW_V21_DIR = BASE_DIR / "data" / "raw_v21"

ACCESS_DATE_OLD = "2026-12-11"
ACCESS_DATE_NEW = "2026-12-12"


def _old(doc_id, title, url, file_name, module_id, multi_module=False):
    return {
        "doc_id": doc_id,
        "source_title": title,
        "source_url": url,
        "source_file": f"data/interim/ocr/{file_name}",
        "module_id": module_id,
        "multi_module": multi_module,
        "access_date": ACCESS_DATE_OLD,
        "origin": "old",
    }


def _new(doc_id, title, url, module_id, multi_module=True):
    return {
        "doc_id": doc_id,
        "source_title": title,
        "source_url": url,
        "source_file": f"data/interim/ocr_v21/{doc_id}.txt",
        "module_id": module_id,
        "multi_module": multi_module,
        "access_date": ACCESS_DATE_NEW,
        "origin": "new",
        "download_url": url,
    }


OLD_SOURCES = [
    _old(
        "bu_wangsih_full_isbn",
        "Pendidikan Politik dalam Dinamika Kehidupan Politik Masyarakat Indonesia",
        "data/raw/BU WANGSIH_FULL ISBN.pdf",
        "BU_WANGSIH_FULL_ISBN.txt",
        1,
    ),
    _old(
        "buku_pintar_pemilu_dan_demokrasi",
        "Buku Pintar Pemilu dan Demokrasi (KPU)",
        "https://jdih.kpu.go.id/data/data_artikel/Buku%20Pintar%20Pemilu%20dan%20Demokrasi.pdf",
        "Buku_Pintar_Pemilu_dan_Demokrasi.txt",
        3,
        multi_module=True,
    ),
    _old(
        "buku_sistem_politik_indonesia",
        "Buku Sistem Politik Indonesia",
        "data/raw/Buku Sistem Politik Indonesia.pdf",
        "Buku_Sistem_Politik_Indonesia.txt",
        1,
    ),
    _old(
        "dasar_dasar_ilmu_politik",
        "Dasar-Dasar Ilmu Politik",
        "data/raw/Dasar-Dasar Ilmu Politik.pdf",
        "Dasar_Dasar_Ilmu_Politik.txt",
        1,
    ),
    _old(
        "pendidikan_politik_proses_belajar",
        "Pendidikan Politik sebagai Proses Belajar",
        "data/raw/PENDIDIKAN+POLITIK+SEBAGAI+PROSES+BELAJAR+MEMBENTUK+KESADARAN+POLITIK+&++PERAN+KEWARGANEGARAAN.pdf",
        "PENDIDIKAN_POLITIK_SEBAGAI_PROSES_BELAJAR_MEMBENTUK_KESADARAN_POLITIK_PERAN_KEWARGANEGARAAN.txt",
        1,
    ),
    _old(
        "everyday_politics_everyday_consumption_and_social_change",
        "How Everyday Life Matters (terjemahan)",
        "data/raw/everyday politics, everyday consumption and social change.pdf",
        "everyday_politics_everyday_consumption_and_social_change.txt",
        1,
    ),
    _old(
        "politik_uang_di_indonesia",
        "Politik Uang di Indonesia",
        "data/raw/politik-uang-di-indonesia.pdf",
        "politik_uang_di_indonesia.txt",
        3,
        multi_module=True,
    ),
    _old(
        "pp61_2010_kip",
        "PP 61/2010",
        "https://peraturan.bpk.go.id/",
        "pp61_2010_kip.txt",
        4,
    ),
    _old(
        "uu14_2008_keterbukaan_informasi",
        "UU 14/2008",
        "https://peraturan.bpk.go.id/",
        "uu14_2008_keterbukaan_informasi.txt",
        4,
    ),
    _old(
        "uu15_2011_penyelenggara_pemilu",
        "UU 15/2011",
        "https://peraturan.bpk.go.id/",
        "uu15_2011_penyelenggara_pemilu.txt",
        3,
        multi_module=True,
    ),
    _old(
        "uu23_2014_pemerintahan_daerah",
        "UU 23/2014",
        "https://peraturan.bpk.go.id/",
        "uu23_2014_pemerintahan_daerah.txt",
        1,
        multi_module=True,
    ),
    _old(
        "uu2_2008_partai_politik",
        "UU 2/2008",
        "https://peraturan.bpk.go.id/",
        "uu2_2008_partai_politik.txt",
        3,
    ),
    _old(
        "uu2_2011_partai_politik",
        "UU 2/2011",
        "https://peraturan.bpk.go.id/",
        "uu2_2011_partai_politik.txt",
        3,
    ),
    _old(
        "uu7_2017_pemilu",
        "UU 7/2017",
        "https://peraturan.bpk.go.id/",
        "uu7_2017_pemilu.txt",
        3,
        multi_module=True,
    ),
    _old(
        "uud_1945",
        "UUD 1945",
        "https://peraturan.bpk.go.id/",
        "uud_1945.txt",
        1,
    ),
]

NEW_SOURCES = [
    _new(
        "bawaslu_parmas_2019",
        "Serial Evaluasi Penyelenggaraan Pemilu Serentak 2019: Perihal Partisipasi Masyarakat",
        "https://www.bawaslu.go.id/sites/default/files/publikasi/PARMAS%20EBOOK.pdf",
        4,
    ),
    _new(
        "bawaslu_pusat_pengawasan_2017",
        "Panduan Pusat Pengawasan Partisipatif",
        "https://www.bawaslu.go.id/sites/default/files/publikasi/panduan%20pengawasan_Rev_3%2Bbled%26cris.pdf",
        4,
    ),
    _new(
        "bawaslu_perbawaslu_2_2023",
        "Peraturan Bawaslu Nomor 2 Tahun 2023 tentang Pengawasan Partisipatif",
        "https://peraturan.bpk.go.id/Download/322122/Peraturan%20Bawaslu%20Nomor%202%20Tahun%202023.pdf",
        4,
    ),
    _new(
        "kpu_pedoman_pendidikan_pemilih",
        "Buku Pedoman Pendidikan Pemilih (KPU)",
        "https://www.kpu.go.id/koleksigambar/Buku_Pedoman_Pendidikan_Pemilih.pdf",
        3,
    ),
    _new(
        "kpu_indeks_partisipasi_2024",
        "Indeks Partisipasi Pemilu 2024 (KPU)",
        "https://siparmas.kpu.go.id/SiparmasFILE/DokumenModul/Dokumen-Modul-1107WIB171627.pdf",
        3,
    ),
]

SOURCES = OLD_SOURCES + NEW_SOURCES

MODULE_KEYWORDS = {
    4: [
        "informasi publik", "ppid", "keterbukaan informasi", "pengawasan", "partisipasi",
        "pengaduan", "musrenbang", "bawaslu", "transparansi", "akuntabilitas", "laporan",
        "komisi informasi", "pemantau",
    ],
    3: [
        "pemilu", "pemilih", "kampanye", "partai politik", "politik uang", "serangan fajar",
        "kpu", "dpt", "pencalonan", "pemungutan suara", "pelanggaran pemilu",
    ],
    1: [
        "demokrasi", "konstitusi", "lembaga negara", "kekuasaan", "pemerintahan", "dpr", "dpd",
        "dprd", "presiden", "sistem politik", "uud",
    ],
}


def all_sources():
    return list(SOURCES)


def get_source(doc_id):
    for item in SOURCES:
        if item["doc_id"] == doc_id:
            return item
    return None


def source_path(item):
    """Path absolut file OCR untuk satu sumber."""
    return BASE_DIR / item["source_file"]


def sources_json():
    """Baris yang dikomit ke docs/SOURCES.json (tanpa key internal)."""
    rows = []
    for item in SOURCES:
        rows.append({
            "doc_id": item["doc_id"],
            "source_title": item["source_title"],
            "source_url": item["source_url"],
            "source_file": item["source_file"],
            "module_id": item["module_id"],
            "access_date": item["access_date"],
        })
    return rows


def write_sources_json(path=None):
    path = Path(path) if path else BASE_DIR / "docs" / "SOURCES.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sources_json(), ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    return path


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Tulis docs/SOURCES.json dari daftar kanonis.")
    parser.add_argument("--write", nargs="?", const="", default=None,
                        help="Tulis file; beri path opsional.")
    args = parser.parse_args()
    if args.write is None:
        print(json.dumps(sources_json(), ensure_ascii=False, indent=2))
    else:
        print(write_sources_json(args.write or None))

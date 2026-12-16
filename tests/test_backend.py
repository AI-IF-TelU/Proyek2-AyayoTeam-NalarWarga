"""Test kontrak jawaban dan pembersihan reply backend."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.chat_api import GUARDED_SUFFIX, _clean_reply, _format_context, _source_labels
from backend.prompts import ANSWER_CONTRACT


def test_clean_reply_keeps_batas_and_strips_model_sumber():
    text = "Jawaban.\n\nBatas: berlaku sampai 2024."
    assert _clean_reply(text) == text
    assert _clean_reply("Jawaban.\n\nSumber: KPU.") == "Jawaban."


def test_clean_reply_strips_ansi_only():
    assert _clean_reply("\x1b[31mJawaban\x1b[0m") == "Jawaban"
    assert _clean_reply(None) == ""


def test_guarded_suffix_does_not_ask_for_label():
    assert "Akhiri dengan batas pengetahuan" not in GUARDED_SUFFIX
    assert "kalimat biasa" in GUARDED_SUFFIX


def test_source_labels_group_by_title_and_limit():
    hits = [
        {"source_title": "UU 14/2008", "source_url": "https://peraturan.bpk.go.id/",
         "page_start": 4, "page_end": 4, "source_file": "data/interim/ocr/uu14.txt"},
        {"source_title": "UU 14/2008", "source_url": "https://peraturan.bpk.go.id/",
         "page_start": 1, "page_end": 1, "source_file": "data/interim/ocr/uu14.txt"},
        {"source_title": "Buku Sistem Politik Indonesia", "source_url": "data/raw/buku.pdf",
         "page_start": 12, "page_end": 12,
         "source_file": "data/interim/ocr/Buku_Sistem_Politik_Indonesia.txt"},
        {"source_title": "UU 7/2017", "source_url": "https://peraturan.bpk.go.id/",
         "page_start": 3, "page_end": 4, "source_file": "data/interim/ocr/uu7.txt"},
        {"source_title": "UU 2/2008", "source_url": "https://peraturan.bpk.go.id/",
         "page_start": 5, "page_end": 5, "source_file": "data/interim/ocr/uu2.txt"},
    ]
    labels = _source_labels(hits)
    assert labels == [
        "UU 14/2008, hlm. 1, 4",
        "Buku Sistem Politik Indonesia, hlm. 12",
        "UU 7/2017, hlm. 3-4",
    ]


def test_format_context_includes_page_provenance():
    hits = [{"source_title": "UU 14/2008", "page_start": 2, "page_end": 3,
             "access_date": "2026-12-11", "text": "Isi pasal."}]
    context = _format_context(hits)
    assert context.startswith("[1] UU 14/2008 (halaman 2-3, diakses 2026-12-11)")
    assert "Isi pasal." in context


def test_answer_contract_is_shared_source():
    assert "Tidak ada format jawaban wajib" in ANSWER_CONTRACT
    assert "Sumber akan ditambahkan oleh sistem" in ANSWER_CONTRACT
    assert "Inti:" in ANSWER_CONTRACT  # larangan label, bukan perintah format

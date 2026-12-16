"""Test pipeline dataset v2.1: koreksi OCR, kualitas halaman, chunking, review."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline.ocr_clean import clean_text, normalize_text, page_quality, split_pages
from pipeline.build_kb import merge_sentences, is_skippable_page, assign_module
from pipeline.validate_sft import _validate_row, QUESTION_TYPES
from backend.prompts import ANSWER_CONTRACT

CHUNK_TEXT = (
    "Keterbukaan informasi publik memberi warga hak meminta salinan dokumen pemerintah. "
    "Permohonan diajukan kepada pejabat pengelola informasi dan dokumentasi di badan publik. "
    "Badan publik wajib menjawab permohonan dalam waktu yang ditentukan peraturan. "
    "Jika permohonan ditolak, pemohon dapat mengajukan keberatan kepada atasan pejabat tersebut. "
    "Setelah itu pemohon masih dapat meminta penyelesaian sengketa kepada komisi informasi. "
    "Pengawasan warga membantu memastikan layanan informasi berjalan terbuka dan akuntabel."
)
ANSWER = (
    "Warga dapat meminta salinan dokumen pemerintah melalui permohonan kepada pejabat pengelola "
    "informasi dan dokumentasi di badan publik. Badan publik wajib menjawab permohonan itu dalam "
    "waktu yang ditentukan peraturan. Kalau permohonan ditolak, pemohon dapat mengajukan keberatan "
    "kepada atasan pejabat tersebut. Setelah keberatan, pemohon masih dapat meminta penyelesaian "
    "sengketa kepada komisi informasi. Pengawasan warga membantu memastikan layanan informasi "
    "berjalan terbuka dan akuntabel. Cara ini membuat keputusan pemerintah lebih mudah diperiksa "
    "oleh masyarakat."
)
EVIDENCE = [
    "Keterbukaan informasi publik memberi warga hak meminta salinan dokumen pemerintah.",
    "Badan publik wajib menjawab permohonan dalam waktu yang ditentukan peraturan.",
]


def make_row(**overrides):
    row = {
        "id": "nw-v21-00001",
        "module_id": 4,
        "question_type": "procedure",
        "topic": "keterbukaan-informasi-publik",
        "source_title": "UU 14/2008",
        "source_url": "https://peraturan.bpk.go.id/",
        "source_file": "data/interim/ocr/uu14_2008_keterbukaan_informasi.txt",
        "page_start": 1,
        "page_end": 1,
        "access_date": "2026-12-11",
        "chunk_id": "uu14_2008_keterbukaan_informasi-p0001-c01",
        "chunk_text": CHUNK_TEXT,
        "question": "Bagaimana cara warga meminta salinan informasi pemerintah yang belum dibuka untuk umum?",
        "answer": ANSWER,
        "messages": [
            {"role": "system", "content": ANSWER_CONTRACT},
            {"role": "user", "content": "Bagaimana cara warga meminta salinan informasi pemerintah?"},
            {"role": "assistant", "content": ANSWER},
        ],
        "evidence": EVIDENCE,
        "confidence": "high",
        "answer_style": "prose",
        "generation_method": "sft-v2.1-teacher",
        "source_verified": True,
        "validation_status": "valid",
        "human_reviewed": False,
        "review_status": "auto_validated",
        "reviewed_by": "",
        "reviewed_at": None,
        "review_note": "Lolos validasi otomatis pipeline v2.1; menunggu review manusia.",
    }
    row.update(overrides)
    return row


def test_ocr_title_fix():
    fixed = clean_text("SISTEM\nITI\nIK\nINDONESIA")
    assert fixed == "SISTEM POLITIK INDONESIA"
    assert "ITI IK" not in fixed
    assert clean_text("Pengantan") == "Pengantar"
    assert clean_text("SISTEM ITI IK INDONESIA") == "SISTEM POLITIK INDONESIA"


def test_page_quality_flags_garbage():
    good = ("Pemilu adalah sarana kedaulatan rakyat untuk memilih wakil dan pemimpin negara. "
            "Setiap warga yang memenuhi syarat berhak menggunakan hak pilihnya dengan bebas. ") * 3
    assert not page_quality(good)["flagged"]
    flagged = page_quality("■ □ ▲ ▮ %%%§§§ ### @@@ ¶¶¶ ∞∞∞")
    assert flagged["flagged"]
    assert "short" in flagged["reasons"]


def test_split_pages_keeps_markers():
    pages = split_pages("<<<PAGE 1>>>\nalfa\n<<<PAGE 2>>>\nbeta")
    assert pages == [(1, "alfa"), (2, "beta")]


def test_merge_sentences_respects_bounds_and_overlap():
    sentences = [f"Kalimat nomor {i} menjelaskan proses pemilu secara sederhana dan rinci untuk warga."
                 for i in range(1, 30)]
    chunks = merge_sentences(sentences)
    assert chunks
    assert all(len(chunk) <= 1200 for chunk in chunks)
    assert len(chunks) > 1
    assert len(" ".join(chunks)) <= len(" ".join(sentences)) * 1.25


def test_skippable_front_matter():
    assert is_skippable_page("DAFTAR ISI\nBab 1 .... 1\nBab 2 .... 5\nBab 3 .... 9")
    assert not is_skippable_page("Pemilu dilaksanakan berdasarkan asas langsung, umum, bebas, rahasia. "
                                 * 5)


def test_assign_module_switches_multi_module_document():
    text = ("Pengawasan partisipatif bawaslu melibatkan pemantau dan pengaduan warga. "
            "Transparansi serta akuntabilitas laporan informasi publik dijaga. "
            "Partisipasi masyarakat dalam musrenbang dan ppid diakui.")
    assert assign_module(3, text, multi_module=True) == 4
    assert assign_module(3, text, multi_module=False) == 3


def test_human_review_requires_audit():
    context = {"phrase_counts": {}}
    clean_row = make_row()
    assert _validate_row(clean_row, None, context) == []

    unaudited = make_row(human_reviewed=True)
    errors = _validate_row(unaudited, None, context)
    assert "human_reviewed_tanpa_reviewed_by" in errors
    assert "human_reviewed_tanpa_timestamp" in errors

    audited = make_row(human_reviewed=True, review_status="human_reviewed",
                       reviewed_by="reviewer-a", reviewed_at="2026-12-13T09:00:00+07:00")
    assert _validate_row(audited, None, context) == []


def test_validator_rejects_label_and_bad_evidence():
    context = {"phrase_counts": {}}
    labelled = make_row(answer=ANSWER.replace("Warga dapat", "Inti: Warga dapat"))
    assert "label_terlarang" in _validate_row(labelled, None, context)

    invented = make_row(evidence=["Kutipan yang tidak ada di dalam chunk sumber sama sekali."])
    assert "evidence_bukan_kutipan" in _validate_row(invented, None, context)


def test_question_types_complete():
    assert len(QUESTION_TYPES) == 8

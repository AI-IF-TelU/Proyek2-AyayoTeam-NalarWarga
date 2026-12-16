"""Normalisasi teks OCR dan penilaian kualitas halaman (dataset v2.1)."""

from __future__ import annotations

import re
import unicodedata
from collections import Counter

PAGE_MARKER_RE = re.compile(r"^<<<PAGE (\d+)>>>[ \t]*$", re.MULTILINE)
PAGE_MARKER_ANY_RE = re.compile(r"<<<PAGE \d+>>>")

OCR_FIXES = (
    ("SISTEM\nITI\nIK\nINDONESIA", "SISTEM POLITIK INDONESIA"),
    ("SISTEM ITI IK INDONESIA", "SISTEM POLITIK INDONESIA"),
    ("Pengantan", "Pengantar"),
    ("PENDIDIKAN POLITIK  DALAM", "PENDIDIKAN POLITIK DALAM"),
)

_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_SPACES_RE = re.compile(r"[ \t\u00a0]+")
_BLANK_RE = re.compile(r"\n{3,}")
_TOKEN_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+")
_VOWELS = set("aeiouAEIOU")
_ALLOWED_PUNCT = set(".,;:!?()[]{}\"'“”‘’—–-/%&+=<>*#@_|")


def clean_text(text: str) -> str:
    """Normalisasi + koreksi OCR eksak; dipakai juga oleh test regresi."""
    return normalize_text(text)


def normalize_text(text: str, repeated_lines=None) -> str:
    """NFKC, buang karakter kontrol, terapkan OCR_FIXES, rapikan spasi.

    ``repeated_lines`` berisi baris header/footer yang muncul berulang di banyak
    halaman dokumen; baris tersebut dibuang bila diberikan.
    """
    text = unicodedata.normalize("NFKC", text or "")
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    text = _CONTROL_RE.sub("", text)
    for old, new in OCR_FIXES:
        text = text.replace(old, new)
    lines = []
    for line in text.split("\n"):
        stripped = _SPACES_RE.sub(" ", line).strip()
        if repeated_lines and stripped and stripped in repeated_lines:
            continue
        lines.append(stripped)
    text = "\n".join(lines)
    text = _BLANK_RE.sub("\n\n", text)
    return text.strip()


def split_pages(text: str):
    """Pecah teks berpenanda ``<<<PAGE n>>>`` menjadi list ``(page_no, text)``."""
    matches = list(PAGE_MARKER_RE.finditer(text or ""))
    if not matches:
        body = (text or "").strip()
        return [(1, body)] if body else []
    pages = []
    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        pages.append((int(match.group(1)), text[start:end].strip()))
    return pages


def repeated_header_lines(pages, min_share=0.4, min_pages=5) -> set[str]:
    """Baris pendek yang muncul di >= ``min_share`` halaman dianggap header/footer."""
    pages = list(pages)
    if len(pages) < min_pages:
        return set()
    counter = Counter()
    for _, body in pages:
        seen = set()
        for line in body.split("\n"):
            line = _SPACES_RE.sub(" ", line).strip()
            if 3 <= len(line) <= 80 and line not in seen:
                counter[line] += 1
                seen.add(line)
    threshold = max(3, int(len(pages) * min_share))
    return {line for line, count in counter.items() if count >= threshold}


def _bad_token_ratio(tokens) -> float:
    if not tokens:
        return 1.0
    bad = 0
    for token in tokens:
        low = token.lower()
        if not (_VOWELS & set(low)):
            bad += 1
            continue
        consonants = 0
        for ch in low:
            if ch not in _VOWELS:
                consonants += 1
                if consonants >= 4:
                    bad += 1
                    break
            else:
                consonants = 0
    return bad / len(tokens)


def page_quality(page_text: str) -> dict:
    """Skor 0-1 + alasan flagged untuk satu halaman (tanpa penanda halaman)."""
    text = (page_text or "").strip()
    compact = re.sub(r"\s+", " ", text)
    length = len(compact)
    chars = [ch for ch in compact if not ch.isspace()]
    letters = [ch for ch in chars if ch.isalpha()]
    alpha_ratio = len(letters) / max(1, len(chars))
    tokens = _TOKEN_RE.findall(compact)
    bad_token_ratio = _bad_token_ratio(tokens)
    symbols = [ch for ch in chars if not ch.isalnum() and ch not in _ALLOWED_PUNCT]
    symbol_ratio = len(symbols) / max(1, len(chars))

    reasons = []
    if length < 200:
        reasons.append("short")
    if alpha_ratio < 0.55:
        reasons.append("alpha_ratio")
    if bad_token_ratio > 0.25:
        reasons.append("bad_token_ratio")
    if symbol_ratio > 0.08:
        reasons.append("symbol_ratio")
    if "\ufffd" in text:
        reasons.append("replacement_char")
    if PAGE_MARKER_ANY_RE.search(text):
        reasons.append("page_marker_in_text")

    penalty = 0.0
    penalty += min(0.5, (200 - min(length, 200)) / 200 * 0.5)
    penalty += max(0.0, 0.55 - alpha_ratio) * 1.2
    penalty += max(0.0, bad_token_ratio - 0.05) * 1.2
    penalty += max(0.0, symbol_ratio - 0.02) * 3.0
    score = round(max(0.0, min(1.0, 1.0 - penalty)), 3)
    return {
        "length": length,
        "alpha_ratio": round(alpha_ratio, 3),
        "bad_token_ratio": round(bad_token_ratio, 3),
        "symbol_ratio": round(symbol_ratio, 3),
        "score": score,
        "flagged": bool(reasons),
        "reasons": reasons,
    }


def suspicious_lines(page_text: str, limit=20):
    """Baris mencurigakan untuk laporan audit (bukan untuk filtering otomatis)."""
    rows = []
    for line in (page_text or "").split("\n"):
        line = line.strip()
        if len(line) < 25:
            continue
        chars = [ch for ch in line if not ch.isspace()]
        symbols = sum(1 for ch in chars if not ch.isalnum() and ch not in _ALLOWED_PUNCT)
        ratio = symbols / max(1, len(chars))
        bad = _bad_token_ratio(_TOKEN_RE.findall(line))
        if ratio > 0.2 or bad > 0.4 or "\ufffd" in line:
            rows.append((round(ratio + bad, 3), line[:160]))
    rows.sort(reverse=True)
    return [line for _, line in rows[:limit]]

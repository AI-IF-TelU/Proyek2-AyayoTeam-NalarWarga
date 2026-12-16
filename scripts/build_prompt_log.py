"""Bangun log prompt (tanpa respons) dari dua sumber terpisah.

  * `omp`  — seluruh prompt pengguna omp.sh pada folder/proyek ini
             (arsip sesi omp.sh: transcript + prompt history).
  * `kilo` — seluruh prompt pada laporan AI-LOG plugin Kilo di docs/ai-logs/reports.

Masing-masing menghasilkan satu .md + satu .pdf. Respons tidak pernah dicatat.

Pemakaian:
    python scripts/build_prompt_log.py import-dump dump.json      # omp: impor arsip + render
    python scripts/build_prompt_log.py add --text "..."           # omp: catat satu prompt manual
    python scripts/build_prompt_log.py build                      # omp: render ulang md + pdf
    python scripts/build_prompt_log.py list                       # omp: ringkas isi store
    python scripts/build_prompt_log.py kilo import                # kilo: parse laporan + render
    python scripts/build_prompt_log.py kilo build
    python scripts/build_prompt_log.py kilo list
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
WIB = ZoneInfo("Asia/Jakarta")
FONT_DIR = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
MANUAL_SESSION = "manual"
SLASH = re.compile(r"^/[A-Za-z][\w:.-]*$")  # perintah klien murni, bukan prompt

OMP = {
    "key": "omp",
    "dir": ROOT / "docs" / "omp-prompt-log",
    "title": "Log Prompt — Nalar Warga (omp.sh)",
    "subtitle": "Rekaman lengkap seluruh prompt pengguna pada folder/proyek ini melalui omp.sh. "
    "Respons agen tidak dicatat.",
    "header_right": "Hanya prompt; respons tidak dicatat",
    "source": "Arsip sesi omp.sh folder proyek (archive) + pencatatan manual",
    "notes": ["Perintah slash murni (mis. `/models`, `/resume`) bukan prompt, jadi tidak dicatat."],
    "meta_extra": [("Tidak dicatat", "Perintah slash murni (mis. /models, /resume) — bukan prompt")],
}

KILO = {
    "key": "kilo",
    "dir": ROOT / "docs" / "prompt-log",
    "title": "Log Prompt — Nalar Warga (Kilo Code)",
    "subtitle": "Rekaman seluruh prompt pengguna pada laporan AI-LOG Kilo Code "
    "(`docs/ai-logs/reports/`). Respons agen tidak dicatat.",
    "header_right": "Hanya baris berperan Prompt",
    "source": "Laporan AI-LOG plugin Kilo (docs/ai-logs/reports)",
    "notes": [
        "Hanya baris berperan **Prompt** pada tabel kronologi laporan yang diambil; "
        "baris **Respons** dan bagian lain laporan diabaikan.",
        "Teks prompt diambil apa adanya dari laporan. Spasi pada sebagian laporan sudah rusak "
        "saat laporan dibuat; di sini tidak diperbaiki agar tetap jujur sebagai bukti.",
    ],
    "meta_extra": [("Cakupan", "Semua berkas AI-LOG di docs/ai-logs/reports")],
}


def cfg_paths(cfg: dict) -> dict:
    cfg = dict(cfg)
    cfg["store"] = cfg["dir"] / "prompts.jsonl"
    cfg["md"] = cfg["dir"] / "PROMPT-LOG.md"
    cfg["pdf"] = cfg["dir"] / "PROMPT-LOG.pdf"
    return cfg


OMP, KILO = cfg_paths(OMP), cfg_paths(KILO)


# ---------------------------------------------------------------- store


def member_id() -> str:
    cfg = ROOT / ".kilo" / "member.local.json"
    try:
        return json.loads(cfg.read_text(encoding="utf-8"))["member_id"]
    except Exception:
        return "member-unset"


def prompt_id(session: str, at: str, text: str) -> str:
    return hashlib.sha1(f"{session}|{at}|{text}".encode("utf-8")).hexdigest()[:16]


def norm_text(raw: bytes) -> str:
    return raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").strip("\n")


def is_command(text: str) -> bool:
    return bool(SLASH.match(text.strip()))


def order(entries: list[dict]) -> list[dict]:
    """Sesi urut waktu dibuat; di dalam sesi urut waktu prompt; nomor global 1..N."""
    def key(e: dict):
        return (e.get("session") == MANUAL_SESSION, e.get("session_created") or e["at"], e["at"])

    ordered = sorted(entries, key=key)
    for i, e in enumerate(ordered, 1):
        e["seq"] = i
    return ordered


def load_store(cfg: dict) -> list[dict]:
    if not cfg["store"].exists():
        return []
    rows = [json.loads(line) for line in cfg["store"].read_text(encoding="utf-8").splitlines() if line.strip()]
    return order(rows)


def write_store(cfg: dict, entries: list[dict]) -> None:
    cfg["dir"].mkdir(parents=True, exist_ok=True)
    with cfg["store"].open("w", encoding="utf-8", newline="\n") as fh:
        for e in entries:
            fh.write(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n")


def sessions_of(entries: list[dict]) -> list[dict]:
    groups: dict[str, dict] = {}
    for e in entries:
        g = groups.setdefault(
            e["session"],
            {
                "session": e["session"],
                "created": e.get("session_created") or e["at"],
                "title": e.get("session_title") or "",
                "model": e.get("session_model") or "",
                "report": e.get("session_report") or "",
                "prompts": [],
            },
        )
        g["prompts"].append(e)
    out = sorted(groups.values(), key=lambda g: (g["session"] == MANUAL_SESSION, g["created"], g["session"]))
    for i, g in enumerate(out, 1):
        g["no"] = i
    return out


# ---------------------------------------------------------------- omp ingest


def cmd_import_dump(args: argparse.Namespace, cfg: dict = OMP) -> None:
    raw = sys.stdin.buffer.read() if args.file in (None, "-") else Path(args.file).read_bytes()
    dump = json.loads(raw.decode("utf-8-sig"))
    existing = {e["id"]: e for e in load_store(cfg) if not is_command(e["prompt"])}
    added = 0
    for sess in dump:
        sid = sess["id"]
        created = sess.get("created") or ""
        title = (sess.get("title") or "").strip()
        for p in sess.get("prompts") or []:
            text = norm_text((p.get("text") or "").encode("utf-8"))
            if not text.strip() or is_command(text):
                continue
            at = p.get("at") or created
            pid = prompt_id(sid, at, text)
            if pid in existing:
                continue
            existing[pid] = {
                "id": pid,
                "session": sid,
                "session_created": created,
                "session_title": title,
                "session_model": "",
                "session_report": "",
                "at": at,
                "member": member_id(),
                "agent": "omp.sh",
                "source": p.get("src") or "archive",
                "prompt": text,
            }
            added += 1
    entries = order(list(existing.values()))
    write_store(cfg, entries)
    build(entries, cfg)
    print(f"impor: {added} prompt baru, total {len(entries)} prompt / {len(sessions_of(entries))} sesi")
    print(f"render: {cfg['md'].relative_to(ROOT)} + {cfg['pdf'].relative_to(ROOT)}")


def read_manual(args: argparse.Namespace) -> str:
    if args.file == "-" or (args.file is None and not args.text):
        raw = sys.stdin.buffer.read()
    elif args.file:
        raw = Path(args.file).read_bytes()
    else:
        raw = args.text.encode("utf-8")
    text = norm_text(raw)
    if not text.strip():
        sys.exit("prompt kosong: tidak ada yang dicatat")
    return text


def cmd_add(args: argparse.Namespace, cfg: dict = OMP) -> None:
    text = read_manual(args)
    now = datetime.now(WIB).isoformat(timespec="seconds")
    sid = args.session or MANUAL_SESSION
    entry = {
        "id": prompt_id(sid, now, text),
        "session": sid,
        "session_created": args.session_created or now,
        "session_title": args.session_title or "Dicatat manual",
        "session_model": "",
        "session_report": "",
        "at": now,
        "member": member_id(),
        "agent": "omp.sh",
        "source": "manual",
        "prompt": text,
    }
    entries = load_store(cfg)
    if any(e["id"] == entry["id"] for e in entries):
        sys.exit("prompt ini sudah tercatat")
    entries = order(entries + [entry])
    write_store(cfg, entries)
    build(entries, cfg)
    print(f"tercatat: Prompt #{entry['seq']:03d} ({len(text)} karakter) -> {cfg['md'].relative_to(ROOT)} + PDF")


# ---------------------------------------------------------------- kilo ingest

REPORT_META = {
    "member": re.compile(r"^- Anggota:\s*(.+)$", re.M),
    "session": re.compile(r"^- Session ID:\s*(\S+)\s*$", re.M),
    "model": re.compile(r"^- Model \(jika tersedia\):\s*(.+)$", re.M),
    "date": re.compile(r"^- Tanggal/waktu:\s*(.+?)\s+WIB", re.M),
    "log_id": re.compile(r"^- Log ID:\s*`([^`]+)`", re.M),
}
ROW = re.compile(r"^\| (\d+) \| ([^|]+?) \| ([^|]*) \| (.*) \|\s*$")


def parse_report_time(value: str) -> str:
    stamp = re.sub(r"\s+WIB.*$", "", value.strip())
    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(stamp, fmt).replace(tzinfo=WIB).isoformat()
        except ValueError:
            continue
    return datetime.now(WIB).isoformat(timespec="seconds")


def cell_text(cell: str) -> str:
    return cell.replace("\\|", "|").replace("<br>", "\n").strip("\n")


def parse_reports() -> tuple[list[dict], list[dict]]:
    entries: list[dict] = []
    empties: list[dict] = []
    reports = sorted((ROOT / "docs" / "ai-logs" / "reports").glob("AI-LOG-*.md"))
    if not reports:
        sys.exit("tidak ada laporan AI-LOG di docs/ai-logs/reports; pakai `kilo build` untuk render ulang dari store")
    for path in reports:
        text = path.read_text(encoding="utf-8")
        meta = {}
        for key, pattern in REPORT_META.items():
            m = pattern.search(text)
            meta[key] = (m.group(1).strip() if m else "")
        session = meta["session"] or path.stem.split("-ses_")[-1]
        session = session if session.startswith("ses_") else "ses_" + session
        first_at = ""
        for line in text.splitlines():
            m = ROW.match(line)
            if not m or m.group(3).strip() != "Prompt":
                continue
            at = parse_report_time(m.group(2))
            prompt = cell_text(m.group(4))
            if not prompt.strip():
                empties.append({"session": session, "member": meta["member"] or "member-unset",
                                "at": at, "report": path.name})
                continue
            if is_command(prompt):
                continue
            first_at = first_at or at
            entries.append(
                {
                    "id": prompt_id(session, at, prompt),
                    "session": session,
                    "session_created": first_at,
                    "session_title": meta["member"] or "member-unset",
                    "session_model": meta["model"],
                    "session_report": path.name,
                    "at": at,
                    "member": meta["member"] or "member-unset",
                    "agent": "Kilo Code",
                    "source": "report",
                    "prompt": prompt,
                }
            )
    for e in entries:
        e["session_created"] = e["session_created"] or e["at"]
    return entries, empties


def cmd_kilo_import(args: argparse.Namespace) -> None:
    entries, no_text = parse_reports()
    entries = order(entries)
    write_store(KILO, entries)
    build(entries, KILO, no_text)
    print(f"impor: {len(entries)} prompt / {len(sessions_of(entries))} sesi, "
          f"{len(no_text)} baris Prompt tanpa teks -> {KILO['md'].relative_to(ROOT)} + PDF")


# ---------------------------------------------------------------- render


def to_wib(iso: str, with_date: bool = True) -> str:
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(WIB)
    except ValueError:
        return iso
    return dt.strftime("%Y-%m-%d %H:%M" if with_date else "%H:%M") + " WIB"


def fence_for(text: str) -> str:
    longest = run = 0
    for ch in text:
        run = run + 1 if ch == "`" else 0
        longest = max(longest, run)
    return "`" * max(3, longest + 1)


def preview(text: str, width: int = 70) -> str:
    flat = " ".join(text.split()).replace("|", "\\|")
    return flat if len(flat) <= width else flat[: width - 1] + "…"


_DROP = set(range(0x1F000, 0x1FB00)) | set(range(0xFE00, 0xFE10)) | {0x200D, 0x200B, 0x20E3}
_EMOJI = range(0x1F000, 0x1FB00)
_CTRL = {cp: None for cp in list(range(0, 9)) + [11, 12] + list(range(14, 32)) + [0x7F]}
_MONO_GLYPHS: set[int] | None = None  # codepoint yang tersedia di font mono PDF


def clean(text: str) -> str:
    """Buang emoji/penanda variasi (font PDF tidak memuatnya)."""
    return "".join(ch for ch in text if ord(ch) not in _DROP and ord(ch) >= 32)


def render_md(entries: list[dict], groups: list[dict], cfg: dict, no_text: list[dict]) -> str:
    out = [
        f"# {cfg['title']}",
        "",
        cfg["subtitle"],
        f"Log omp.sh dan log Kilo Code berada di berkas terpisah; berkas ini khusus **{cfg['key']}**.",
        "",
        "## Metadata",
        "",
        f"- Jumlah prompt: **{len(entries)}**",
        f"- Jumlah sesi: **{len(groups)}**",
        f"- Rentang waktu: {to_wib(entries[0]['at'])} → {to_wib(entries[-1]['at'])}" if entries else "- Rentang waktu: —",
        f"- Sumber: {cfg['source']}",
        f"- Store kanonis: `{cfg['store'].relative_to(ROOT).as_posix()}`",
        f"- Versi PDF: `{cfg['pdf'].relative_to(ROOT).as_posix()}`",
        f"- Dirender: {to_wib(datetime.now(WIB).isoformat())}",
    ]
    out += [f"- Catatan: {note}" for note in cfg["notes"]]

    out += ["", "## Ringkasan per sesi", "", f"| Sesi | Dibuat (WIB) | Judul | Prompt | Karakter |", "|---|---|---|---|---|"]
    for g in groups:
        out.append(
            f"| {g['no']} | {to_wib(g['created'])} | {clean(g['title']) or '—'} | "
            f"{len(g['prompts'])} | {sum(len(e['prompt']) for e in g['prompts'])} |"
        )

    for g in groups:
        out += [
            "",
            "---",
            "",
            f"## Sesi {g['no']} — {to_wib(g['created'])}",
            "",
            f"- **Judul:** {clean(g['title']) or '—'}",
            f"- **Session ID:** `{g['session']}`",
        ]
        if g["model"]:
            out.append(f"- **Model:** {g['model']}")
        if g["report"]:
            out.append(f"- **Laporan:** `docs/ai-logs/reports/{g['report']}`")
        out += [
            f"- **Jumlah prompt:** {len(g['prompts'])}",
            "",
            "| # | Waktu (WIB) | Karakter | Baris | Pratinjau |",
            "|---|---|---|---|---|",
        ]
        for e in g["prompts"]:
            out.append(
                f"| {e['seq']} | {to_wib(e['at'])} | {len(e['prompt'])} | "
                f"{e['prompt'].count(chr(10)) + 1} | {preview(e['prompt'])} |"
            )
        for e in g["prompts"]:
            fence = fence_for(e["prompt"])
            out += [
                "",
                f"### Prompt {e['seq']:03d}",
                "",
                f"- **Waktu:** {to_wib(e['at'])}",
                f"- **Sesi:** {g['no']} (`{g['session']}`)",
                f"- **Anggota:** {e['member']}",
                f"- **Panjang:** {len(e['prompt'])} karakter, {e['prompt'].count(chr(10)) + 1} baris",
                "",
                f"{fence}text",
                e["prompt"],
                fence,
            ]

    if no_text:
        out += [
            "",
            "---",
            "",
            "## Lampiran — baris Prompt tanpa teks",
            "",
            "Baris berperan Prompt pada laporan yang tidak memuat teks apa pun "
            "(mis. pesan otomatis/lampiran tanpa caption). Tidak ada isi yang bisa dicatat.",
            "",
            "| # | Sesi | Waktu (WIB) | Laporan |",
            "|---|---|---|---|",
        ]
        for i, row in enumerate(sorted(no_text, key=lambda r: r["at"]), 1):
            out.append(f"| {i} | `{row['session']}` | {to_wib(row['at'])} | `{row['report']}` |")
    return "\n".join(out) + "\n"


def _pdf_safe(text: str) -> str:
    text = text.translate(_CTRL).translate({cp: 0x25A1 for cp in _EMOJI})
    if _MONO_GLYPHS is not None:
        text = "".join(ch if ch in "\n\t" or ord(ch) in _MONO_GLYPHS else "\u25a1" for ch in text)
    text = text.replace("\t", "    ")
    lines = [line.replace("  ", "\u00a0\u00a0").replace("\u00a0 ", "\u00a0\u00a0") for line in text.split("\n")]
    text = "\n".join(lines)
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return text.replace("\u00a0", "&nbsp;").replace("\n", "<br/>")


def _pdf_fonts():
    global _MONO_GLYPHS
    from reportlab.lib.fonts import addMapping
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    mono, sans, sans_b = "Courier", "Helvetica", "Helvetica-Bold"
    for name, regular, bold in (("Consolas", "consola.ttf", "consolab.ttf"), ("SegoeUI", "segoeui.ttf", "segoeuib.ttf")):
        reg, bld = FONT_DIR / regular, FONT_DIR / bold
        if reg.exists() and bld.exists():
            pdfmetrics.registerFont(TTFont(name, str(reg)))
            pdfmetrics.registerFont(TTFont(name + "-Bold", str(bld)))
            addMapping(name, 0, 0, name)
            addMapping(name, 1, 0, name + "-Bold")
            if name == "Consolas":
                mono = name
            else:
                sans, sans_b = name, name + "-Bold"
    glyphs = getattr(pdfmetrics.getFont(mono).face, "charToGlyph", None)
    _MONO_GLYPHS = set(glyphs) if glyphs else None
    return mono, sans, sans_b


def render_pdf(entries: list[dict], groups: list[dict], cfg: dict, no_text: list[dict]) -> None:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        BaseDocTemplate,
        Frame,
        KeepTogether,
        PageBreak,
        PageTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )

    mono, sans, sans_b = _pdf_fonts()
    grey = colors.HexColor("#555555")
    accent = colors.HexColor("#0B4F6C")
    rule = colors.HexColor("#D8DEE4")

    title_st = ParagraphStyle("title", fontName=sans_b, fontSize=20, leading=25, textColor=accent)
    sub_st = ParagraphStyle("sub", fontName=sans, fontSize=9.5, leading=13.5, textColor=grey)
    sess_st = ParagraphStyle("sess", fontName=sans_b, fontSize=13, leading=17, textColor=accent, spaceBefore=2)
    sess_meta = ParagraphStyle("sessmeta", fontName=sans, fontSize=8.5, leading=11, textColor=grey)
    h2_st = ParagraphStyle("h2", fontName=sans_b, fontSize=11, leading=14, spaceBefore=2)
    pnum_st = ParagraphStyle("pnum", fontName=sans_b, fontSize=9.5, leading=12, textColor=colors.HexColor("#111111"))
    meta_st = ParagraphStyle("meta", fontName=sans, fontSize=7.8, leading=10.5, textColor=grey)
    cell_st = ParagraphStyle("cell", fontName=sans, fontSize=7.8, leading=10.2)
    head_st = ParagraphStyle("head", fontName=sans_b, fontSize=7.8, leading=10.2)
    body_st = ParagraphStyle(
        "body",
        fontName=mono,
        fontSize=7.2,
        leading=9.1,
        alignment=TA_LEFT,
        wordWrap="CJK",
        textColor=colors.HexColor("#111111"),
        backColor=colors.HexColor("#F4F6F8"),
        borderPadding=(4.5, 5.5, 4.5, 5.5),
        borderColor=rule,
        borderWidth=0.5,
        borderRadius=2,
    )

    header_left, header_right = cfg["title"], cfg["header_right"]
    footer_left = cfg["pdf"].relative_to(ROOT).as_posix()

    def page(canvas, doc):
        canvas.saveState()
        canvas.setFont(sans, 7.2)
        canvas.setFillColor(grey)
        canvas.drawString(18 * mm, A4[1] - 12 * mm, header_left)
        canvas.drawRightString(A4[0] - 18 * mm, A4[1] - 12 * mm, header_right)
        canvas.setStrokeColor(rule)
        canvas.setLineWidth(0.5)
        canvas.line(18 * mm, A4[1] - 14 * mm, A4[0] - 18 * mm, A4[1] - 14 * mm)
        canvas.drawString(18 * mm, 11 * mm, footer_left)
        canvas.drawRightString(A4[0] - 18 * mm, 11 * mm, f"Halaman {doc.page}")
        canvas.restoreState()

    doc = BaseDocTemplate(
        str(cfg["pdf"]),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=19 * mm,
        bottomMargin=17 * mm,
        title=cfg["title"],
        author=entries[0]["member"] if entries else "",
        subject="Rekaman prompt pengguna (tanpa respons)",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="body")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=page)])

    total_chars = sum(len(e["prompt"]) for e in entries)
    flow = [
        Spacer(1, 4 * mm),
        Paragraph(cfg["title"], title_st),
        Paragraph(cfg["subtitle"], sub_st),
        Spacer(1, 4 * mm),
    ]
    meta_rows = [
        [Paragraph("Jumlah prompt", head_st), Paragraph(str(len(entries)), cell_st)],
        [Paragraph("Jumlah sesi", head_st), Paragraph(str(len(groups)), cell_st)],
        [Paragraph("Total karakter", head_st), Paragraph(f"{total_chars:,}".replace(",", "."), cell_st)],
        [
            Paragraph("Rentang waktu (WIB)", head_st),
            Paragraph(f"{to_wib(entries[0]['at'])} → {to_wib(entries[-1]['at'])}" if entries else "—", cell_st),
        ],
        [Paragraph("Sumber", head_st), Paragraph(cfg["source"], cell_st)],
        [Paragraph("Store kanonis", head_st), Paragraph(cfg["store"].relative_to(ROOT).as_posix(), cell_st)],
    ]
    meta_rows += [[Paragraph(label, head_st), Paragraph(value, cell_st)] for label, value in cfg["meta_extra"]]
    meta_tbl = Table(meta_rows, colWidths=[40 * mm, doc.width - 40 * mm])
    meta_tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                ("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#E3E8ED")),
            ]
        )
    )
    flow += [meta_tbl]
    if cfg["notes"]:
        flow.append(Spacer(1, 3 * mm))
        flow.append(Paragraph("<br/>".join(cfg["notes"]), sub_st))
    flow += [Spacer(1, 5 * mm), Paragraph("Ringkasan per sesi", h2_st), Spacer(1, 1.5 * mm)]

    rows = [[Paragraph(h, head_st) for h in ("Sesi", "Dibuat (WIB)", "Judul", "Prompt", "Karakter")]]
    for g in groups:
        rows.append(
            [
                Paragraph(str(g["no"]), cell_st),
                Paragraph(to_wib(g["created"]), cell_st),
                Paragraph(clean(g["title"]) or "—", cell_st),
                Paragraph(str(len(g["prompts"])), cell_st),
                Paragraph(str(sum(len(e["prompt"]) for e in g["prompts"])), cell_st),
            ]
        )
    tbl = Table(rows, colWidths=[12 * mm, 33 * mm, doc.width - 78 * mm, 15 * mm, 18 * mm], repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEF3F7")),
                ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#E3E8ED")),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    flow += [tbl]

    for g in groups:
        subtitle = " &nbsp;·&nbsp; ".join(
            part for part in (clean(g["title"]), g["model"], g["session"], f"{len(g['prompts'])} prompt") if part
        )
        flow += [
            PageBreak(),
            Paragraph(f"Sesi {g['no']} — {to_wib(g['created'])}", sess_st),
            Paragraph(subtitle, sess_meta),
            Spacer(1, 4 * mm),
        ]
        for e in g["prompts"]:
            head = [
                Paragraph(f"Prompt {e['seq']:03d}", pnum_st),
                Paragraph(
                    f"{to_wib(e['at'])} &nbsp;·&nbsp; {e['member']} &nbsp;·&nbsp; {len(e['prompt'])} karakter "
                    f"&nbsp;·&nbsp; {e['prompt'].count(chr(10)) + 1} baris",
                    meta_st,
                ),
                Spacer(1, 1.8 * mm),
            ]
            body = Paragraph(_pdf_safe(e["prompt"]), body_st)
            if len(e["prompt"]) < 1500:
                flow.append(KeepTogether(head + [body]))
            else:
                flow.extend(head + [body])
            flow.append(Spacer(1, 4 * mm))

    if no_text:
        flow += [
            PageBreak(),
            Paragraph("Lampiran — baris Prompt tanpa teks", sess_st),
            Paragraph(
                "Baris berperan Prompt pada laporan yang tidak memuat teks apa pun "
                "(mis. pesan otomatis/lampiran tanpa caption). Tidak ada isi yang bisa dicatat.",
                sess_meta,
            ),
            Spacer(1, 3 * mm),
        ]
        rows = [[Paragraph(h, head_st) for h in ("#", "Sesi", "Waktu (WIB)", "Laporan")]]
        for i, row in enumerate(sorted(no_text, key=lambda r: r["at"]), 1):
            rows.append([
                Paragraph(str(i), cell_st),
                Paragraph(row["session"], cell_st),
                Paragraph(to_wib(row["at"]), cell_st),
                Paragraph(row["report"], cell_st),
            ])
        tbl = Table(rows, colWidths=[10 * mm, 52 * mm, 32 * mm, doc.width - 94 * mm], repeatRows=1)
        tbl.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEF3F7")),
                    ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#E3E8ED")),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        flow.append(tbl)

    doc.build(flow)


def build(entries: list[dict], cfg: dict, no_text: list[dict] | None = None) -> None:
    cfg["dir"].mkdir(parents=True, exist_ok=True)
    groups = sessions_of(entries)
    no_text = no_text or []
    cfg["md"].write_text(render_md(entries, groups, cfg, no_text), encoding="utf-8", newline="\n")
    render_pdf(entries, groups, cfg, no_text)


def cmd_build(args: argparse.Namespace, cfg: dict = OMP) -> None:
    entries = load_store(cfg)
    if not entries:
        sys.exit("store kosong: tidak ada prompt untuk dirender")
    build(entries, cfg)
    print(f"dirender: {len(entries)} prompt / {len(sessions_of(entries))} sesi -> {cfg['md'].relative_to(ROOT)} + PDF")


def cmd_list(args: argparse.Namespace, cfg: dict = OMP) -> None:
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    entries = load_store(cfg)
    groups = sessions_of(entries)
    for g in groups:
        print(f"Sesi {g['no']}: {to_wib(g['created'])} | {clean(g['title'])[:50]} | {len(g['prompts'])} prompt")
    for e in entries:
        print(f"{e['seq']:03d}  {to_wib(e['at'])}  {len(e['prompt']):>6} char  {preview(e['prompt'], 60)}")
    print(f"total: {len(entries)} prompt / {len(groups)} sesi")


# ---------------------------------------------------------------- cli


def add_common(sub, cfg: dict, build_func) -> None:
    imp = sub.add_parser("import-dump" if cfg is OMP else "import",
                         help="impor sumber lalu render ulang")
    imp.add_argument("file", nargs="?", default="-", help="path dump JSON, default stdin")
    imp.set_defaults(func=build_func)
    b = sub.add_parser("build", help="render ulang md + pdf dari store")
    b.set_defaults(func=lambda a: cmd_build(a, cfg))
    ls = sub.add_parser("list", help="ringkas isi store")
    ls.set_defaults(func=lambda a: cmd_list(a, cfg))


def main() -> None:
    parser = argparse.ArgumentParser(description="Log prompt -> satu .md + satu .pdf")
    sub = parser.add_subparsers(dest="cmd", required=True)

    add_common(sub, OMP, cmd_import_dump)
    add = sub.add_parser("add", help="catat satu prompt omp manual lalu render ulang")
    add.add_argument("file", nargs="?", help="path file prompt, atau '-' untuk stdin")
    add.add_argument("--text", help="isi prompt langsung")
    add.add_argument("--session", help="session id (default: 'manual')")
    add.add_argument("--session-created", help="waktu dibuat sesi (ISO)")
    add.add_argument("--session-title", help="judul sesi")
    add.set_defaults(func=lambda a: cmd_add(a, OMP))

    kilo = sub.add_parser("kilo", help="log prompt dari laporan AI-LOG Kilo")
    kilo_sub = kilo.add_subparsers(dest="kilo_cmd", required=True)
    imp = kilo_sub.add_parser("import", help="parse docs/ai-logs/reports lalu render ulang")
    imp.set_defaults(func=cmd_kilo_import)
    b = kilo_sub.add_parser("build", help="render ulang dari store")
    b.set_defaults(func=lambda a: cmd_build(a, KILO))
    ls = kilo_sub.add_parser("list", help="ringkas isi store")
    ls.set_defaults(func=lambda a: cmd_list(a, KILO))

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

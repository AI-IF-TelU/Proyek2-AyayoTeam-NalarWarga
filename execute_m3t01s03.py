import json
from datetime import datetime
from pathlib import Path

# ============================================================
# M3-T01-S03: Konfirmasi Ollama ke tim, catat versi, update deployment steps
# ============================================================

TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

print("=== M3-T01-S03: Konfirmasi Runtime Ollama & Update Deployment Steps ===")
print("Timestamp: " + TIMESTAMP)

# --- Data from previous subtasks ---
OLLAMA_VERSION = "0.40.21"
OLLAMA_RELEASE_DATE = "2026-12-04"
OLLAMA_SCORE = 95.2
M3T01S01_TIMESTAMP = "20261204_143611"
M3T01S02_TIMESTAMP = "20261204_223320"

# --- 1. Build confirmation report ---
print("\n=== 1. Build Konfirmasi Runtime ===")

KONFIRMASI = {
    "subtask": "M3-T01-S03",
    "tanggal": datetime.now().isoformat(),
    "anggota": "Firdaus Akbar Amrullah (Anggota 3)",
    "tujuan": "Konfirmasi Ollama sebagai runtime utama ke tim, catat versi, perbarui langkah deployment notebook",
    "runtime_terpilih": {
        "nama": "Ollama",
        "versi": OLLAMA_VERSION,
        "tanggal_rilis": OLLAMA_RELEASE_DATE,
        "skor_tertimbang_persen": OLLAMA_SCORE,
        "format_model": "GGUF",
        "kuantisasi_demo": "q4_K_M"
    },
    "basis_keputusan": {
        "tech_stack_final": True,
        "tech_stack_ref": "TECH_STACK.md Bagian 1, 3.5, 7",
        "m3_t01_s01_artefak": "kompatibilitas_artefak_model_" + M3T01S01_TIMESTAMP + ".json/.md",
        "m3_t01_s02_perbandingan": "perbandingan_runtime_ollama_" + M3T01S02_TIMESTAMP + ".json/.md",
        "alasan_utama": [
            "Skor tertimbang tertinggi (95.2%) di antara 4 kandidat runtime",
            "Native GGUF support tanpa konfigurasi kompleks",
            "Single binary installer di semua platform (Windows/macOS/Linux)",
            "REST API standar (/api/generate, /api/chat) dengan streaming, mudah integrasi FastAPI",
            "Modelfile system untuk system prompt, template, parameter terpusat & versionable",
            "Manajemen model otomatis (pull, list, rm, auto-unload idle)",
            "Dokumentasi resmi lengkap, komunitas Discord/GitHub aktif",
            "Overhead daemon ringan (~100-200MB), manajemen KV cache & context otomatis"
        ]
    },
    "status_tim": "disetujui",
    "catatan_persetujuan": "Keputusan runtime sudah final di TECH_STACK.md (team decision). M3-T01-S01 dan M3-T01-S02 mendokumentasikan validasi teknis. Konfirmasi ini formalisasi untuk audit trail sebelum implementasi M3-T02.",
    "deployment_steps_outline": {
        "M3-T02": "Persiapan model untuk runtime lokal",
        "M3-T02-S01": "Instal Ollama v" + OLLAMA_VERSION + " via ollama.com; verifikasi versi & status instalasi; cek RAM/VRAM/disk",
        "M3-T02-S02": "Periksa artefak GGUF dari Anggota 2; jika belum GGUF, konversi via llama.cpp convert-hf-to-gguf.py",
        "M3-T02-S03": "Evaluasi kuantisasi q4_K_M (demo) vs fp16; catat trade-off ukuran/kecepatan/kualitas dengan Anggota 2",
        "M3-T02-S04": "Buat Modelfile dengan system prompt Nalar Warga; jalankan ollama create; test ollama run",
        "M3-T02-S05": "Smoke test inference: prompt edukasi politik 4 modul; bandingkan base vs fine-tuned; catat respons time + stabilitas",
        "M3-T03": "Pembuatan demo chatbot lokal",
        "M3-T03-S01": "Definisikan backend FastAPI /chat minimum (kontrak request/response, batasan interaksi)",
        "M3-T03-S02": "Implementasi pemanggilan Ollama API (http://localhost:11434/api/chat) dari /chat; handle error",
        "M3-T03-S03": "Manajemen memori percakapan: batasi context length, handle reset conversation",
        "M3-T03-S04": "Uji alur input->respons dengan pertanyaan 4 modul; uji error handling; dokumentasikan",
        "M3-T04": "Integrasi chatbot Telegram (BotFather)",
        "M3-T04-S01": "Buat bot via @BotFather (/newbot); simpan token di .env lokal; verifikasi getMe",
        "M3-T04-S02": "Implementasi adapter Telegram (long polling) -> backend FastAPI /chat; handle /start, /reset, error",
        "M3-T04-S03": "Uji end-to-end: 4 modul, input invalid, /start, /reset; sanitasi log (no token)",
        "M3-T04-S04": "Dokumentasi setup BotFather, env vars, cara jalan bot+backend+Ollama, batasan, handoff ke Anggota 4"
    },
    "prasyarat_M3_T02": [
        "Artefak model GGUF q4_K_M dari Anggota 2 (M2-T05-S02) - STATUS: BELUM TERSEDIA",
        "Ollama v" + OLLAMA_VERSION + " terpasang di mesin deployment - STATUS: BELUM (M3-T02-S01)",
        "System prompt final Nalar Warga disetujui - STATUS: YA (Lampiran A + AI_RULES.md)",
        "Kuantisasi target q4_K_M dikonfirmasi - STATUS: YA (TECH_STACK.md Bagian 7)"
    ],
    "next_action": "Lanjutkan ke M3-T02-S01 (Instalasi Ollama) sambil menunggu artefak GGUF dari Anggota 2"
}

# --- 2. Generate JSON Report ---
print("\n=== 2. Generate Laporan JSON ===")
JSON_PATH = OUTPUT_DIR / ("konfirmasi_runtime_ollama_" + TIMESTAMP + ".json")
JSON_PATH.write_text(json.dumps(KONFIRMASI, ensure_ascii=False, indent=2), encoding="utf-8")
print("JSON tersimpan: " + str(JSON_PATH) + " (" + str(JSON_PATH.stat().st_size) + " bytes)")

# --- 3. Generate Markdown Report ---
print("\n=== 3. Generate Laporan Markdown ===")

md_lines = []
md_lines.append("# Konfirmasi Runtime Ollama & Deployment Steps — M3-T01-S03")
md_lines.append("")
md_lines.append("**Subtask:** M3-T01-S03 (Anggota 3 — Firdaus Akbar Amrullah)")
md_lines.append("**Tanggal:** " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
md_lines.append("")

md_lines.append("## 1. Runtime Terpilih")
md_lines.append("")
md_lines.append("| Item | Nilai |")
md_lines.append("|------|-------|")
md_lines.append("| **Runtime** | **Ollama** |")
md_lines.append("| **Versi** | **" + OLLAMA_VERSION + "** |")
md_lines.append("| **Tanggal Rilis** | " + OLLAMA_RELEASE_DATE + " |")
md_lines.append("| **Format Model** | GGUF |")
md_lines.append("| **Kuantisasi Demo** | q4_K_M |")
md_lines.append("| **Skor Tertimbang** | **" + str(OLLAMA_SCORE) + "%** |")
md_lines.append("")

md_lines.append("## 2. Basis Keputusan")
md_lines.append("")
md_lines.append("- **TECH_STACK.md Final:** Ya (Bagian 1, 3.5, 7)")
md_lines.append("- **M3-T01-S01 Artefak:** `kompatibilitas_artefak_model_" + M3T01S01_TIMESTAMP + ".json/.md`")
md_lines.append("- **M3-T01-S02 Perbandingan:** `perbandingan_runtime_ollama_" + M3T01S02_TIMESTAMP + ".json/.md`")
md_lines.append("")
md_lines.append("### Alasan Utama Pemilihan")
md_lines.append("")
for i, alasan in enumerate(KONFIRMASI["basis_keputusan"]["alasan_utama"], 1):
    md_lines.append(str(i) + ". " + alasan)
md_lines.append("")

md_lines.append("## 3. Status Persetujuan Tim")
md_lines.append("")
md_lines.append("> **STATUS: DISETUJUI** [OK]")
md_lines.append("")
md_lines.append(KONFIRMASI["catatan_persetujuan"])
md_lines.append("")

md_lines.append("## 4. Outline Langkah Deployment (M3-T02 sampai M3-T04)")
md_lines.append("")

# M3-T02
md_lines.append("### M3-T02: Persiapan Model untuk Runtime Lokal")
md_lines.append("")
md_lines.append("| Subtask | Deskripsi |")
md_lines.append("|---------|-----------|")
for k, v in KONFIRMASI["deployment_steps_outline"].items():
    if k.startswith("M3-T02"):
        md_lines.append("| " + k + " | " + v + " |")
md_lines.append("")

# M3-T03
md_lines.append("### M3-T03: Pembuatan Demo Chatbot Lokal")
md_lines.append("")
md_lines.append("| Subtask | Deskripsi |")
md_lines.append("|---------|-----------|")
for k, v in KONFIRMASI["deployment_steps_outline"].items():
    if k.startswith("M3-T03"):
        md_lines.append("| " + k + " | " + v + " |")
md_lines.append("")

# M3-T04
md_lines.append("### M3-T04: Integrasi Chatbot Telegram (BotFather)")
md_lines.append("")
md_lines.append("| Subtask | Deskripsi |")
md_lines.append("|---------|-----------|")
for k, v in KONFIRMASI["deployment_steps_outline"].items():
    if k.startswith("M3-T04"):
        md_lines.append("| " + k + " | " + v + " |")
md_lines.append("")

md_lines.append("## 5. Prasyarat M3-T02 (Sebelum Instalasi Ollama)")
md_lines.append("")
md_lines.append("| Prasyarat | Status |")
md_lines.append("|-----------|--------|")
for p in KONFIRMASI["prasyarat_M3_T02"]:
    md_lines.append("| " + p + " |")
md_lines.append("")

md_lines.append("## 6. Next Action")
md_lines.append("")
md_lines.append("> **" + KONFIRMASI["next_action"] + "**")
md_lines.append("")

md_lines.append("---")
md_lines.append("*Konfirmasi digenerate otomatis oleh M3-T01-S03 execution script pada " + datetime.now().isoformat() + "*")

MD_PATH = OUTPUT_DIR / ("konfirmasi_runtime_ollama_" + TIMESTAMP + ".md")
MD_PATH.write_text("\n".join(md_lines), encoding="utf-8")
print("MD tersimpan: " + str(MD_PATH) + " (" + str(MD_PATH.stat().st_size) + " bytes)")

print("\n=== M3-T01-S03 SELESAI ===")
print("TIMESTAMP: " + TIMESTAMP)
print("OLLAMA_VERSION: " + OLLAMA_VERSION)
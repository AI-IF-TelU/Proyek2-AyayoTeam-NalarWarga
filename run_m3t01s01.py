import json
import os
from pathlib import Path
from datetime import datetime
from huggingface_hub import model_info

TIMESTAMP = datetime.now().strftime('%Y%m%d_%H%M%S')
OUTPUT_DIR = Path('outputs')
OUTPUT_DIR.mkdir(exist_ok=True)

print('=== 1. Pemeriksaan Artefak Model Lokal ===')
model_paths = [
    Path('models'),
    Path('model'),
    Path('artifacts'),
    Path('checkpoints'),
    Path('outputs'),
    Path('.'),
]

found_gguf = []
found_adapter = []
found_safetensors = []

for base in model_paths:
    if base.exists():
        found_gguf.extend(list(base.rglob('*.gguf')))
        found_adapter.extend([p for p in base.rglob('*') if p.is_dir() and 'adapter' in p.name.lower()])
        found_safetensors.extend(list(base.rglob('*.safetensors')))

print('File GGUF ditemukan      :', len(found_gguf))
for f in found_gguf:
    size_mb = f.stat().st_size / (1024**2)
    print('  -', f, '({:.1f} MB)'.format(size_mb))

print('Direktori adapter ditemukan:', len(found_adapter))
for d in found_adapter:
    print('  -', d)

print('File .safetensors ditemukan:', len(found_safetensors))
for f in found_safetensors:
    size_mb = f.stat().st_size / (1024**2)
    print('  -', f, '({:.1f} MB)'.format(size_mb))

print()
print('=== 2. Informasi Base Model (Referensi Hugging Face) ===')
BASE_MODEL_ID = 'Qwen/Qwen2.5-3B-Instruct'
try:
    info = model_info(BASE_MODEL_ID)
    print('Model ID          :', info.modelId)
    print('Arsitektur        :', getattr(info, 'pipeline_tag', 'N/A'))
    print('Tags              :', info.tags)
    print('Likes             :', info.likes)
    print('Last modified     :', info.lastModified)
    if hasattr(info, 'siblings'):
        total_size = sum(s.rfilename.endswith('.safetensors') and getattr(s, 'size', 0) or 0 for s in info.siblings)
        if total_size > 0:
            print('Total safetensors : {:.2f} GB'.format(total_size / (1024**3)))
except Exception as e:
    print('Gagal ambil info HF:', e)

print()
print('=== 3. Format yang Didukung Ollama ===')
OLLAMA_FORMATS = [
    {'format': 'GGUF', 'supported': True, 'note': 'Format native Ollama via llama.cpp'},
    {'format': 'Hugging Face (safetensors/pytorch_model.bin)', 'supported': False, 'note': 'Perlu konversi ke GGUF dulu'},
    {'format': 'LoRA/PEFT adapter', 'supported': False, 'note': 'Perlu merge ke base model lalu konversi GGUF'},
    {'format': 'ONNX', 'supported': False, 'note': 'Tidak didukung Ollama'},
]
for f in OLLAMA_FORMATS:
    status = '[OK]' if f['supported'] else '[NO]'
    print('  {} {}: {}'.format(status, f['format'], f['note']))

print()
print('=== 4. Estimasi Kebutuhan Memori Inference (q4_K_M) ===')
BASE_PARAMS_B = 3.09
BITS_PER_PARAM_Q4KM = 4.5
EST_MODEL_SIZE_GB = BASE_PARAMS_B * BITS_PER_PARAM_Q4KM / 8
print('Base parameter      : {}B'.format(BASE_PARAMS_B))
print('Quantization target : q4_K_M (~{} bits/param)'.format(BITS_PER_PARAM_Q4KM))
print('Estimasi ukuran GGUF: {:.2f} GB'.format(EST_MODEL_SIZE_GB))
print('VRAM/RAM minimum    : {:.1f} GB (model + context + KV cache + overhead)'.format(EST_MODEL_SIZE_GB + 1.5))
print('Target demo         : q4_K_M (TECH_STACK.md bagian 7)')

print()
print('=== 5. Tokenizer Qwen2.5-3B-Instruct ===')
print('Tokenizer          : BPE (Byte Pair Encoding)')
print('Vocab size         : ~151,643 tokens')
print('Kompatibilitas     : Didukung llama.cpp/GGUF (tidak perlu konversi tokenizer terpisah)')

print()
print('=== 6. Checklist Prasyarat Deployment ===')
PRASYARAT = [
    {'item': 'Artefak GGUF q4_K_M tersedia', 'status': '❌ BELUM', 'catatan': 'Training v3 + export GGUF belum dijalankan (M2-T04/M2-T05)'},
    {'item': 'Base model Qwen2.5-3B-Instruct identified', 'status': '✅ YA', 'catatan': 'Ditetapkan di TECH_STACK.md'},
    {'item': 'Tokenizer kompatibel llama.cpp', 'status': '✅ YA', 'catatan': 'BPE, vocab ~151k, native support'},
    {'item': 'Ollama terpasang di mesin deployment', 'status': '❌ BELUM', 'catatan': 'Akan dilakukan M3-T02-S01'},
    {'item': 'Modelfile dengan system prompt Nalar Warga', 'status': '❌ BELUM', 'catatan': 'Akan dibuat M3-T02-S04'},
    {'item': 'System prompt final disetujui tim', 'status': '✅ YA', 'catatan': 'Lampiran A notebook + AI_RULES.md'},
    {'item': 'Kuantisasi target q4_K_M dikonfirmasi', 'status': '✅ YA', 'catatan': 'TECH_STACK.md bagian 7'},
]

for p in PRASYARAT:
    print('  {} {} — {}'.format(p['status'].replace('✅', '[OK]').replace('❌', '[NO]'), p['item'], p['catatan']))

print()
print('=== 7. Status Artefak dari Anggota 2 (M2-T05) ===')
ARTEFAK_STATUS = {
    'adapter_pilot_20_baris': {
        'status': 'ADA (lama)',
        'detail': 'Dilatih pada pilot 20 baris (train=16/val=2), bukan dataset v3',
        'lokasi': 'Tidak ditemukan di repo (sudah dihapus saat cleanup)'
    },
    'adapter_v3_423_baris': {
        'status': 'BELUM ADA',
        'detail': 'Training pada dataset v3 (train=336/val=39/test=48) belum dijalankan',
        'alasan': 'torch CPU-only di mesin Anggota 2; training diarahkan ke cloud (Colab/Kaggle)'
    },
    'merged_model_v3': {
        'status': 'BELUM ADA',
        'detail': 'Merge adapter v3 ke base model belum dilakukan'
    },
    'gguf_q4km_v3': {
        'status': 'BELUM ADA',
        'detail': 'Export GGUF q4_K_M dari merged model v3 belum dilakukan',
        'target': 'M2-T05-S02'
    }
}

for k, v in ARTEFAK_STATUS.items():
    print('  {}: {}'.format(k, v['status']))
    for dk, dv in v.items():
        if dk != 'status':
            print('    {}: {}'.format(dk, dv))

print()
print('=== 8. Ringkasan & Rekomendasi ===')
print('STATUS: ARTEFAK GGUF FINAL (q4_K_M) BELUM TERSEDIA')
print()
print('Gap utama:')
print('1. Fine-tuning pada dataset v3 (423 baris) belum dieksekusi (M2-T04-S02)')
print('2. Merge adapter + export GGUF q4_K_M belum dilakukan (M2-T05-S02)')
print('3. Verifikasi model fine-tuned v3 belum dilakukan (M2-T05-S01)')
print()
print('Rekomendasi:')
print('1. Koordinasi dengan Anggota 2 untuk timeline training v3 di cloud (Colab/Kaggle T4)')
print('2. Tunggu artefak GGUF q4_K_M final sebelum melanjutkan M3-T02 (persiapan Ollama)')
print('3. Sementara itu, bisa mempersiapkan: instalasi Ollama, Modelfile template, backend FastAPI skeleton')
print()
print('Estimasi ketersediaan artefak: bergantung jadwal training cloud Anggota 2.')

REPORT = {
    'subtask': 'M3-T01-S01',
    'tanggal': datetime.now().isoformat(),
    'anggota': 'Firdaus Akbar Amrullah (Anggota 3)',
    'base_model': BASE_MODEL_ID,
    'target_quantization': 'q4_K_M',
    'artefak_lokal': {
        'gguf_files': [str(f) for f in found_gguf],
        'adapter_dirs': [str(d) for d in found_adapter],
        'safetensors_files': [str(f) for f in found_safetensors]
    },
    'ollama_supported_formats': [f['format'] for f in OLLAMA_FORMATS if f['supported']],
    'estimasi_ukuran_gguf_gb': round(EST_MODEL_SIZE_GB, 2),
    'estimasi_vram_minimum_gb': round(EST_MODEL_SIZE_GB + 1.5, 1),
    'tokenizer': 'BPE (~151k vocab)',
    'prasyarat_checklist': PRASYARAT,
    'artefak_anggota2_status': ARTEFAK_STATUS,
    'kesimpulan': 'Artefak GGUF final belum tersedia. Training v3 + export GGUF q4_K_M belum dijalankan (M2-T04/M2-T05).',
    'rekomendasi': 'Koordinasi Anggota 2 untuk timeline training cloud. Tunggu artefak GGUF final sebelum M3-T02.'
}

REPORT_JSON = OUTPUT_DIR / 'kompatibilitas_artefak_model_{}.json'.format(TIMESTAMP)
REPORT_JSON.write_text(json.dumps(REPORT, ensure_ascii=False, indent=2), encoding='utf-8')
print('Laporan JSON tersimpan: {} ({} bytes)'.format(REPORT_JSON, REPORT_JSON.stat().st_size))

# Markdown report
md_lines = [
    '# Laporan Kompatibilitas Artefak Model — M3-T01-S01',
    '',
    '**Subtask:** M3-T01-S01 (Anggota 3 — Firdaus Akbar Amrullah)',
    '**Tanggal:** {}'.format(datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
    '**Base Model:** {}'.format(BASE_MODEL_ID),
    '**Target Kuantisasi:** q4_K_M',
    '',
    '## 1. Artefak Model Lokal',
    '',
    '| Jenis | Ditemukan | Detail |',
    '|-------|-----------|--------|',
]
for f in found_gguf:
    size_mb = f.stat().st_size / (1024**2)
    md_lines.append('| GGUF | ✅ | {} ({:.1f} MB) |'.format(f, size_mb))
for d in found_adapter:
    md_lines.append('| Adapter (dir) | ✅ | {} |'.format(d))
for f in found_safetensors:
    size_mb = f.stat().st_size / (1024**2)
    md_lines.append('| Safetensors | ✅ | {} ({:.1f} MB) |'.format(f, size_mb))
if not found_gguf and not found_adapter and not found_safetensors:
    md_lines.append('| — | ❌ | Tidak ada artefak model ditemukan di repo |')

md_lines.extend([
    '',
    '## 2. Format yang Didukung Ollama',
    '',
    '| Format | Didukung | Catatan |',
    '|--------|----------|---------|',
])
for f in OLLAMA_FORMATS:
    md_lines.append('| {} | {} | {} |'.format(f['format'], '✅' if f['supported'] else '❌', f['note']))

md_lines.extend([
    '',
    '## 3. Estimasi Kebutuhan Memori',
    '',
    '- Base parameter: {}B'.format(BASE_PARAMS_B),
    '- Quantization target: q4_K_M (~{} bits/param)'.format(BITS_PER_PARAM_Q4KM),
    '- Estimasi ukuran GGUF: **{:.2f} GB**'.format(EST_MODEL_SIZE_GB),
    '- VRAM/RAM minimum: **{:.1f} GB** (model + context + KV cache + overhead)'.format(EST_MODEL_SIZE_GB + 1.5),
    '',
    '## 4. Tokenizer',
    '',
    '- Tokenizer: BPE (Byte Pair Encoding)',
    '- Vocab size: ~151,643 tokens',
    '- Kompatibilitas: Didukung native llama.cpp/GGUF',
    '',
    '## 5. Checklist Prasyarat Deployment',
    '',
    '| Item | Status | Catatan |',
    '|------|--------|---------|',
])
for p in PRASYARAT:
    md_lines.append('| {} | {} | {} |'.format(p['item'], p['status'], p['catatan']))

md_lines.extend([
    '',
    '## 6. Status Artefak dari Anggota 2 (M2-T05)',
    '',
])
for k, v in ARTEFAK_STATUS.items():
    md_lines.append('### {}'.format(k))
    md_lines.append('- **Status:** {}'.format(v['status']))
    for dk, dv in v.items():
        if dk != 'status':
            md_lines.append('- **{}:** {}'.format(dk, dv))
    md_lines.append('')

md_lines.extend([
    '## 7. Kesimpulan & Rekomendasi',
    '',
    '> **STATUS: ARTEFAK GGUF FINAL (q4_K_M) BELUM TERSEDIA**',
    '',
    '**Gap utama:**',
    '1. Fine-tuning pada dataset v3 (423 baris) belum dieksekusi (M2-T04-S02)',
    '2. Merge adapter + export GGUF q4_K_M belum dilakukan (M2-T05-S02)',
    '3. Verifikasi model fine-tuned v3 belum dilakukan (M2-T05-S01)',
    '',
    '**Rekomendasi:**',
    '1. Koordinasi dengan Anggota 2 untuk timeline training v3 di cloud (Colab/Kaggle T4)',
    '2. Tunggu artefak GGUF q4_K_M final sebelum melanjutkan M3-T02 (persiapan Ollama)',
    '3. Sementara itu, bisa mempersiapkan: instalasi Ollama, Modelfile template, backend FastAPI skeleton',
    '',
    '**Estimasi ketersediaan artefak:** bergantung jadwal training cloud Anggota 2.',
])

REPORT_MD = OUTPUT_DIR / 'kompatibilitas_artefak_model_{}.md'.format(TIMESTAMP)
REPORT_MD.write_text('\n'.join(md_lines), encoding='utf-8')
print('Laporan MD tersimpan: {} ({} bytes)'.format(REPORT_MD, REPORT_MD.stat().st_size))

print()
print('=== M3-T01-S01 SELESAI ===')
print('TIMESTAMP:', TIMESTAMP)
print('EST_MODEL_SIZE_GB: {:.2f}'.format(EST_MODEL_SIZE_GB))
print('VRAM_MIN: {:.1f}'.format(EST_MODEL_SIZE_GB + 1.5))
import json
import re
from pathlib import Path

# Use the extracted file which has page markers
INPUT_FILE = Path('data/interim/Buku_Pintar_Pemilu_dan_Demokrasi_extracted.txt')
OUTPUT_FILE = Path('data/interim/source_chunks.jsonl')
SOURCE_TITLE = 'Buku Pintar Pemilu dan Demokrasi (KPU)'
SOURCE_URL = 'https://jdih.kpu.go.id/data/data_artikel/Buku%20Pintar%20Pemilu%20dan%20Demokrasi.pdf'
ACCESS_DATE = '2026-11-25'

text = INPUT_FILE.read_text(encoding='utf-8')

# Split by '=== HALAMAN' marker
pages = re.split(r'=== HALAMAN \d+ ===', text)
pages = [p.strip() for p in pages if p.strip()]

print(f'Total pages found: {len(pages)}')

# Define topic-based chunking: group pages by topic
topic_keywords = {
    'demokrasi-pancasila': ['demokrasi pancasila', 'nilai-nilai pancasila', 'musyawarah mufakat'],
    'pembagian-kekuasaan': ['kedudukan dpr', 'kedudukan dpd', 'kedudukan dprd', 'pembagian kekuasaan', 'kewenangan dpr', 'kewenangan dpd'],
    'kedaulatan-rakyat': ['kedaulatan rakyat', 'daulah', 'kekuasaan tertinggi'],
    'definisi-demokrasi': ['definisi demokrasi', 'demokrasi adalah', 'abraham lincoln'],
    'sejarah-demokrasi-indonesia': ['perkembangan demokrasi', 'periode 1945', 'periode 1959', 'periode 1966', 'periode 1999', 'orde baru', 'reformasi'],
    'hubungan-pemilu-demokrasi': ['apa hubungan pemilu', 'pemilu adalah sarana', 'kedaulatan rakyat untuk membentuk'],
    'definisi-pemilu': ['definisi pemilu', 'manuel kaisiepo', 'paimin napitupulu', 'uu nomor 7 tahun 2017'],
    'asas-pemilu': ['asas pemilu', 'asas luber', 'asas jurdil', 'langsung umum bebas rahasia', 'jujur adil'],
    'penyelenggara-pemilu': ['penyelenggara pemilu', 'komisi pemilihan umum', 'badan pengawas pemilu', 'dewan kehormatan'],
    'kewenangan-kpu': ['komisi pemilihan umum', 'kpu', 'kpu provinsi', 'kpu kabupaten', 'masa keanggotaan kpu'],
    'kewenangan-bawaslu': ['badan pengawas pemilu', 'bawaslu', 'bawaslu provinsi', 'panwaslu', 'pengawas pemilu lapangan'],
    'dkpp': ['dewan kehormatan', 'dkpp', 'kode etik penyelenggara'],
    'syarat-pemilih': ['siapa saja yang dapat didata', 'wni yang pada hari', 'berusia 17 tahun', 'anggota tni polri'],
    'rumah-pintar-pemilu': ['rumah pintar pemilu', 'lawang pinter', 'ruang pameran', 'maket', 'simulasi', 'post-test', 'audio-visual'],
}

def classify_chunk(text):
    text_lower = text.lower()
    scores = {}
    for topic, keywords in topic_keywords.items():
        score = sum(text_lower.count(kw) for kw in keywords)
        if score > 0:
            scores[topic] = score
    if scores:
        return max(scores, key=scores.get)
    return 'umum'

# First pass: classify each page
page_topics = [classify_chunk(page) for page in pages]

# Second pass: merge consecutive pages of same topic into chunks
chunks = []
current_chunk = {'pages': [], 'page_range': ''}
current_topic = None

for i, (page, topic) in enumerate(zip(pages, page_topics)):
    if topic != current_topic and current_chunk['pages']:
        # Save previous chunk
        current_chunk['topic'] = current_topic
        current_chunk['chunk_id'] = f'bukupintar-{len(chunks)+1:03d}'
        current_chunk['source_title'] = SOURCE_TITLE
        current_chunk['source_url'] = SOURCE_URL
        current_chunk['access_date'] = ACCESS_DATE
        chunks.append(current_chunk)
        current_chunk = {'pages': [], 'page_range': ''}
    
    if not current_chunk['pages']:
        current_chunk['page_range'] = f'{i+1}-{i+1}'
    else:
        start = current_chunk['page_range'].split('-')[0]
        current_chunk['page_range'] = f'{start}-{i+1}'
    
    current_chunk['pages'].append(page)
    current_topic = topic

# Save last chunk
if current_chunk['pages']:
    current_chunk['topic'] = current_topic
    current_chunk['chunk_id'] = f'bukupintar-{len(chunks)+1:03d}'
    current_chunk['source_title'] = SOURCE_TITLE
    current_chunk['source_url'] = SOURCE_URL
    current_chunk['access_date'] = ACCESS_DATE
    chunks.append(current_chunk)

# Build text for each chunk
for chunk in chunks:
    chunk['text'] = '\n\n'.join(chunk['pages'])
    del chunk['pages']

# Filter: keep chunks with >= 200 chars, or non-'umum' topics
filtered_chunks = []
for chunk in chunks:
    if len(chunk['text']) >= 200 or chunk['topic'] != 'umum':
        filtered_chunks.append(chunk)

# Write to JSONL
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    for chunk in filtered_chunks:
        f.write(json.dumps(chunk, ensure_ascii=False) + '\n')

print(f'Total raw chunks: {len(chunks)}')
print(f'Filtered chunks: {len(filtered_chunks)}')
for c in filtered_chunks:
    print(f'  {c["chunk_id"]}: topic={c["topic"]}, pages={c["page_range"]}, chars={len(c["text"])}')
print(f'Saved to {OUTPUT_FILE}')

# Also save topic list
topic_list = sorted(set(c['topic'] for c in filtered_chunks))
with open('data/interim/topic_list.json', 'w', encoding='utf-8') as f:
    json.dump(topic_list, f, ensure_ascii=False, indent=2)
print(f'Topic list: {topic_list}')
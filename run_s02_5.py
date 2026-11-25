import json
import pandas as pd

# Load deduplicated legal reasoning data
train_df = pd.read_csv("data/interim/legal_reasoning_train_deduplicated.csv")
test_df = pd.read_csv("data/interim/legal_reasoning_test_deduplicated.csv")
df = pd.concat([train_df, test_df], ignore_index=True)
print(f"Total legal reasoning items: {len(df)}")

# Keywords for relevant topics (4 modul)
relevant_keywords = [
    "pemilu", "pilkada", "kpu", "bawaslu", "dkpp",
    "pemilih", "hak pilih", "asas pemilu", "luber", "jurdil",
    "uu 7", "uu 8", "uu 10", "uu 14", "uu 17", "uu 22", "uu 27",
    "peraturan kpu", "peraturan bawaslu", "peraturan dkpp",
    "partai politik", "calon", "kampanye", "politik uang",
    "apbn", "apbd", "anggaran", "ppid", "keterbukaan informasi",
    "musrenbang", "aspirasi", "pengaduan", "partisipasi",
    "demokrasi", "kedaulatan", "dpr", "dpd", "dprd",
]

def is_relevant(text):
    text_lower = str(text).lower()
    return any(kw in text_lower for kw in relevant_keywords)

# Check pertanyaan, konteks_hukum, jawaban_resmi, topik columns
text_cols = ["pertanyaan", "konteks_hukum", "jawaban_resmi", "topik", "peraturan_rujukan", "pasal_terkait"]
mask = False
for col in text_cols:
    if col in df.columns:
        mask = mask | df[col].apply(is_relevant)

relevant_df = df[mask].copy()
print(f"Relevant items after keyword filter: {len(relevant_df)}")

# Further filter: only keep if topik matches our modules
target_topics = [
    "Pemilu & Demokrasi", "Hukum Pemilu", "KPU & BAWASLU",
    "Hak Pilih & Pemilih", "Asas Pemilu", "Partai Politik",
    "Politik Uang", "Kampanye", "APBN/APBD", "Anggaran",
    "PPID", "Keterbukaan Informasi", "Musrenbang",
    "Partisipasi Publik", "Pengaduan Layanan",
    "Demokrasi Pancasila", "Kedaulatan Rakyat", "DPR/DPD/DPRD",
]

# Check topik column
if "topik" in relevant_df.columns:
    topic_mask = relevant_df["topik"].apply(lambda x: any(t.lower() in str(x).lower() for t in target_topics))
    relevant_df = relevant_df[topic_mask]
    print(f"After topik filter: {len(relevant_df)}")

# Show sample of kept topics
if "topik" in relevant_df.columns:
    print("\nTopik yang tersisa:")
    for t in relevant_df["topik"].value_counts().head(20).items():
        print(f"  {t[0]}: {t[1]}")

# Convert to QA format
SOURCE_TITLE = "Indonesian Legal Reasoning & Instruction QA (DahonoLabs)"
SOURCE_URL = "https://huggingface.co/datasets/DahonoLabs/Indonesian-Legal-Reasoning-QA"
ACCESS_DATE = "2026-11-25"

qa_pairs = []
for _, row in relevant_df.iterrows():
    pertanyaan = str(row.get("pertanyaan", "")).strip()
    jawaban = str(row.get("jawaban_resmi", "")).strip()
    topik = str(row.get("topik", "")).strip()
    peraturan = str(row.get("peraturan_rujukan", "")).strip()
    pasal = str(row.get("pasal_terkait", "")).strip()
    
    if not pertanyaan or not jawaban:
        continue
    
    # Map to our modules
    module_id = 3  # Default to Modul 3 (Pemilu) for legal
    topic_slug = "hukum-pemilu"
    topik_lower = topik.lower()
    if any(kw in topik_lower for kw in ["apbn", "apbd", "anggaran", "ppid", "keterbukaan", "musrenbang", "partisipasi", "pengaduan"]):
        module_id = 2 if "anggaran" in topik_lower or "apbn" in topik_lower or "apbd" in topik_lower else 4
        topic_slug = "kebijakan-anggaran" if module_id == 2 else "partisipasi-pengawasan"
    elif any(kw in topik_lower for kw in ["demokrasi", "kedaulatan", "dpr", "dpd", "lembaga negara"]):
        module_id = 1
        topic_slug = "dasar-politik-pemerintahan"
    elif any(kw in topik_lower for kw in ["pemilu", "pilkada", "kpu", "bawaslu", "dkpp", "pemilih", "asas", "partai", "kampanye", "politik uang"]):
        module_id = 3
        topic_slug = "pemilu-literasi-pemilih"
    
    # Add source reference to answer
    source_ref = f" (Sumber: {peraturan}"
    if pasal and pasal != "nan":
        source_ref += f", {pasal}"
    source_ref += ")"
    
    qa_pairs.append({
        "question": pertanyaan,
        "answer": jawaban + source_ref,
        "source_chunk_id": f"legal-{row.get('id', 'unknown')}",
        "module_id": module_id,
        "topic": topic_slug,
        "source_title": SOURCE_TITLE,
        "source_url": SOURCE_URL,
        "access_date": ACCESS_DATE,
        "generation_method": "conversion"
    })

# Save
with open("data/interim/qa_legal_relevant.jsonl", "w", encoding="utf-8") as f:
    for qa in qa_pairs:
        f.write(json.dumps(qa, ensure_ascii=False) + "\n")

print(f"\nGenerated {len(qa_pairs)} QA pairs from Legal Reasoning")
from collections import Counter
mod_counts = Counter(q["module_id"] for q in qa_pairs)
topic_counts = Counter(q["topic"] for q in qa_pairs)
print(f"Per module: {dict(mod_counts)}")
print(f"Per topic: {dict(topic_counts)}")

print("\nSample QA:")
for qa in qa_pairs[:3]:
    print(f"  Q: {qa['question'][:100]}...")
    print(f"  A: {qa['answer'][:100]}...")
    print(f"  Module: {qa['module_id']}, Topic: {qa['topic']}")
    print()
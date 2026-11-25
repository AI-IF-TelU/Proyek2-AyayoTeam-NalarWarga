import json
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from collections import Counter

# Load Buku Pintar QA (only source available)
all_qa = []
with open("data/interim/qa_buku_pintar.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        all_qa.append(json.loads(line))

print(f"Total QA from Buku Pintar: {len(all_qa)}")

# Legal Reasoning contributes 0 relevant QA - skip
print("Legal Reasoning: 0 relevant QA (content not suitable for civic education modules)")

# Exact duplicate removal (based on question)
seen_questions = set()
unique_qa = []
for qa in all_qa:
    q_norm = qa["question"].strip().lower()
    if q_norm not in seen_questions:
        seen_questions.add(q_norm)
        unique_qa.append(qa)

print(f"After exact dedup: {len(unique_qa)}")

# Near-duplicate removal (cosine similarity >= 0.9 on questions)
questions = [qa["question"] for qa in unique_qa]
if len(questions) > 1:
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    tfidf_matrix = vectorizer.fit_transform(questions)
    similarity_matrix = cosine_similarity(tfidf_matrix)

    to_remove = set()
    for i in range(len(questions)):
        if i in to_remove:
            continue
        for j in range(i + 1, len(questions)):
            if j in to_remove:
                continue
            if similarity_matrix[i, j] >= 0.9:
                # Keep the one with longer answer (more informative)
                if len(unique_qa[i]["answer"]) >= len(unique_qa[j]["answer"]):
                    to_remove.add(j)
                else:
                    to_remove.add(i)
                    break

    final_qa = [qa for i, qa in enumerate(unique_qa) if i not in to_remove]
    print(f"After near-dedup (cosine>=0.9): {len(final_qa)}")
    print(f"Removed {len(to_remove)} near-duplicates")
else:
    final_qa = unique_qa
    print("Only 1 QA, skipping near-dedup")

# Save combined raw QA
with open("data/interim/qa_pairs_raw.jsonl", "w", encoding="utf-8") as f:
    for qa in final_qa:
        f.write(json.dumps(qa, ensure_ascii=False) + "\n")

# Stats
mod_counts = Counter(q["module_id"] for q in final_qa)
topic_counts = Counter(q["topic"] for q in final_qa)
method_counts = Counter(q["generation_method"] for q in final_qa)
source_counts = Counter(q["source_title"] for q in final_qa)

print(f"\n=== FINAL QA STATS ===")
print(f"Total QA pairs: {len(final_qa)}")
print(f"Per module: {dict(sorted(mod_counts.items()))}")
print(f"Per topic: {dict(topic_counts)}")
print(f"Per method: {dict(method_counts)}")
print(f"Per source: {dict(source_counts)}")

# Module names
mod_names = {1: "Modul 1: Dasar politik & pemerintahan", 2: "Modul 2: Kebijakan & anggaran", 3: "Modul 3: Pemilu & literasi pemilih", 4: "Modul 4: Partisipasi & pengawasan", 0: "Unclassified"}
print("\nPer module (named):")
for mid in sorted(mod_counts):
    print(f"  {mod_names.get(mid, f'Modul {mid}')}: {mod_counts[mid]}")

# Check target
if len(final_qa) >= 300:
    print(f"\n✅ TARGET TERCAPAI: >= 300 QA pairs")
else:
    print(f"\n⚠️ TARGET BELUM TERCAPAI: {len(final_qa)}/300 QA pairs")
    print("   Catatan: Modul 2 & 4 tidak memiliki data dari Buku Pintar. Legal Reasoning tidak relevan untuk edukasi politik.")
    print("   Diperlukan sumber tambahan: UU APBN/APBD, UU KIP, panduan Musrenbang/PPID, dll.")
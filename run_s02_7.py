import json
import re
import csv

with open("data/interim/qa_pairs_raw.jsonl", "r", encoding="utf-8") as f:
    qa_pairs = [json.loads(line) for line in f]

required_fields = [
    "question", "answer", "source_chunk_id", "module_id",
    "topic", "source_title", "source_url", "access_date", "generation_method"
]

print(f"Total QA: {len(qa_pairs)}")
print(f"\nField completeness:")
for field in required_fields:
    count = sum(1 for qa in qa_pairs if field in qa and qa[field])
    print(f"  {field}: {count}/{len(qa_pairs)} ({100*count/len(qa_pairs):.1f}%)")

# Verify module_id values
mod_values = set(qa["module_id"] for qa in qa_pairs)
print(f"\nModule IDs present: {sorted(mod_values)}")
print(f"  1=Modul 1, 2=Modul 2, 3=Modul 3, 4=Modul 4, 0=Unclassified")

# Verify access_date format
date_ok = all(re.match(r'^\d{4}-\d{2}-\d{2}$', qa["access_date"]) for qa in qa_pairs)
print(f"Access date format valid: {date_ok}")

# Verify source_url exists in provenance
prov_urls = set()
with open("data/raw/provenance.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        prov_urls.add(row.get("source_url", ""))

qa_urls = set(qa["source_url"] for qa in qa_pairs)
all_in_prov = qa_urls.issubset(prov_urls)
print(f"All source_urls in provenance.csv: {all_in_prov}")
if not all_in_prov:
    print(f"  Missing: {qa_urls - prov_urls}")

# Sample output
print("\n=== SAMPLE QA (first 3) ===")
for i, qa in enumerate(qa_pairs[:3]):
    print(f"--- QA {i+1} ---")
    for k, v in qa.items():
        print(f"  {k}: {v[:100] if isinstance(v, str) and len(v) > 100 else v}")
    print()
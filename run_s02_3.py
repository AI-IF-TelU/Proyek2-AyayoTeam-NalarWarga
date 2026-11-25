import json

# Load topic list from previous step
with open("data/interim/topic_list.json", "r", encoding="utf-8") as f:
    topic_list = json.load(f)

# Manual mapping topic -> (module_id, modul_nama)
topic_to_module = {
    "demokrasi-pancasila": (1, "Dasar politik dan pemerintahan"),
    "pembagian-kekuasaan": (1, "Dasar politik dan pemerintahan"),
    "kedaulatan-rakyat": (1, "Dasar politik dan pemerintahan"),
    "definisi-demokrasi": (1, "Dasar politik dan pemerintahan"),
    "sejarah-demokrasi-indonesia": (1, "Dasar politik dan pemerintahan"),
    "hubungan-pemilu-demokrasi": (3, "Pemilu dan literasi pemilih"),
    "definisi-pemilu": (3, "Pemilu dan literasi pemilih"),
    "asas-pemilu": (3, "Pemilu dan literasi pemilih"),
    "penyelenggara-pemilu": (3, "Pemilu dan literasi pemilih"),
    "kewenangan-kpu": (3, "Pemilu dan literasi pemilih"),
    "kewenangan-bawaslu": (3, "Pemilu dan literasi pemilih"),
    "dkpp": (3, "Pemilu dan literasi pemilih"),
    "syarat-pemilih": (3, "Pemilu dan literasi pemilih"),
    "rumah-pintar-pemilu": (3, "Pemilu dan literasi pemilih"),
    "umum": (0, "Tidak terklasifikasi"),
}

# Print mapping
print("=== Topic -> Module Mapping ===")
for topic in topic_list:
    mid, mname = topic_to_module.get(topic, (0, "Tidak terklasifikasi"))
    print(f"  {topic}: module_id={mid} ({mname})")

# Save mapping
mapping_data = {}
for topic in topic_list:
    mid, mname = topic_to_module.get(topic, (0, "Tidak terklasifikasi"))
    mapping_data[topic] = {"module_id": mid, "module_name": mname}

with open("data/interim/topic_module_mapping.json", "w", encoding="utf-8") as f:
    json.dump(mapping_data, f, ensure_ascii=False, indent=2)
print("\nSaved mapping to data/interim/topic_module_mapping.json")

# Summary per module
from collections import Counter
mod_counts = Counter(mapping_data[t]["module_id"] for t in topic_list)
print("\nChunks per module:")
for mid in sorted(mod_counts):
    name = {1:"Modul 1", 3:"Modul 3", 0:"Unclassified"}.get(mid, f"Modul {mid}")
    print(f"  {name}: {mod_counts[mid]} chunks")
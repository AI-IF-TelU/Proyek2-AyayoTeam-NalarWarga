import json
import re

# Load chunks
chunks = []
with open("data/interim/source_chunks.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        chunks.append(json.loads(line))

# Load topic->module mapping
with open("data/interim/topic_module_mapping.json", "r", encoding="utf-8") as f:
    topic_module = json.load(f)

SOURCE_TITLE = "Buku Pintar Pemilu dan Demokrasi (KPU)"
SOURCE_URL = "https://jdih.kpu.go.id/data/data_artikel/Buku%20Pintar%20Pemilu%20dan%20Demokrasi.pdf"
ACCESS_DATE = "2026-11-25"

# Question templates per topic (heuristic)
templates = {
    "demokrasi-pancasila": [
        ("Apa itu Demokrasi Pancasila?", "Demokrasi Pancasila adalah demokrasi yang dijiwai oleh nilai-nilai Pancasila sebagai satu kesatuan, yaitu: Ketuhanan Yang Maha Esa, Kemanusiaan yang adil dan beradab, Persatuan Indonesia, Kerakyatan yang dipimpin oleh hikmat kebijaksanaan dalam permusyawaratan/perwakilan, dan Keadilan sosial bagi seluruh rakyat Indonesia."),
        ("Apa azas utama Demokrasi Pancasila?", "Azas utama Demokrasi Pancasila adalah pengambilan keputusan melalui musyawarah mufakat, yang bermakna pengambilan keputusan berdasarkan kehendak orang banyak (rakyat) sehingga tercapai kebulatan pendapat."),
    ],
    "pembagian-kekuasaan": [
        ("Apa bedanya DPR, DPD, dan DPRD?", "DPR (Dewan Perwakilan Rakyat) mewakili rakyat secara nasional dan berwenang legislasi, anggaran, dan pengawasan. DPD (Dewan Perwakilan Daerah) mewakili daerah dan mengawasi urusan daerah, tidak berwenang legislasi. DPRD (Dewan Perwakilan Rakyat Daerah) mewakili rakyat di tingkat provinsi/kabupaten/kota dan mengawasi pemerintah daerah."),
        ("Apa kewenangan DPR dalam pembentukan undang-undang?", "DPR berwenang menyetujui atau tidak menyetujui RUU menjadi UU, serta berhak mengajukan RUU (hak inisiatif) bersama Presiden."),
    ],
    "kedaulatan-rakyat": [
        ("Apa arti kedaulatan rakyat?", "Kedaulatan rakyat berarti kekuasaan tertinggi ada di tangan rakyat; pemerintahan mendapat mandat dari rakyat, oleh rakyat, dan untuk rakyat. Hal ini sejalan dengan makna demokrasi sebagai pemerintahan dari, oleh, dan untuk rakyat."),
    ],
    "definisi-demokrasi": [
        ("Apa definisi demokrasi menurut Abraham Lincoln?", "Demokrasi adalah pemerintahan dari rakyat, oleh rakyat, dan untuk rakyat (from the people, by the people, for the people)."),
        ("Apa ciri-ciri negara demokrasi?", "Ciri negara demokrasi: memiliki lembaga perwakilan rakyat, adanya pemilu, adanya lembaga pengawas, pemerintahan berdasarkan hukum (konstitusional)."),
    ],
    "sejarah-demokrasi-indonesia": [
        ("Bagaimana perkembangan demokrasi di Indonesia?", "Perkembangan demokrasi Indonesia dibagi 4 periode: 1945-1959 (parlementer), 1959-1965 (terpimpin), 1966-1998 (Pancasila Orde Baru), 1999-sekarang (Pancasila Reformasi)."),
        ("Apa perbedaan demokrasi parlementer dan demokrasi terpimpin?", "Demokrasi parlementer (1945-1959) menonjolkan peranan parlemen dan partai politik. Demokrasi terpimpin (1959-1965) ditandai dominasi presiden, terbatasnya peranan partai, dan perkembangan pengaruh komunisme."),
    ],
    "hubungan-pemilu-demokrasi": [
        ("Apa hubungan Pemilu dengan Demokrasi?", "Pemilu adalah sarana perwujudan kedaulatan rakyat untuk membentuk pemerintahan perwakilan; pemilu mencerminkan kehendak rakyat, mengintegrasikan warga negara ke dalam proses politik, melegitimasi dan mengontrol kekuasaan pemerintahan."),
    ],
    "definisi-pemilu": [
        ("Apa definisi Pemilu menurut UU 7/2017?", "Pemilu adalah sarana kedaulatan rakyat untuk memilih anggota DPR, DPD, DPRD, Presiden/Wakil Presiden, dilaksanakan langsung, umum, bebas, rahasia, jujur, dan adil."),
        ("Mengapa Pemilu penting?", "Pemilu berfungsi memberi legitimasi atas kekuasaan, menjadi mekanisme pergantian kekuasaan berkala, dan mengintegrasikan warga negara ke dalam proses politik."),
    ],
    "asas-pemilu": [
        ("Apa asas Luber dan Jurdil dalam Pemilu?", "Luber: Langsung, Umum, Bebas, Rahasia. Jurdil: Jujur, Adil. Keduanya menjadi asas penyelenggaraan Pemilu menurut UU 7/2017."),
        ("Apa arti asas Langsung dalam Pemilu?", "Rakyat pemilih memberikan suara secara langsung sesuai kehendak hati nurani tanpa perantara."),
        ("Apa arti asas Rahasia dalam Pemilu?", "Rakyat pemilih dijamin tidak akan diketahui oleh siapapun siapa yang dipilihnya (secret ballot)."),
    ],
    "penyelenggara-pemilu": [
        ("Siapa penyelenggara Pemilu di Indonesia?", "Penyelenggara Pemilu terdiri atas KPU, BAWASLU, dan DKPP sebagai satu kesatuan fungsi."),
    ],
    "kewenangan-kpu": [
        ("Apa tugas KPU?", "KPU bertugas melaksanakan Pemilu. Terdiri atas KPU Pusat (7 orang), KPU Provinsi (5-7 orang), KPU Kabupaten/Kota (5 orang), bersifat hierarkis dan tetap. Masa keanggotaan 5 tahun."),
        ("Apa perbedaan KPU Pusat, Provinsi, dan Kabupaten/Kota?", "KPU Pusat (7 anggota) melaksanakan Pemilu nasional. KPU Provinsi (5-7 anggota) melaksanakan Pemilu di provinsi. KPU Kabupaten/Kota (5 anggota) melaksanakan Pemilu di kabupaten/kota. Ketiganya bersifat hierarkis."),
    ],
    "kewenangan-bawaslu": [
        ("Apa tugas BAWASLU?", "BAWASLU bertugas mengawasi penyelenggaraan Pemilu di seluruh wilayah NKRI. Terdiri atas BAWASLU RI (5 orang), BAWASLU Provinsi (5-7 orang), Panwaslu Kabupaten/Kota (5 orang), serta Panwaslu Kecamatan dan PPL secara ad hoc."),
    ],
    "dkpp": [
        ("Apa fungsi DKPP?", "DKPP (Dewan Kehormatan Penyelenggara Pemilu) bertugas menangani pelanggaran kode etik Penyelenggara Pemilu. Terdiri dari 7 orang: unsur KPU, BAWASLU, DPR, dan pemerintah. Bersifat tetap."),
    ],
    "syarat-pemilih": [
        ("Siapa yang berhak menjadi pemilih?", "WNI berusia 17 tahun atau sudah/pernah kawin, tidak terganggu jiwa/ingatan, tidak dicabut hak pilih berdasarkan putusan pengadilan yang berlaku tetap. Anggota TNI/Polri yang pensiun juga berhak."),
    ],
    "rumah-pintar-pemilu": [
        ("Apa itu Rumah Pintar Pemilu (Lawang Pinter)?", "Rumah Pintar Pemilu KPU Kota Bogor adalah sarana pendidikan pemilih berbentuk lorong dengan poster/banner statis, layar monitor digital, maket TPS, ruang simulasi pemungutan suara (manual & e-voting), post-test, dan ruang audio-visual."),
        ("Apa tujuan Rumah Pintar Pemilu?", "Menyajikan informasi Pemilu yang mudah diakses (aksesibel) dan meningkatkan wawasan pengetahuan pengunjung tentang Pemilu dan Demokrasi, membentuk pemilih yang bertanggung jawab, partisipatif, kritis, dan cerdas."),
    ],
}

qa_pairs = []
for chunk in chunks:
    topic = chunk["topic"]
    text = chunk["text"]
    chunk_id = chunk["chunk_id"]
    
    module_info = topic_module.get(topic, {"module_id": 0, "module_name": "Tidak terklasifikasi"})
    module_id = module_info["module_id"]
    
    if module_id == 0:
        continue  # Skip unclassified
    
    if topic in templates:
        for q, a in templates[topic]:
            qa_pairs.append({
                "question": q,
                "answer": a,
                "source_chunk_id": chunk_id,
                "module_id": module_id,
                "topic": topic,
                "source_title": SOURCE_TITLE,
                "source_url": SOURCE_URL,
                "access_date": ACCESS_DATE,
                "generation_method": "template"
            })
    else:
        # No template for this topic, skip (will be handled by Legal Reasoning if relevant)
        pass

# Save
with open("data/interim/qa_buku_pintar.jsonl", "w", encoding="utf-8") as f:
    for qa in qa_pairs:
        f.write(json.dumps(qa, ensure_ascii=False) + "\n")

print(f"Generated {len(qa_pairs)} QA pairs from Buku Pintar")
from collections import Counter
mod_counts = Counter(q["module_id"] for q in qa_pairs)
topic_counts = Counter(q["topic"] for q in qa_pairs)
method_counts = Counter(q["generation_method"] for q in qa_pairs)
print(f"Per module: {dict(mod_counts)}")
print(f"Per topic: {dict(topic_counts)}")
print(f"Per method: {dict(method_counts)}")

print("\nSample QA:")
for qa in qa_pairs[:5]:
    print(f"  Q: {qa['question'][:80]}...")
    print(f"  A: {qa['answer'][:80]}...")
    print(f"  Module: {qa['module_id']}, Topic: {qa['topic']}, Method: {qa['generation_method']}")
    print()
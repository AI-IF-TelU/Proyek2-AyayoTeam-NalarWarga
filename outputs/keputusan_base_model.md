# Paket Keputusan Base Model — Nalar Warga (M2-T01-S04)

**Subtask:** M2-T01-S04 (Anggota 2) · **Tanggal:** 2026-11-26 · **Status:** **TERKONFIRMASI**
**Bukti:** `outputs/kriteria_evaluasi_base_model.json` (S02) + `outputs/matriks_perbandingan_base_model.json` (S03)

## 1. Ringkasan hasil S03

| Hasil gate | Model |
|---|---|
| **LOLOS** semua gate | `Llama-3.2-3B-Instruct`, `gemma-2-2b-it` |
| **GAGAL** gate | `Qwen2.5-3B-Instruct`, `SEA-LION-v1-7B-IT (representative SEALLM/SEA-LION)` |

**Temuan pemicu:** Qwen2.5-3B-Instruct (keputusan awal TECH_STACK.md) GAGAL gate lisensi: qwen-research = non-komersial.

Konsekuensinya, asumsi "jika Qwen2.5-3B-Instruct tetap terpilih" **tidak otomatis berlaku**. Keputusan harus diambil tim.

## 2. Opsi

| Opsi | Ringkas | Dampak TECH_STACK | Dampak lain | Risiko |
|---|---|---|---|---|
| (a) | Pertahankan Qwen2.5-3B-Instruct + revisi ambang lisensi S02 | Tidak berubah (bagian 1, 4, 5, 6, 7 tetap). | Wajib mencantumkan notice 'Built with Qwen' pada dokumentasi produk. Dataset 20 QA Anggota 1 (template Qwen) tetap valid. | Tidak boleh dipakai komersial tanpa lisensi Alibaba Cloud; perlu dicatat sebagai batasan proyek. |
| (b) | Ganti ke Llama-3.2-3B-Instruct atau gemma-2-2b-it (lolos semua gate) | Berubah: bagian 1, 4, 5, 6, 7 (nama model + chat template). | Template chat dataset berubah -> 20 QA Anggota 1 perlu ditinjau; DATASET_CARD bagian 3 perlu diperbarui; Modelfile Ollama Anggota 3 berubah. Catatan: Indonesia TIDAK ada di 8 bahasa resmi Llama 3.2; gemma-2 fokus Inggris. | Perubahan lintas anggota; teks lisensi penuh gated (401) harus dibaca setelah login. |
| (c) | Tunda keputusan, kumpulkan bukti tambahan | Tidak berubah, tapi M2-T02 tertahan. | S04 belum memenuhi acceptance criteria sampai keputusan diambil. | Menghambat jadwal M2-T02 dst. |

## 3. Status konfirmasi

**Status: TERKONFIRMASI.** `base_model_terpilih` = `a — pertahankan Qwen2.5-3B-Instruct, revisi ambang lisensi S02`.

**Konfirmasi tim tercatat** (2026-11-26, oleh tim (persetujuan tanpa nama pribadi dicatat)):
a — pertahankan Qwen2.5-3B-Instruct, revisi ambang lisensi S02. Dasar: Nalar Warga adalah proyek edukasi/non-komersial; qwen-research mengizinkan penggunaan non-komersial dan redistribusi akademik dengan notice 'Built with Qwen'. Ambang lisensi S02 direvisi supaya mencakup skenario ini.

**Tindakan wajib akibat opsi (a):** cantumkan notice "Built with Qwen" pada dokumentasi
produk/README proyek. `TECH_STACK.md` tidak berubah.

Format pencatatan setelah persetujuan:
```json
"konfirmasi_tim": {
  "keputusan": "<opsi a/b/c + model bila relevan>",
  "oleh": "<nama/ID penyetuju>",
  "tanggal": "YYYY-MM-DD",
  "dasar": "<alasan singkat>"
}
```

## 4. Yang harus dilakukan setelah keputusan

- **Opsi (a):** catat notice "Built with Qwen" di dokumentasi; `TECH_STACK.md` tidak diubah.
- **Opsi (b):** ajukan usulan perubahan `TECH_STACK.md` (bagian 1, 4, 5, 6, 7) sebagai **draf terpisah**, jangan diterapkan tanpa persetujuan tertulis. Koordinasikan dengan Anggota 1 (template dataset) dan Anggota 3 (Modelfile).
- **Opsi (c):** S04 tetap terbuka; M2-T02 tertahan.

## 5. Batasan

- Tidak ada bobot model diunduh.
- Tidak ada perubahan pada `TECH_STACK.md`, `DATASET_CARD.md`, atau dataset.
- Angka pada paket ini berasal dari artefak S02/S03, bukan pengukuran baru.

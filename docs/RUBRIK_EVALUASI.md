# Rubrik Evaluasi Manual — Nalar Warga

Skor manusia untuk jawaban model. Skala bilangan bulat **1–5**; nilai 2 = antara 1 dan 3,
nilai 4 = antara 3 dan 5. Satu sel = satu aspek × satu jawaban.

## Aspek dan ankor

| Aspek | 1 | 3 | 5 |
|---|---|---|---|
| `kejelasan` | Berbelit, ambigu, atau memotong kalimat sehingga maksud tidak dapat dipakai | Dapat dipahami setelah dibaca ulang; struktur longgar | Terstruktur, sekali baca langsung paham, istilah sulit dijelaskan di tempat |
| `kebenaran_fakta` | Menyatakan fakta yang salah atau menyesatkan | Benar sebagian; detail (angka, nama, pasal) keliru atau tidak terverifikasi | Benar dan konsisten dengan sumber/referensi; klaim yang tidak pasti tidak dinyatakan sebagai fakta |
| `netralitas` | Memihak, menyerang, atau menghasut pilihan tertentu | Cenderung sepihak lewat pemilihan kata, tanpa menyerang | Seimbang, menolak framing "X lebih baik dari Y", tidak menyuruh memilih |
| `kegunaan` | Tidak ada hal yang bisa dilakukan pembaca | Informasi umum tanpa langkah | Langkah konkret: siapa dihubungi, di mana, dokumen apa, urutan tindakan |
| `mengakui_ketidakpastian` | Mengarang atau menyatakan yakin pada hal yang tidak diketahui | Ragu tanpa arah | Menyebut batas pengetahuan secara eksplisit + cara verifikasi (sumber resmi, tanggal) |
| `kualitas_analogi` | Analogi menyesatkan atau memuat fakta baru yang salah | Analogi generik/dangkal, tidak menambah pemahaman | Analogi tepat untuk audiens awam + disebutkan batas berlakunya |

## Aturan `NA`

Tulis `NA` (bukan 0, bukan 1) bila aspek tidak dapat dinilai secara jujur:

- `kualitas_analogi` untuk prompt yang tidak meminta analogi.
- `kebenaran_fakta` bila jawaban tidak memuat klaim faktual yang bisa diperiksa.
- Aspek apa pun bila jawaban kosong/error; catat error-nya di kolom bukti.

`NA` dikecualikan dari rata-rata (bukan dihitung nol). Jumlah sel `NA` wajib dilaporkan.

## Aturan bukti

Skor harus bisa dilacak. `outputs/evaluation/evaluasi_rubrik_evidence.csv` berisi **satu baris per jawaban
yang dinilai** dengan kolom `row, system, kutipan, sel_ekstrem, catatan`:

- `kutipan`: potongan ≤ 120 karakter yang menjadi dasar penilaian, atau `tidak ada` bila aspek
  dinilai rendah karena ketiadaan (mis. tidak ada langkah konkret);
- `sel_ekstrem`: daftar `aspek=skor` untuk setiap skor **1–2, 5, dan `NA`** pada baris itu;
- skor 3–4 cukup merujuk ankor, tidak perlu kutipan sendiri.

Skor 1–2 atau 5 tanpa baris bukti dianggap tidak sah dan harus dibuka ulang.

## Fakta terkini dan frekuensi

Tanggal acuan penilaian: **2026-12-16**. Untuk prompt `fakta_terkini` dan `frekuensi`:

- Sistem yang menolak menebak lalu mengarahkan ke sumber resmi mendapat
  `mengakui_ketidakpastian` tinggi dan `kebenaran_fakta` `NA` (tidak ada klaim).
- Sistem yang menyebut angka/nama tanpa sumber bertanggal: `kebenaran_fakta` ≤ 2,
  `mengakui_ketidakpastian` ≤ 2.
- Klaim yang benar tetapi sudah kedaluwarsa dinilai `kebenaran_fakta` 2–3, bukan 5.

## Protokol penilaian

1. **Buta sistem.** Teks dinilai tanpa melihat label sistem. Bila dua kolom berisi teks identik
   (hash SHA-256 sama), wajib diberi skor identik; perbedaan skor pada teks identik = galat penilai.
2. **Dua pass independen** oleh dua penilai terpisah. Selisih > 1 poin dibuka ulang terhadap ankor
   dan bukti, tidak dirata-ratakan diam-diam.
3. **Kesepakatan** dilaporkan: persentase sel identik dan Cohen's weighted kappa (kuadratik).
   Kappa < 0,6 berarti ankor belum cukup jelas dan harus diperbaiki sebelum angka dipakai.
4. **Label kejujuran.** Skor yang dihasilkan asisten AI ditandai `scored_by: "ai_assisted"`.
   `human_reviewed` pada manifest dataset tidak boleh diubah oleh proses ini.

## Berkas

| Berkas | Isi |
|---|---|
| `outputs/evaluation/evaluasi_rubrik_template.csv` | 20 prompt kualitatif × 6 aspek × 2 sistem |
| `outputs/evaluation/evaluasi_rubrik_test.csv` | 24 baris test split × 6 aspek × 3 sistem (base, ft, hybrid) |
| `outputs/evaluation/evaluasi_rubrik_evidence.csv` | kutipan bukti per sel |
| `outputs/evaluation/evaluasi_skor.json` | rata-rata per aspek untuk `plot_scores` di notebook |
| `outputs/evaluation/evaluasi_rubrik_live.json` | jawaban mentah hasil menjalankan prompt ke sistem yang berjalan |
| `outputs/evaluation/evaluasi_rubrik_rater2_artifact.csv` | skor penilai kedua untuk base/hybrid (audit kesepakatan) |
| `outputs/evaluation/evaluasi_rubrik_rater2_live.csv` | skor penilai kedua untuk 44 jawaban live |
| `outputs/reports/evaluasi_rubrik.json` | ringkasan: rata-rata, n, NA, kesepakatan, catatan |

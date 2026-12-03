# Dataset Mentah (Raw) 16.000 Baris

Tujuan: menyediakan data yang **sengaja kotor** agar tahapan *assessing* dan *cleaning* dapat
dikerjakan dan dibuktikan, bukan sekadar diklaim. Data bersih (`dataset_intent_laundry_10k.csv`)
tetap ada sebagai hasil akhir; file raw ini adalah titik awal.

Diperbarui: 2 Desember 2026 · Pembuat: skrip `src/generate_dataset.py`

## 1. Berkas

```
data/raw/dataset_intent_laundry_raw_16k.csv    16.000 baris, 1,6 MB
data/raw/raw_profile.json                      inventaris kecacatan hasil pengukuran
```

Regenerasi (deterministik, seed 20261014):

```bash
cd capstone-ds/project
python src/generate_dataset.py
```

## 2. Kolom

| Kolom | Isi | Catatan |
|---|---|---|
| `id` | `msg_000001` … `msg_016000` | Unik per baris; duplikat punya id berbeda, seperti hasil ekspor |
| `text` | Pesan pelanggan | Kotor: spasi liar, emoji, HTML, typo, huruf besar, baris baru |
| `intent` | Label | Sebagian kosong, salah kapital, ada spasi, atau salah tulis |
| `channel` | Kanal masuk | 8 variasi penulisan untuk hal yang sama |
| `created_at` | Waktu pesan | 4 format berbeda bercampur |
| `template_id` | Pola kalimat asal | Metadata sintetis; -1 untuk baris sampah. Dipakai untuk split berkelompok |

## 3. Inventaris Kecacatan (terukur, bukan perkiraan)

| Kecacatan | Jumlah baris | Penanganan yang diharapkan |
|---|---|---|
| Teks duplikat persis | 4.252 | `drop_duplicates` setelah normalisasi dasar |
| Duplikat setelah normalisasi (beda kapital/spasi) | 5.248 | Deduplikasi pada kolom ternormalisasi |
| Teks kosong atau < 5 karakter | 368 | Dibuang (bukan pesan bermakna) |
| Spasi di awal/akhir | 4.506 | `str.strip()` |
| Spasi ganda | 1.874 | `re.sub(r"\s+", " ", ...)` |
| Tab / newline / non-breaking space | 1.210 | Normalisasi whitespace + `unicodedata.normalize` |
| Zero-width character | 508 | Dibuang |
| Emoji | 1.645 | Dibuang untuk pelatihan; boleh disimpan di kolom terpisah |
| HTML entity / tag (`&amp;`, `<br>`) | 693 | Di-unescape lalu tag dibuang |
| Huruf besar semua | 721 | Case folding |
| Label kosong | 524 | Dibuang atau diisi setelah audit manual kecil |
| Label tidak kanonik (kapital, spasi, typo, prefix `label_`) | 2.346 | Mapping ke 8 label kanonik |
| Variasi string label | 72 | Dirapikan jadi 8 |
| Variasi penulisan kanal | 8 | Distandarkan |
| Format tanggal | 4 | Parsing ke datetime |

Angka di atas berasal dari `raw_profile.json` dan dihitung ulang setiap kali skrip dijalankan.

## 4. Hasil Pembersihan (terukur)

Hasil pipeline yang sudah dijalankan (`reports/logs/cleaning_log.json`):

```
16.000 baris mentah
-  368 teks < 5 karakter
-  413 label kosong / tidak dikenal
-4.654 duplikat persis
-  133 duplikat ternormalisasi
-    1 teks < 5 karakter setelah normalisasi
= 10.433 baris bersih, 8 kelas, rasio 1,016
```

Milestone yang dicatat di laporan: **16.000 → 15.634 (buang teks tak bermakna) → 15.221 (label
beres) → 10.561 (dedupe persis) → 10.433 (dedupe ternormalisasi) → split**.

## 5. Urutan Pembersihan yang Benar

1. Normalisasi representasi: unicode, hapus zero-width, unescape HTML, hapus tag, strip emoji.
2. Normalisasi whitespace: `strip`, spasi ganda, tab/newline jadi satu spasi.
3. Case folding: huruf kecil; simpan kolom `text_asli` bila ingin analisis gaya penulisan.
4. Buang baris tidak bermakna: kosong atau < 5 karakter.
5. Perbaiki label: mapping eksplisit ke 8 label kanonik, laporkan jumlah per kategori.
6. Deduplikasi: hitung duplikat persis dulu, lalu duplikat ternormalisasi, laporkan keduanya.
7. Audit label vs isi: ambil 20 baris acak per kelas, periksa manual, catat hasilnya.
8. Baru setelah bersih: split train/val/test **per template** untuk data sintetis, atau
   stratified split bila tidak memakai `template_id`.
9. Simpan dataset final + skrip cleaning; jangan menimpa file mentah.

## 6. Aturan

- Jangan melatih model pada file raw.
- Jangan melakukan split sebelum cleaning; itu kebocoran data.
- Jangan mengubah file raw secara manual; semua lewat skrip agar dapat direproduksi.
- Data tetap **sintetis**. Tidak boleh disebut data pelanggan atau data operasional UMKM.

## 7. Catatan untuk Laporan

Kalimat yang bisa dipakai:

> Data mentah berisi 16.000 baris dengan duplikasi, inkonsistensi penulisan, karakter tidak
> terlihat, entitas HTML, serta label yang belum seragam. Setelah normalisasi dan deduplikasi,
> tersisa kurang lebih 10.700 baris unik dan layak dianalisis. Tahapan assessing dan cleaning
> didokumentasikan pada notebook analisis beserta jumlah baris sebelum dan sesudah setiap
> langkah.

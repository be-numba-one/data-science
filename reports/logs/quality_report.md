# Laporan Pembersihan Data

Masukan: `data\raw\dataset_intent_laundry_raw_16k.csv` · keluaran: `dataset_clean.csv`

## 1. Jejak Langkah

| Langkah | Masuk | Keluar | Berkurang | Catatan |
|---|---|---|---|---|
| mulai: data mentah | 16,000 | 16,000 | 0 | sumber data/raw |
| buang teks < 5 karakter | 16,000 | 15,634 | 366 | teks kosong, tanda baca saja, atau tidak bermakna |
| perbaiki label ke 8 kanonik | 15,634 | 15,221 | 413 | label kosong / tidak dikenal dibuang |
| case folding | 15,221 | 15,221 | 0 | kolom text_original disimpan untuk audit |
| hapus duplikat persis | 15,221 | 10,565 | 4,656 | subset kolom text setelah pembersihan |
| hapus duplikat ternormalisasi | 10,565 | 10,434 | 131 | huruf, tanda baca, dan spasi diabaikan |
| buang teks < 5 karakter setelah normalisasi | 10,434 | 10,433 | 1 | sisa tanda baca atau potongan kata |
| parse tanggal dan kanal | 10,433 | 10,433 | 0 | 0 tanggal gagal diparse |

## 2. Distribusi Kelas Setelah Pembersihan

| Intent | Baris |
|---|---|
| `lokasi` | 1,316 |
| `komplain` | 1,306 |
| `sapaan_umum` | 1,305 |
| `layanan` | 1,304 |
| `harga` | 1,303 |
| `status_pesanan` | 1,303 |
| `pemesanan` | 1,301 |
| `jam_operasional` | 1,295 |

Rasio kelas terbesar/terkecil: **1.016**. Seimbang (di bawah 1,2) — tidak perlu resampling.

## 3. Catatan

- Tanggal gagal diparse: 0 baris (tetap disimpan, kolom tanggal dikosongkan).
- Kolom `text_original` disimpan agar pengecekan manual tetap bisa dilakukan.
- Pembersihan dilakukan sebelum split; split memakai `src/split.py`.
- Dataset tetap sintetis; tidak ada data pelanggan.

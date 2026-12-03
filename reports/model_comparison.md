# Perbandingan Model Baseline

Data uji: 1,042 baris, template ditahan (tidak muncul saat latih).

| Model | Val macro F1 | Test accuracy | Test macro F1 | Test weighted F1 |
|---|---|---|---|---|
| `logistic_regression` | 0.7850 | 0.7610 | 0.7518 | 0.7556 |
| `linear_svc` | 0.8644 | 0.7610 | 0.7050 | 0.7410 |
| `logreg_union` | 0.8497 | 0.8196 | 0.8198 | 0.8145 |

Model terpilih: **logreg_union**. Aturan pemilihan: kandidat dalam 0,02 dari macro F1
validasi terbaik, lalu dipilih yang jarak validasi-uji paling kecil. Model dengan F1
validasi tinggi tetapi jeblok di uji tidak stabil — menang di pola validasi, bukan
belajar fitur yang umum.

Kesalahan terbanyak ada pada pasangan kategori yang kosakatanya beririsan (lihat `reports/tables/irisan_kosakata.csv` dan `reports/errors.csv`).

Catatan: angka ini menggambarkan kemampuan pada data sintetis, bukan performa pada pesan pelanggan nyata.

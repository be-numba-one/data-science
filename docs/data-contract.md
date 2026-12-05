# Kontrak Data Tim Data Science

Tujuan: mencegah dua orang mengolah angka yang sama dengan hasil berbeda. Semua anggota DS
memakai file dan definisi di bawah ini. Kalau butuh kolom baru, minta lewat pemilik data, bukan
menghitung ulang sendiri.

## 1. Pembagian Peran

| Peran | Pemilik | Tanggung jawab |
|---|---|---|
| Pemilik data | Daniel Julian Caesar | data mentah, pembersihan, split, kamus data, knowledge base, angka acuan |
| Analis pendamping | M. Farrell Rabbani | analisis turunan di spreadsheet: pivot, ringkasan per kategori, visual pendukung |
| Konsumen data | tim Next-Gen AI Engineer | memakai split + knowledge base untuk model dan RAG |

Aturan: satu angka satu sumber. Farrell mengambil angka dari file di §2, tidak menghitung ulang
dari data mentah dengan cara berbeda.

## 2. File Resmi

| File | Isi | Dipakai untuk |
|---|---|---|
| `data/raw/dataset_intent_laundry_raw_16k.csv` | data mentah 16.000 baris, kotor | bukti tahap assessing/cleaning |
| `data/processed/dataset_clean.csv` | 10.433 baris bersih, 8 kelas | analisis utama, pivot, EDA |
| `data/splits/{train,val,test}.csv` | split 8.336 / 1.055 / 1.042 | pelatihan dan evaluasi model |
| `knowledge_base/kb.json` | fakta layanan untuk chatbot | jawaban RAG |
| `data/processed/dataset_orders.csv` | 587 pesanan sintetis; jumlah Oktober mengikuti PIC | dashboard dan indikator bisnis |
| `data/reference/primary_aggregates_2026_10.json` | agregat transaksi PIC tanpa identitas | angka acuan dashboard |
| `dashboard/app.py` | dashboard Streamlit dua tab | demo dan integrasi web |
| `reports/logs/assessing_summary.json` | angka kualitas data mentah | bagian assessing di laporan |
| `reports/logs/cleaning_log.json` | jejak baris per langkah cleaning | bagian cleaning di laporan |
| `reports/logs/eda_summary.json` | statistik EDA | grafik dan narasi analisis |
| `reports/metrics.json` | validasi tiga baseline dan skor uji historis model terpilih | bagian evaluasi model |

## 3. Skema Kolom `dataset_clean.csv`

| Kolom | Tipe | Nilai yang sah |
|---|---|---|
| `id` | string | `msg_000001` … `msg_016000` |
| `text` | string | teks bersih, huruf kecil, tanpa emoji/HTML |
| `text_original` | string | teks sebelum dibersihkan |
| `intent` | string | `pemesanan`, `status_pesanan`, `harga`, `layanan`, `jam_operasional`, `lokasi`, `komplain`, `sapaan_umum` |
| `template_id` | integer | 0–35 per kelas, atau -1 |
| `channel` | string | `wa`, `whatsapp`, `wa business`, `chat`, `tidak diketahui` |
| `created_at` | datetime | ISO; kosong bila tanggal rusak di data mentah |

## 4. Angka Acuan (jangan dibuat versi lain)

| Metrik | Nilai resmi |
|---|---|
| Baris mentah | 16.000 |
| Duplikat persis mentah | 4.250 |
| Baris bersih | 10.433 |
| Kelas | 8, rentang 1.295–1.316, rasio 1,016 |
| Split | train 8.336 / val 1.055 / test 1.042 |
| Irisan pasangan intent+template atau teks persis lintas split | 0 |
| Baseline terpilih | Linear SVC, macro F1 validasi 0,8644 (`reports/metrics.json`) |

## 5. Cara Farrell Mengambil Data

1. Buka `data/processed/dataset_clean.csv` dengan Google Sheets (File → Import → Upload) atau
   Excel. Pemisah koma, encoding UTF-8.
2. Untuk pivot per kategori: kolom `intent` sebagai baris, `COUNT` sebagai nilai.
3. Untuk analisis panjang pesan: tambahkan kolom bantu `jumlah_kata` = jumlah kata pada `text`.
   Kalau memakai cara hitung berbeda dari skrip, tulis metodenya di sheet.
4. Simpan spreadsheet di folder Drive tim dengan nama `A26-CS199 - Analisis DS - <tanggal>`.
5. Jangan mengubah file CSV asli. Kalau perlu koreksi data, ajukan ke pemilik data.

## 6. Yang Tidak Boleh

1. Menyebut data ini data pelanggan atau data operasional Cinta Laundry.
2. Memakai angka berbeda dari §4 tanpa menyebut sumber dan alasan.
3. Menghitung ulang duplikat/pembersihan dengan definisi sendiri lalu menuliskannya di laporan.
4. Membagikan file `.xlsx` dari PIC (berisi nama dan nomor HP) ke siapa pun, termasuk di Drive tim.

## 7. Contoh Pemakaian (untuk tim lain)

```python
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import f1_score

base = "data/splits"
train, val, test = (pd.read_csv(f"{base}/{s}.csv") for s in ("train", "val", "test"))

model = Pipeline([("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2)),
                  ("clf", LinearSVC())])
model.fit(train["text"], train["intent"])
pred = model.predict(test["text"])
print("macro F1:", round(f1_score(test["intent"], pred, average="macro"), 4))
```

Knowledge base: baca `knowledge_base/kb.json`. Jangan dipakai sebelum
`python knowledge_base/validate_kb.py` melaporkan kelengkapan 100%.

## 8. Kontrak untuk Tim Gen AI

- Pakai split yang sudah ada; jangan split ulang per baris.
- Label sah hanya 8 pada §3. Tambah kelas berarti minta regenerasi data.
- Metric pembanding: macro F1 dan per-kelas, pada `test.csv` yang pola kalimatnya ditahan.
- Isi knowledge base hanya dari `kb.json` yang sudah terisi PIC. Jangan mengarang harga,
  jam, atau kebijakan.
- Format API yang disepakati: `POST /predict-intent` → `{"text": "..."}` →
  `{"intent": "...", "confidence": 0.0}`.

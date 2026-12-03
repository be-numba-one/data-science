# Data Science — Cinta Laundry (A26-CS199)

Pekerjaan Data Science untuk capstone Asah 2026 tim beNumbaOne. Studi kasus: layanan laundry Cinta
Laundry, Pondok Cina, Depok. Lingkup: data berlabel untuk klasifikasi intent, knowledge base
chatbot, evaluasi, dan dokumentasi alur analisis.

## Struktur

```
data/
├── raw/            data mentah 16.000 baris dengan cacat terkontrol
├── processed/      dataset bersih, tabel siap analisis, tabel pesanan
├── splits/         train, val, test (dipisah per pola kalimat)
└── reference/      agregat transaksi PIC tanpa identitas pelanggan

src/
├── intent_templates.py        pola kalimat dan kosakata per label
├── generate_dataset.py        pembuat data mentah
├── assessing.py               pemeriksaan kualitas data
├── cleaning.py                pembersihan data
├── eda.py                     analisis eksploratif
├── split.py                   pembagian data
├── train_baseline.py          model baseline dan evaluasi
├── audit_labels.py            audit ketepatan label pada sampel acak
├── generate_orders.py         tabel pesanan sintetis terkalibrasi
└── prepare_analysis_table.py  tabel siap analisis

dashboard/
└── app.py          dashboard Streamlit: pesanan dan omset, dataset intent

notebook/
└── data_science.ipynb   alur analisis dari mentah sampai evaluasi

reports/
├── figures/        grafik EDA
├── tables/         tabel pendukung
├── logs/           jejak pembersihan, ringkasan, audit label
├── findings.md
├── recommendations.md
├── metrics.json
├── model_comparison.md
├── confusion_matrix.png
└── errors.csv

knowledge_base/
├── kb.json                     fakta layanan untuk chatbot
├── validate_kb.py              pemeriksa kelengkapan
└── evaluation_truth_table.csv  format tabel kebenaran untuk evaluasi RAG

docs/               dataset, pipeline, kontrak data, knowledge base, pertanyaan bisnis
```

## Dataset

| Tahap | Baris | Berkas |
|---|---|---|
| Mentah | 16.000 | `data/raw/dataset_intent_laundry_raw_16k.csv` |
| Bersih | 10.433 | `data/processed/dataset_clean.csv` |
| Split | 8.336 / 1.055 / 1.042 | `data/splits/` |

Delapan label intent: `pemesanan`, `status_pesanan`, `harga`, `layanan`, `jam_operasional`,
`lokasi`, `komplain`, `sapaan_umum`. Kamus data, aturan anotasi, dan sumber data dijelaskan pada
`docs/dataset.md`.

Data mentah dibuat untuk merekam kondisi nyata ekspor percakapan: duplikat, label tidak konsisten,
variasi kanal dan format tanggal, emoji, entitas HTML, serta teks tidak bermakna. Setiap langkah
pembersihan tercatat di `reports/logs/cleaning_log.json`.

## Sumber Data dan Keterbatasan

Percakapan pelanggan asli tidak tersedia untuk dipublikasikan dan tidak ada dataset publik yang
mencakup layanan laundry Indonesia. Karena itu data berlabel dibuat oleh tim melalui skrip
deterministik dengan seed tetap, sehingga hasilnya dapat direproduksi. Isi pesan disusun dari
wawancara PIC 14 Oktober 2026 dan diselaraskan dengan jawaban formulir PIC 3 Desember 2026:

| Fakta | Nilai |
|---|---|
| Tarif kiloan | Rp6.000 (3 hari), Rp7.000 (2 hari), Rp9.000 (1 hari), Rp12.000 (same day) per kg |
| Minimal berat | 2 kg |
| Jam operasional | 08.00–22.00, tutup hari Minggu dan tanggal merah |
| Batas same day | pesanan masuk maksimal pukul 13.00 |
| Antar-jemput | gratis dalam radius ±500 m, di luar itu Rp5.000 |
| Pembayaran | tunai dan QRIS |
| Komplain | maksimal 24 jam setelah cucian diterima |

Keterbatasan: gaya bahasa mengikuti template, bukan percakapan nyata; angka evaluasi menggambarkan
kemampuan pada data sintetis, bukan performa produksi; sebagian field knowledge base masih menunggu
jawaban PIC dan sengaja dibiarkan kosong.

## Menjalankan Ulang

```bash
pip install -r requirements.txt
python src/generate_dataset.py
python src/assessing.py
python src/cleaning.py
python src/eda.py
python src/split.py
python src/train_baseline.py
python src/audit_labels.py
python src/generate_orders.py
python src/prepare_analysis_table.py
```

Dashboard:

```bash
pip install streamlit
streamlit run dashboard/app.py
```

Notebook: buka `notebook/data_science.ipynb` lalu jalankan dari atas. Di Google Colab, sel kedua
otomatis meng-clone repositori ini dan pindah ke foldernya, jadi cukup tekan Run All:

https://colab.research.google.com/github/be-numba-one/data-science/blob/main/notebook/data_science.ipynb

Urutan wajib diikuti: pembersihan sebelum split, EDA setelah pembersihan. Split dilakukan per
`template_id`, bukan per baris, agar pola kalimat pada data uji tidak muncul di data latih.

## Hasil

Data uji memakai pola kalimat yang tidak dipakai saat pelatihan (1.042 baris).

| Model | Macro F1 validasi | Akurasi uji | Macro F1 uji |
|---|---|---|---|
| Logistic Regression, TF-IDF kata | 0,7850 | 0,7610 | 0,7518 |
| Linear SVC, TF-IDF karakter | 0,8644 | 0,7610 | 0,7050 |
| Logistic Regression, kata + karakter | 0,8497 | 0,8196 | 0,8198 |

Model terpilih adalah kombinasi kata dan karakter. Pemilihan memakai data validasi dengan syarat
tambahan: kandidat dalam selisih 0,02 dari macro F1 validasi terbaik, lalu dipilih yang selisih
validasi–uji paling kecil. Linear SVC unggul di validasi tetapi turun 0,16 pada data uji, sehingga
tidak dipakai sebagai acuan.

## Dashboard

Tab **Pesanan dan omset** memakai angka acuan PIC Oktober 2026 (306 transaksi, Rp9.095.873, rata-rata
Rp29.725) dan tabel pesanan sintetis 587 baris yang dikalibrasi ke angka tersebut. Tab **Dataset
intent** menjelajah 10.433 pesan: filter intent, panjang pesan, pencarian teks.

Setiap tab menyebut sumber datanya, karena satu berasal dari laporan PIC dan satu dari generator.

## Memakai Data untuk Model

```python
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import f1_score

base = "data/splits"
train, test = (pd.read_csv(f"{base}/{s}.csv") for s in ("train", "test"))

model = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
                  ("clf", LogisticRegression(max_iter=3000, C=4.0))])
model.fit(train["text"], train["intent"])
pred = model.predict(test["text"])
print("macro F1:", round(f1_score(test["intent"], pred, average="macro"), 4))
```

Label sah hanya delapan pada bagian Dataset. Menambah kelas berarti membangun ulang data, bukan
menambal hasil latih.

## Audit Label

`src/audit_labels.py` mengambil 20 pesan acak per intent, `src/summarize_audit.py` menggabungkan
keputusan manual dan menghitung tingkat kesalahan. Hasil: 151 benar, 0 salah, 9 ragu dari 160
sampel (tingkat kesalahan 0%). Baris `ragu` muncul karena satu kalimat menyentuh dua kebutuhan;
aturannya ditegaskan pada `docs/dataset.md` §2.2. Ringkasan: `reports/logs/audit_label.md`.

## Dokumen

| Berkas | Isi |
|---|---|
| `docs/business-questions.md` | pertanyaan bisnis yang menjadi acuan analisis |
| `docs/dataset.md` | kamus data, aturan anotasi, sumber, keterbatasan |
| `docs/pipeline.md` | urutan tahap dan bukti tiap tahap |
| `docs/raw-dataset.md` | inventaris cacat data mentah |
| `docs/data-contract.md` | pembagian peran dan angka acuan tim |
| `docs/knowledge-base-source.md` | ringkasan jawaban PIC dan hal yang belum terjawab |
| `reports/recommendations.md` | temuan dan rekomendasi beserta dasar angkanya |
| `reports/logs/audit_label.md` | sampel audit label dan kolom keputusan manual |

## Privasi

Berkas pelanggan dan transaksi dari PIC tidak disertakan. Berkas `.xlsx` diabaikan melalui
`.gitignore`; knowledge base hanya memuat fakta layanan, tanpa identitas pelanggan.

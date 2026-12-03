# Urutan Tahapan Data Science

Dokumen ini menjelaskan alur pengerjaan dan letak bukti setiap tahap. Urutannya mengikuti materi
yang ditempuh tim: Analisis Data untuk Pemula, Membangun Proyek Machine Learning, Proyek Analisis
Data, dan Matematika untuk Data Science. Data mentah diproses lebih dulu, baru dianalisis, baru
dimodelkan.

## 1. Peta Materi ke Tahap

| Materi | Inti | Tahap di repositori |
|---|---|---|
| Analisis Data untuk Pemula | Menentukan masalah, mengumpulkan data, menilai kualitas, membersihkan, visualisasi sederhana | `data/raw` → `src/assessing.py` → `src/cleaning.py` |
| Membangun Proyek Machine Learning | EDA, pra-pemrosesan, split, klasifikasi, evaluasi | `src/eda.py` → `src/split.py` → `src/train_baseline.py` |
| Proyek Analisis Data | Notebook naratif dan dashboard | menyusul |
| Matematika untuk Data Science | Distribusi, statistik, evaluasi berbasis probabilitas | `reports/findings.md`, `reports/metrics.json` |

## 2. Letak Berkas

| Bagian | Isi |
|---|---|
| `data/raw/` | data mentah 16.000 baris |
| `data/processed/` | dataset bersih dan tabel siap analisis |
| `data/splits/` | train, val, test |
| `reports/figures/`, `reports/tables/` | grafik dan tabel EDA |
| `reports/logs/` | jejak pembersihan, ringkasan assessing, EDA, dan split |
| `knowledge_base/` | fakta layanan untuk chatbot dan validatornya |

## 3. Urutan Menjalankan

```bash
python src/generate_dataset.py        # data mentah
python src/assessing.py               # laporan kualitas, data tidak diubah
python src/cleaning.py                # dataset bersih + log langkah
python src/eda.py                     # grafik, tabel, temuan
python src/split.py                   # train/val/test + verifikasi kebocoran
python src/train_baseline.py          # perbandingan model + confusion matrix
python src/prepare_analysis_table.py  # tabel siap analisis
python src/audit_labels.py            # audit sampel label
python src/generate_orders.py         # tabel pesanan terkalibrasi
```

Urutan tidak boleh ditukar. Membersihkan setelah split, atau EDA sebelum pembersihan, membuat angka
pada laporan tidak sah.

## 4. Angka per Tahap

| Tahap | Baris | Catatan |
|---|---|---|
| Data mentah | 16.000 | duplikat, emoji, entitas HTML, label tidak seragam |
| Dataset bersih | 10.433 | duplikat dan teks tidak bermakna dibuang |
| Split | 8.336 / 1.055 / 1.042 | per pola kalimat, tanpa kebocoran |
| Evaluasi | 1.042 baris uji | macro F1 dilaporkan per model |

Angka terukur ada di `reports/logs/cleaning_log.json`, `reports/logs/split_summary.json`, dan
`reports/metrics.json`.

## 5. Bukti untuk Penilaian

| Yang diminta rubrik | Berkas |
|---|---|
| Pertanyaan bisnis | `docs/business-questions.md` |
| Assessing data | `reports/logs/assessing_report.md`, `reports/logs/assessing_summary.json` |
| Pembersihan disertai penjelasan | `reports/logs/quality_report.md`, `reports/logs/cleaning_log.json` |
| Analisis dan visualisasi | `reports/findings.md`, `reports/figures/` |
| Pencegahan kebocoran data | `reports/logs/split_report.md`, `reports/logs/split_summary.json` |
| Perbandingan model dan metrik | `reports/model_comparison.md`, `reports/metrics.json`, `reports/confusion_matrix.png` |
| Dashboard dan indikator bisnis | `dashboard/app.py`, `reports/recommendations.md` |
| Audit ketepatan label | `reports/logs/audit_label.md` |
| Data untuk tim lain | `data/splits/`, `docs/data-contract.md`, `knowledge_base/` |

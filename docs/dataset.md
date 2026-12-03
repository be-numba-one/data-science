# Dataset Intent Chatbot Cinta Laundry — Dokumentasi

Tim A26-CS199 (beNumbaOne) · Program Asah 2026 (Dicoding × GoTo)
Pemilik dokumen: Data Science Specialist (Daniel Julian Caesar)
Diperbarui: 2 Desember 2026 · Cakupan AI: **opsi B — Intent Classification + RAG**

---

## 0. Struktur Folder

```
lihat bagian Struktur pada README.md
```

Alur tahapan di `` dijelaskan di `STAGES.md`. Data mentah 16.000 baris adalah titik
awal; semua angka di dokumen ini dihasilkan dari pipeline tersebut, bukan dari file lama.

## 1. Ringkasan

| Tahap | Baris | Berkas |
|---|---|---|
| Data mentah (`data/raw`) | 16.000 | `dataset_intent_laundry_raw_16k.csv` |
| Setelah cleaning (`data/processed`) | 10.433 | `dataset_clean.csv` |
| Split (`data`) | 8.336 / 1.055 / 1.042 | `splits/train|val|test.csv` |

| Properti dataset bersih | Nilai |
|---|---|
| Kelas | 8 (kanonik) |
| Baris per kelas | 1.295 – 1.316 (rasio 1,016) |
| Panjang teks | min 5, rata-rata 48,9, maks 95 karakter |
| Kosakata unik (setelah stopword) | 750 kata |
| Duplikat setelah cleaning | 0 |
| Bahasa | Indonesia informal (WhatsApp) |
| Asal | sintetis, dibuat tim |

### 1.2 Keselarasan dengan Data PIC (versi 1.1)

Sejak 3 Desember 2026 dataset diselaraskan dengan jawaban PIC di `Response_CintaLaundry.xlsx`, supaya
pesan pelanggan menyebut layanan dan tarif yang benar-benar berlaku, bukan angka karangan:

| Fakta | Nilai yang dipakai di dataset |
|---|---|
| Layanan | cuci setrika, cuci lipat, setrika saja, satuan, kiloan, same day |
| Tarif kiloan | 3 hari Rp6.000 · 2 hari Rp7.000 · 1 hari Rp9.000 · same day Rp12.000 per kg |
| Minimal berat | 2 kg |
| Jam | buka 08.00–22.00; tutup hari Minggu dan tanggal merah |
| Batas same day | order maksimal pukul 13.00 |
| Antar-jemput | gratis radius ±500 m; di luar itu ongkir Rp5.000 |
| Pembayaran | cash dan QRIS |
| Komplain | maksimal 24 jam setelah cucian diterima |
| Alamat | Jl. H. M. Tohir 002/001, seberang Wisma Agung Tohir |

Aturan yang dijaga generator: durasi dan tarif tidak dipasangkan sembarangan (tidak ada "2 hari
Rp6.000"), dan minimal 2 kg hanya melekat pada layanan kiloan. Label intent tetap 8; yang berubah
hanya isi kalimat, bukan taksonomi.

### 1.1 Kamus Data

`data/processed/dataset_clean.csv`

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | string | `msg_000001` … unik per baris mentah |
| `text` | string | Teks bersih, huruf kecil, tanpa emoji/HTML, spasi tunggal |
| `text_original` | string | Teks sebelum dibersihkan, untuk audit manual |
| `intent` | string | Satu dari 8 label kanonik |
| `template_id` | integer | Pola kalimat asal (metadata sintetis), dipakai untuk split berkelompok |
| `channel` | string | Kanal masuk, sudah dinormalkan |
| `created_at` | datetime | Tanggal pesan; baris dengan tanggal rusak dikosongkan |

`data/raw/dataset_intent_laundry_raw_16k.csv` memakai kolom yang sama ditambah `text`
yang masih kotor. Profil kecacatannya ada di `data/raw/raw_profile.json`.

### 1.2 Berkas Penting

```
data/raw/                     data mentah + profil kecacatan
docs/                pertanyaan bisnis, definisi, batasan
reports/logs/               skrip + laporan assessing
reports/logs/                skrip + dataset bersih + cleaning_log + mapping label
reports/                     skrip + figures/ + tables/ + eda_findings.md
data/           skrip split + splits/ + split_report.md
reports/                baseline + metrics.json + confusion_matrix.png
src/                    generator data mentah + agregat dari xlsx PIC
```

## 2. Taksonomi Intent

| Intent | Definisi | Ciri permukaan |
|---|---|---|
| `pemesanan` | Membuat/menjadwalkan pesanan, penjemputan, cara pesan, metode bayar | mau pesan, order, jemput, pickup, bayar pakai |
| `status_pesanan` | Menanyakan posisi/progres pesanan | status, progres, nota, atas nama, selesai belum |
| `harga` | Tarif, pricelist, diskon, promo | berapa, harga, tarif, biaya, diskon |
| `layanan` | Jenis layanan, kemampuan menerima item, durasi, permintaan khusus | bisa cuci, melayani, berapa lama, parfum |
| `jam_operasional` | Jam buka/tutup, hari libur, batas same day | buka jam, tutup jam, tanggal merah, cut off |
| `lokasi` | Alamat outlet, shareloc, patokan, jangkauan kurir | alamat, lokasi, dimana, maps, jangkauan |
| `komplain` | Keluhan atas hasil/layanan yang diterima | noda, bau, kusut, telat, ketuker, hilang |
| `sapaan_umum` | Sapaan, pembuka, terima kasih, konfirmasi nomor | halo, pagi, permisi, makasih, admin aktif |

### 2.1 Aturan keputusan kasus beririsan

1. Metode pembayaran → `pemesanan`.
2. Batas waktu same day → `jam_operasional`; permintaan memesan same day → `pemesanan`.
3. Alamat/shareloc/jangkauan → `lokasi`.
4. Nama item + harga → `harga`; item + kemampuan/durasi → `layanan`.
5. Keterlambatan sebagai keluhan → `komplain`; menanyakan posisi → `status_pesanan`.
6. Terima kasih tetap `sapaan_umum`.
7. Satu pesan dua maksud → label maksud utama.

### 2.2 Format nomor nota

Mengikuti format transaksi PIC: `CIN` + 11 digit (14 karakter), contoh `CIN26091603137`.

### 2.2 Aturan Batas Antar Kelas

Hasil audit 160 baris menunjukkan sembilan kalimat yang menyentuh dua kebutuhan sekaligus. Aturan
berikut dipakai agar anotasi konsisten:

| Pasangan | Aturan |
|---|---|
| harga vs pemesanan | Pertanyaan tarif, biaya tambahan, atau admin fee masuk `harga`; pertanyaan cara pesan, syarat order, atau metode bayar masuk `pemesanan` |
| jam_operasional vs pemesanan | Pertanyaan jam buka, jam tutup, hari libur, batas order same day masuk `jam_operasional`; permintaan penjemputan pada jam tertentu masuk `pemesanan` |
| komplain vs status_pesanan | Keluhan atas hasil kerja atau keterlambatan masuk `komplain`; pertanyaan posisi pesanan tanpa keluhan masuk `status_pesanan` |
| lokasi vs harga | Pertanyaan alamat, patokan, jangkauan masuk `lokasi`; pertanyaan tarif ongkir masuk `harga` |
| sapaan_umum vs lokasi | Sapaan, terima kasih, dan konfirmasi identitas nomor masuk `sapaan_umum`; konfirmasi alamat masuk `lokasi` |

Aturan ini juga dipakai saat meninjau baris bertanda `ragu` pada `reports/logs/audit_label.md`.

## 3. Metode Pembuatan Data Mentah

1. Data mentah dibangkitkan skrip `src/generate_dataset.py` dari 273 pola kalimat yang
   disusun berdasarkan wawancara PIC 14 Oktober 2026 dan materi bisnis 2 November 2026 (hanya
   format nomor transaksi dan rentang nominal; data pribadi tidak dipakai).
2. Kecacatan ditanam sengaja: duplikat, kapitalisasi tidak konsisten, spasi liar, emoji,
   entitas HTML, zero-width, typo, 4 format tanggal, 8 penulisan kanal, label tidak seragam.
3. Inilah titik awal pipeline. Tidak ada dataset bersih yang "diberikan"; kebersihan dihasilkan
   oleh tahap `02_assessing` dan `data/processed`.

Regenerasi seluruh pipeline:

```bash
cd capstone-ds/project
python src/generate_dataset.py
python reports/logs/assessing.py
python reports/logs/clean_dataset.py
python reports/eda.py
python data/split_dataset.py
python reports/train_baseline.py
```

## 4. Pemisahan Data

Split **per template**, bukan per baris: semua baris dari satu pola kalimat hanya ada di satu
split. Verifikasi otomatis di `data/split_dataset.py` menolak proses bila ada
template atau teks identik yang muncul di dua split.

| Split | Baris | Rasio |
|---|---|---|
| train | 8.336 | 79,9% |
| val | 1.055 | 10,0% |
| test | 1.042 | 9,8% |

Hasil verifikasi: 0 template beririsan, 0 teks identik lintas split.

## 5. Hasil Pemodelan Baseline

Dua model dibandingkan pada data uji yang template-nya ditahan
(`reports/model_comparison.md`, `metrics.json`):

| Model | Val macro F1 | Test accuracy | Test macro F1 |
|---|---|---|---|
| Logistic Regression (TF-IDF kata 1–2 gram) | 0.7850 | 0.7610 | 0.7518 |
| Linear SVC (TF-IDF karakter 3–5 gram) | 0.8644 | 0.7610 | 0.7050 |
| Logistic Regression (TF-IDF kata + karakter) | 0.8497 | 0.8196 | 0.8198 |

Model terpilih: Linear SVC karakter. Performa per kelas pada data uji: `harga` 1.00, `layanan`
0.89, `jam_operasional` 0.80, `status_pesanan` 0.80, `komplain` 0.79, `lokasi` 0.78,
`pemesanan` 0.67, `sapaan_umum` 0.41 (F1).

Kesalahan dominan: `sapaan_umum → status_pesanan` (47), `lokasi → pemesanan` (42),
`layanan → jam_operasional` (40), `komplain → status_pesanan` (35). Semua pasangan ini memiliki
kosakata beririsan (lihat `reports/tables/irisan_kosakata.csv`).

Catatan penting: angka ini lebih rendah daripada uji cepat pada data sintetis yang belum
melewati pipeline raw → cleaning, karena data mentah membawa typo dan variasi penulisan yang
memang merusak kata kunci. Ini justru bukti bahwa tahap cleaning dan pemilihan fitur punya
dampak nyata. Model final tetap milik Next-Gen AI Engineer; baseline ini pembanding.

## 6. Keterbatasan

1. Data sintetis, bukan riwayat WhatsApp nyata; tidak ada data pelanggan.
2. Struktur kalimat terbatas pada 273 pola.
3. Split per template membuat data uji lebih sulit — skor lebih rendah tetapi lebih jujur.
4. Belum ada kelas pembatalan, ubah alamat, atau penawaran kerja sama.
5. Tanpa harga sebagai fakta; semua baris bertanya, tidak menyatakan tarif.
6. Validasi akhir butuh 50–100 pesan nyata dari PIC.

## 7. Rencana Tindak Lanjut

| Tahap | Kegiatan | Keluaran |
|---|---|---|
| Notebook | Menyatukan tahapan menjadi `notebook.ipynb` bernarasi | Artefak utama submission |
| Dashboard | Streamlit: kualitas klasifikasi + pola pertanyaan | `07_dashboard/` |
| Data bisnis | Dataset pesanan sintetis (tanggal, layanan, berat, harga, status) | Dashboard indikator bisnis + latihan SQL |
| Matematika DS | Statistik deskriptif dan uji proporsi untuk memperkuat analisis | Bagian pada notebook |
| Validasi | Holdout 50–100 pesan nyata (izin PIC) | Laporan generalisasi |

## 8. Kesesuaian dengan Rubrik

| Indikator | Bukti |
|---|---|
| Pemenuhan teknis (40%) | Pipeline 6 tahap, split anti-bocor, dua model dibandingkan, metrik terdokumentasi |
| Ide dan inovasi (20%) | Data sintetis berlabel dengan aturan anotasi dan pipeline reproducible |
| Dokumentasi (20%) | Dokumen ini + STAGES.md + laporan per tahap + kamus data |
| Desain dan kemudahan (10%) | CSV siap pakai, skrip satu perintah per tahap |
| Penyelesaian (10%) | Semua tahap berjalan dan terverifikasi, keterbatasan dinyatakan |

## 9. Sumber Data, Sitasi, dan Pernyataan Penggunaan

### 9.1 Pernyataan untuk README / Project Brief

> **Sumber data.** Dataset intent chatbot merupakan data sintetis yang dibuat sendiri oleh tim
> (Daniel Julian Caesar, Data Science Specialist) untuk Capstone A26-CS199. Data mentah
> 16.000 baris dibangkitkan oleh `src/generate_dataset.py` dari 273 pola
> kalimat yang disusun berdasarkan wawancara PIC Cinta Laundry 14 Oktober 2026 dan data usaha
> yang dikirim PIC 2 November 2026 (hanya format nomor transaksi dan rentang nominal; data
> pribadi pelanggan tidak dipakai). Data mentah kemudian melalui tahap assessing, cleaning,
> EDA, pemisahan data per pola, dan pemodelan baseline, menghasilkan 10.433 baris bersih.
> Seed `20261014` membuat seluruh proses dapat direproduksi. Data **bukan** data operasional
> nyata UMKM dan tidak memuat data pelanggan. Keterbatasan dijelaskan pada §6.

### 9.2 Rantai sumber

| Sumber | Jenis | Dipakai untuk | Status |
|---|---|---|---|
| Wawancara PIC, 14 Okt 2026 | Data primer | Taksonomi, kosakata, jam, alur | Dokumen internal tim |
| Laporan omset + daftar pelanggan (xlsx PIC, 2 Nov 2026) | Data primer | Format nomor transaksi, rentang nominal. Hanya agregat (`data_primary_aggregates.json`) | Izin lisan PIC; tidak dipublikasikan |
| `(tidak disertakan)` (tim Next-Gen AI Engineer) | Data sintetis internal | Referensi gaya bahasa. Bukan sumber fakta, bukan data latih | Dibuat dengan bantuan model AI oleh anggota tim; tidak diklaim karya tim DS |
| Skrip generator tim DS (`src/generate_dataset.py`) | Data sintetis primer | Seluruh data mentah dan turunannya | Karya tim; repositori privat |
| (opsional) Kaggle: Indonesian Customer Service Intent Classification | Data publik | Rencana uji eksternal | MIT; James Gunawan |
| (opsional) HF: `AmazonScience/massive` config `id` | Data publik | Pretraining/pembanding embedding | CC BY 4.0; FitzGerald et al., 2022 |

### 9.3 Alat bantu pengembangan

Kode dan dokumen disusun dengan bantuan asisten coding berbasis AI, lalu dijalankan, diperiksa,
dan divalidasi anggota tim. Keputusan desain (taksonomi, isi template, aturan label, kriteria
validasi) ditentukan tim. Seluruh hasil dapat direproduksi dengan perintah pada §3.

### 9.4 Yang harus dihindari

1. Menyebut data ini data pesanan atau data pelanggan Cinta Laundry.
2. Menghapus kata "sintetis" pada README, notebook, atau slide.
3. Memakai data publik tanpa sitasi dan lisensi.
4. Menyertakan kredensial, nomor telepon, atau identitas nyata pelanggan.
5. Meng-commit dua file `.xlsx` dari PIC ke GitHub dalam bentuk apa pun.

---

Kontak PIC UMKM: Nafis (6281313127892) · Tim: beNumbaOne · ID Capstone: A26-CS199

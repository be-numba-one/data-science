# Temuan dan Rekomendasi

Fakta layanan berasal dari form PIC 3 Desember 2026. Angka `dataset_orders.csv` adalah simulasi; hanya jumlah baris Oktober yang mengikuti laporan PIC.

## 1. Ringkasan Angka

| Ukuran | Nilai | Sumber |
|---|---|---|
| Transaksi acuan Oktober 2026 | 306 transaksi, Rp9.095.873 | laporan PIC |
| Rata-rata transaksi acuan | Rp29.725 | laporan PIC |
| Pesanan sintetis (Okt–Nov 2026) | 587 baris | `dataset_orders.csv` |
| Median nilai pesanan | Rp35.000 | simulasi |
| Pesanan kena ongkir | 40,2% | simulasi |
| Pembayaran | tunai 53,2%, QRIS 46,8% | simulasi |
| Pesan sintetis tanpa tanda tanya | 87% | EDA |
| Panjang pesan | pesanan 10,5 kata, status 10,2 kata, sapaan 6,8 kata | EDA |
| Linear SVC | macro F1 validasi 0,8644; uji lama 0,7050 | `metrics.json` |

## 2. Rekomendasi

### R1. Validasi minimal 2 kg dan batas same day 13.00 sebelum pesanan dibuat

Basis: minimal 2 kg untuk kiloan; batas order same day pukul 13.00 pada hari operasional. Same day mencakup 15 dari 587 pesanan simulasi (2,6%), bukan pangsa penjualan nyata.

Tindakan: tolak berat di bawah 2 kg untuk kiloan. Nonaktifkan same day setelah 13.00, hari Minggu, dan tanggal merah. Tawarkan layanan 1 hari (Rp9.000/kg) bila tersedia.

### R2. Tampilkan radius gratis dan konfirmasi ongkir di luar radius

Form PIC menyebut gratis sekitar 500 m; di luar itu Rp5.000 dan bisa menyesuaikan jarak.
Tampilkan ketentuan tersebut dan minta konfirmasi admin sebelum menetapkan tarif di luar radius.

### R3. Uji klarifikasi untuk intent harga dan layanan

Irisan kosakata terbesar pada data sintetis adalah `layanan~harga` (Jaccard 0,412). Gunakan pasangan ini untuk uji klarifikasi, bukan untuk menyimpulkan topik terpopuler.
Jawab hanya tarif dan layanan yang sudah dikonfirmasi di `knowledge_base/kb.json`.

### R4. Wajibkan konfirmasi pakaian berwarna sebelum pesanan dikirim

Basis: kebijakan PIC menyatakan laundry tidak bertanggung jawab atas pakaian luntur yang tidak
diberitahukan, dan komplain hanya diterima 24 jam setelah cucian diterima. Pesan komplain
merupakan kelas dengan pesan terpanjang ketiga (9,2 kata), tanda pelanggan menulis detail
masalah.

Tindakan: tambahkan satu langkah centang "pakaian berwarna sudah diberitahukan" pada form, dan
simpan waktu serah terima untuk menghitung batas 24 jam komplain.

### R5. Pakai angka primer untuk target, data sintetis hanya untuk uji alur

Basis: hanya laporan PIC yang berisi angka nyata (306 transaksi, Rp9,1 juta pada Oktober 2026).
Tabel pesanan sintetis berguna untuk menguji filter, grafik, dan validasi, tetapi bukan bukti
perilaku pelanggan.

Tindakan: dashboard menampilkan sumber setiap angka (primer atau sintetis), dan laporan tidak
mengklaim data sintetis sebagai data operasional.

## 3. Keterbatasan

1. Data intent dan pesanan bersifat sintetis; pola bahasa mengikuti template, bukan percakapan nyata.
2. Linear SVC dipilih dari validasi. Skor 0,7050 berasal dari split uji lama yang pernah dipakai untuk seleksi; holdout independen belum ada.
3. KB belum lolos validator. Tarif/durasi cuci lipat dan setrika saja, status, kebijakan komplain, dan FAQ masih menunggu PIC.
4. Nilai pesanan sintetis Rp12.000–Rp182.000. Rentang dan omzetnya tidak mewakili transaksi asli.
5. Dashboard belum terhubung ke aplikasi web tim.

## 4. Tindak lanjut evaluasi teknis (Document.pdf, hlm. 3–4)

- Pemilihan model sekarang hanya memakai validasi. Linear SVC menggantikan `logreg_union`; hasil uji lama bukan bukti generalisasi. Siapkan holdout baru berlabel dan jangan pakai untuk penyetelan.
- Nama paket same day sudah sama di KB dan data pesanan. Notebook tidak lagi mencoba clone repo privat; lihat petunjuk unggah snapshot di README. Email PIC dihapus dari berkas aktif.
- KB masih draf. Pertanyaan susulan ada di `docs/knowledge-base-source.md` §4. Pakai jam dari form PIC (08.00–22.00, tutup Minggu/tanggal merah) sebagai acuan sinkronisasi; tim AI dan Full-Stack masih perlu menyepakati kontrak API dan alur status.

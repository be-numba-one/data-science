# Temuan dan Rekomendasi

Disusun dari hasil pipeline pada repositori ini dan fakta layanan yang dikonfirmasi PIC
(3 Desember 2026). Angka pada bagian pesanan berasal dari `data/processed/dataset_orders.csv`
yang dikalibrasi ke laporan transaksi PIC Oktober 2026.

## 1. Ringkasan Angka

| Ukuran | Nilai | Sumber |
|---|---|---|
| Transaksi acuan Oktober 2026 | 306 transaksi, Rp9.095.873 | laporan PIC |
| Rata-rata transaksi acuan | Rp29.725 | laporan PIC |
| Pesanan sintetis (Okt–Nov 2026) | 587 baris | `dataset_orders.csv` |
| Median nilai pesanan | Rp27.000 | dataset pesanan |
| Pesanan kena ongkir | 39,4% | dataset pesanan |
| Pembayaran | tunai 53,5%, QRIS 46,5% | dataset pesanan |
| Pesan pelanggan tanpa tanda tanya | 87% | EDA |
| Panjang pesan | pesanan 10,5 kata, status 10,2 kata, sapaan 6,8 kata | EDA |
| Baseline klasifikasi intent | macro F1 0,8198 | `metrics.json` |

## 2. Rekomendasi

### R1. Validasi minimal 2 kg dan batas same day 13.00 sebelum pesanan dibuat

Basis: kebijakan PIC menyebut minimal 2 kg dan pesanan same day hanya diterima sampai 13.00.
Pada dataset pesanan, 1,4% pesanan memakai same day, sementara pesan pelanggan soal same day
muncul di 8% template pemesanan.

Tindakan: form pesanan menolak berat di bawah 2 kg, dan opsi same day dinonaktifkan otomatis
setelah pukul 13.00 dengan tawaran alternatif layanan 1 hari (Rp9.000/kg).

### R2. Hitung ongkir otomatis, jangan serahkan ke tafsiran admin

Basis: tarif gratis hanya dalam radius ±500 m, di luar itu Rp5.000 dan dapat menyesuaikan jarak.
Pada dataset, 39,4% pesanan dikenai ongkir; komplain soal ongkir juga muncul sebagai pesan
pelanggan ("kena ongkir lima ribu padahal rumah saya deket").

Tindakan: simpan koordinat outlet, hitung jarak saat pesanan, tampilkan rincian ongkir pada
ringkasan sebelum konfirmasi.

### R3. Prioritaskan otomasi jawaban untuk intent harga dan layanan

Basis: irisan kosakata tertinggi ada pada pasangan `layanan~harga` (Jaccard 0,412), disusul
`lokasi~harga` dan `lokasi~pemesanan` (0,263). Artinya pertanyaan harga dan layanan sering
bercampur dalam satu kalimat, dan itu yang paling sering ditanyakan pelanggan baru.

Tindakan: chatbot menjawab harga dan layanan dengan daftar tarif resmi, lalu menanyakan satu
klarifikasi bila maksud bercampur. Daftar tarif lengkap sudah ada di `knowledge_base/kb.json`.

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
2. Baseline model hanya pembanding (macro F1 0,8198 pada data uji dengan pola kalimat ditahan);
   model produksi tetap milik tim Next-Gen AI Engineer.
3. Knowledge base baru terisi 89,1% dari field wajib. Promo, harga cuci lipat dan setrika saja,
   kebijakan pakaian hilang atau terlambat, cara cek status, dan FAQ masih menunggu PIC.
4. Nilai pesanan sintetis berada pada rentang Rp10.000–Rp182.000; transaksi tertinggi PIC
   Rp225.960 tidak seluruhnya tercakup.
5. Dashboard belum terhubung ke aplikasi web tim.

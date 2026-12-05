# 01 — Pemahaman Bisnis dan Definisi Data

Tahap ini setara dengan bagian awal "Belajar Analisis Data untuk Pemula": menetapkan masalah,
pertanyaan, dan definisi data sebelum menyentuh file.

## 1. Konteks (dari wawancara PIC, 14 Oktober 2026)

Cinta Laundry menerima pesanan baru lewat WhatsApp. Admin yang juga mencuci harus membalas dan
mencatat pesanan satu per satu. Dampak yang disebut PIC: waktu kerja terbuang, order mendesak
berpotensi ditolak, dan pelanggan baru dari warga sekitar sulit terlayani cepat.

## 2. Pertanyaan Bisnis

1. **Pertanyaan 1.** Jenis pertanyaan pelanggan apa yang paling banyak masuk ke WhatsApp, dan
   berapa proporsinya terhadap seluruh pesan?
   *Guna:* menentukan topik yang paling layak diotomasi lebih dulu oleh chatbot.
2. **Pertanyaan 2.** Seberapa besar variasi cara pelanggan menuliskan maksud yang sama, dan
   kategori mana yang paling ambigu?
   *Guna:* menetapkan batas kemampuan klasifikasi intent dan kebutuhan klarifikasi balik.
3. **Pertanyaan 3.** Seberapa bersih data mentah yang tersedia, dan berapa banyak baris yang
   hilang jika dibersihkan secara wajar?
   *Guna:* menetapkan biaya pemeliharaan data bila chatbot dioperasikan.

Catatan: pertanyaan 3 adalah pertanyaan teknis-operasional, bukan pertanyaan bisnis murni. Di
notebook, pertanyaan 1 dan 2 yang dijawab dengan grafik; pertanyaan 3 dijawab pada tahap
assessing/cleaning.

## 3. Definisi Data

| Istilah | Definisi operasional |
|---|---|
| Pesan | Satu teks yang dikirim pelanggan lewat WhatsApp, tanpa konteks percakapan sebelumnya |
| Intent | Maksud utama pesan, dipetakan ke satu dari 8 kategori |
| Duplikat | Pesan yang sama setelah normalisasi (huruf kecil, tanda baca dan spasi diabaikan) |
| Pesan tidak bermakna | Teks kosong atau kurang dari 5 karakter setelah dibersihkan |
| Label kanonik | Delapan nilai baku: `pemesanan`, `status_pesanan`, `harga`, `layanan`, `jam_operasional`, `lokasi`, `komplain`, `sapaan_umum` |

## 4. Batasan (harus disebut di laporan)

- Data sintetis, bukan riwayat WhatsApp nyata. Tidak ada data pelanggan.
- Satu pesan satu label; percakapan multi-giliran tidak dimodelkan.
- Tarif dan sebagian kebijakan dari form PIC dipakai di KB. Dataset intent tidak menunjukkan frekuensi pertanyaan atau transaksi nyata.
- Hasil analisis menggambarkan pola data simulasi, bukan klaim dampak bisnis nyata.

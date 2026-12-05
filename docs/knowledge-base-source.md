# Hasil Form PIC — 3 Desember 2026

Sumber: `Response_CintaLaundry.xlsx`, 1 respons, 2026-12-03 09:51.
PIC menyetujui penggunaan jawaban untuk prototipe. Fakta yang terjawab sudah masuk ke `knowledge_base/kb.json`. Jalankan `python knowledge_base/validate_kb.py` untuk melihat cakupan field wajib terbaru.

## 1. Yang Sudah Terjawab

| Topik | Jawaban PIC |
|---|---|
| Harga kiloan | 3 hari Rp6.000/kg, 2 hari Rp7.000/kg, 1 hari Rp9.000/kg, same day Rp12.000/kg |
| Harga satuan | baju 3h Rp12.000; kemeja 1h Rp16.000, 2h Rp14.000, 3h Rp12.000; jaket/hoodie/sweater 1h Rp17.000, 2h Rp15.000, 3h Rp13.000; jas/almamater 3h Rp13.000; paket baju profesi 3h Rp13.000/set; jas tebal/jas pengantin 4h Rp20.000; celana bahan/jeans 3h Rp12.000 |
| Layanan | cuci setrika, cuci lipat, satuan, setrika saja |
| Minimal berat | 2 kg untuk kiloan (Rp12.000 pada tarif 3 hari) |
| Antar-jemput | gratis radius ±500 m; di luar itu ongkir Rp5.000, menyesuaikan jarak; minta lewat admin |
| Jam | buka 08.00–22.00; tutup hari Minggu dan tanggal merah nasional |
| Batas same day | pukul 13.00 — dikonfirmasi "ya betul" |
| Alamat | Jl. H. M. Tohir 002/001, seberang Wisma Agung Tohir; kota/kecamatan tidak disebut |
| Pemesanan | WhatsApp 0823-1807-2723; pickup konfirmasi ke admin |
| Pembayaran | cash dan QRIS |
| Kebijakan luntur | wajib lapor pakaian baru berwarna / pernah luntur; tidak tanggung jawab bila tidak dilaporkan, bahan susut, kusut, kerusakan sifat bahan |
| Batas komplain | 24 jam setelah cucian diterima, khusus kiloan; cara pengajuan belum dijelaskan |
| Persetujuan data | Ya |

## 2. Yang Belum Terjawab (jangan diisi tebakan)

| Field | Alasan |
|---|---|
| `promosi.diskon`, `promosi.promo_aktif` | pertanyaan nomor 4 di bagian Harga tidak dijawab |
| `kebijakan.barang_hilang_tertukar` | tidak dijawab |
| `kebijakan.keterlambatan` | tidak dijawab |
| `kebijakan.prosedur_komplain` | hanya batas waktu komplain untuk kiloan yang dijawab |
| `alur_pesanan.cara_cek_status` | hanya nomor 1–3 dijawab, nomor 4 kosong |
| `alur_pesanan.status_pesanan` | belum ada daftar status (mis. diterima, dicuci, selesai, diambil) |
| `pembayaran.waktu_bayar` | belum jelas bayar di awal atau saat ambil |
| `layanan`: cuci lipat, setrika saja | harga dan durasi belum disebut (hanya nama layanan) |
| `layanan_belum_dijawab` | sepatu, tas, boneka, bedcover, selimut, sprei, handuk, karpet, gorden, kaos, kebaya, seragam |
| `faq` | belum ada lima pertanyaan tersering; simpan tiap entri sebagai objek JSON dengan `pertanyaan` dan `jawaban` yang tidak kosong |
| `profil_usaha.kota` | alamat belum menyebut kota/kecamatan |
| `profil_usaha.kapasitas_per_hari_kg` | tidak ditanyakan |
| `antar_jemput.jam_penjemputan_terakhir` | tidak ditanyakan |

## 3. Dua Hal yang Perlu Dikonfirmasi Ulang

1. **Nomor WhatsApp berbeda.** Wawancara mencatat 0813-1312-7892 (nomor PIC), form menyebut
   0823-1807-2723 (nomor outlet). Untuk chatbot, nomor yang dipakai harus nomor yang benar-benar
   dihubungi pelanggan. Konfirmasi mana yang resmi, atau apakah keduanya aktif.
2. **Harga kemeja 1 hari (Rp16.000) lebih mahal dari baju satuan 1 hari?** Baju satuan hanya
   disebut untuk 3 hari. Perlu dipastikan apakah baju satuan juga punya tarif 1 dan 2 hari, atau
   memang tarifnya hanya per 3 hari.

## 4. Pertanyaan Susulan untuk PIC (kirim satu pesan)

1. Kalau pelanggan mau bayar, bayarnya di awal atau saat cucian diambil?
2. Apa saja status pesanan dan urutannya? Pelanggan cek sendiri atau lewat admin? Data apa yang perlu disebut, misalnya nomor nota?
3. Berapa tarif dan estimasi pengerjaan untuk cuci lipat dan setrika saja?
4. Bagaimana cara pelanggan mengajukan komplain? Kalau pakaian hilang, tertukar, atau pengerjaan terlambat, bagaimana penanganannya?
5. Ada diskon atau promo yang sedang berjalan?
6. Lima pertanyaan yang paling sering ditanyakan pelanggan lewat WhatsApp apa saja, dan jawaban
   singkatnya?
7. Nomor WhatsApp resmi untuk pelanggan: 0823-1807-2723, 0813-1312-7892, atau keduanya?
8. Selain yang sudah disebut, apakah melayani sepatu, tas, bedcover, selimut, gorden, atau boneka?

## 5. Dampak ke Status Checklist

| No | Aktivitas | Sebelum | Sesudah |
|---|---|---|---|
| 15 | Menerima respons Google Form | Menunggu PIC | Selesai |
| 16 | Knowledge Base Preparation | Menunggu PIC | Draft; cek daftar field wajib di validator |
| 17 | Knowledge Base Validation | Menunggu PIC | Sebagian (dijalankan, tapi belum 100%) |
| 18 | Insight and Recommendation | Menunggu PIC | Bisa dimulai: harga, jam, biaya ongkir, minimal order sudah nyata |

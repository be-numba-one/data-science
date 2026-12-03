# Audit Ketepatan Label

Sampel acak 20 pesan per intent (160 baris) dari `data/processed/dataset_clean.csv`.
Diperiksa: 160/160 baris.

## 1. Ringkasan

| Ukuran | Nilai |
|---|---|
| Benar | 151 |
| Salah | 0 |
| Ragu (batas antar kelas) | 9 |
| Tingkat kesalahan | 0.0% |
| Batas layak pakai | < 5% → lulus |

| Intent | Benar / Salah / Ragu |
|---|---|
| `harga` | 17/0/3 |
| `jam_operasional` | 18/0/2 |
| `komplain` | 19/0/1 |
| `layanan` | 20/0/0 |
| `lokasi` | 19/0/1 |
| `pemesanan` | 20/0/0 |
| `sapaan_umum` | 19/0/1 |
| `status_pesanan` | 19/0/1 |

## 2. Baris yang Perlu Dibaca

Hanya baris `ragu` dan `salah` yang ditampilkan; sisanya bernilai `benar`.

| ID | Intent | Teks | Keputusan | Alasan |
|---|---|---|---|---|
| `msg_002432` | harga | siang kak kalau bayar dana ada admin fee ga min , | ragu | tanya biaya admin pembayaran, batas harga dengan pemesanan |
| `msg_005291` | harga | malem kakak brapa minimal order biar gratis anter jemput kak | ragu | syarat minimal order untuk gratis jemput, dekat pemesanan |
| `msg_008982` | harga | kalau bayar transfer bca ada admin fee gak ya | ragu | biaya admin transfer, batas harga dengan pemesanan |
| `msg_003105` | jam_operasional | sore ini masih bisa order gak | ragu | tanya masih bisa order sore ini, bisa jam operasional atau pemesanan |
| `msg_013625` | jam_operasional | halo ka sore ini masih bisa order gak! | ragu | sama: batas jam operasional dengan pemesanan |
| `msg_005944` | komplain | nota cin26100703418 pesanan saya belum diproses dari kemarin dong min | ragu | pesanan belum diproses, dekat status pesanan |
| `msg_013817` | lokasi | hallo kak min kalau aq di kukusan kena onkir ngga | ragu | tanya ongkir per area, batas lokasi dengan harga |
| `msg_006308` | sapaan_umum | kak mau konfirmasi, ini cinta laundry di srenseng sawah kan min | ragu | konfirmasi identitas outlet, dekat lokasi |
| `msg_000104` | status_pesanan | halo kakak mau konfirmasi pesanan gue sudah diterima admin atau blm kak | ragu | konfirmasi pesanan diterima admin, dekat pemesanan |

## 3. Kesimpulan

- 151 dari 160 sampel berlabel tepat.
- 9 baris ambigu karena satu kalimat menyentuh dua kebutuhan; label yang dipakai sudah
  sesuai aturan prioritas, tetapi aturan itu perlu ditegaskan di kamus data.
- Tingkat kesalahan 0.0%, di bawah batas 5%, sehingga dataset layak dipakai tim AI.
- Tindak lanjut: perjelas aturan untuk pasangan harga–pemesanan, jam–pemesanan,
  komplain–status, lokasi–harga, dan sapaan–lokasi pada `docs/dataset.md`.


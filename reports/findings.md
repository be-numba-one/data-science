# Temuan EDA

- Total pesan bersih: **10,433** dengan **8** jenis pertanyaan.
- Kategori terbanyak: **lokasi** (1,316 pesan, 12.6% dari total).
- Panjang pesan: rata-rata **9.0 kata**, median **9 kata**, terpanjang 17 kata.
- Hanya **13.0%** pesan memakai tanda tanya, menandakan gaya chat informal yang tidak bergantung pada tata bahasa formal.
- Pasangan kategori paling beririsan: **layanan~harga** (Jaccard 0.41); kategori ini yang paling perlu ditangani saat evaluasi model dan saat chatbot memutuskan klarifikasi.
- Kosakata unik setelah stopword: **750** kata.

## Implikasi untuk solusi

1. **Lokasi** bisa jadi contoh jawaban dari knowledge base. Selisih jumlah pesan antarkelas berasal dari template, jadi tidak menentukan prioritas bisnis.
2. Kategori dengan irisan tinggi sebaiknya diberi aturan klarifikasi (menanyakan detail) daripada dipaksa menjawab, agar tidak salah arah.
3. Karena tanda tanya jarang dipakai, pemrosesan teks tidak boleh bergantung pada tanda baca; normalisasi dan klasifikasi berbasis kata lebih tepat.

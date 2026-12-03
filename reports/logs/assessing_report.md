# Laporan Assessing Data Mentah

Berkas: `data\raw\dataset_intent_laundry_raw_16k.csv` · 16,000 baris · 10 kolom

## 1. Struktur

| Kolom | Nilai kosong |
|---|---|
| `id` | 0 |
| `text` | 32 |
| `intent` | 524 |
| `channel` | 2,001 |
| `created_at` | 0 |
| `template_id` | 0 |
| `text_norm` | 164 |
| `label_norm` | 525 |
| `len_raw` | 0 |
| `len_norm` | 0 |

## 2. Duplikasi dan Keunikan

| Pemeriksaan | Jumlah |
|---|---|
| Duplikat persis | 4,250 |
| Duplikat setelah normalisasi | 5,325 |
| Teks unik (persis) | 11,750 |
| Teks unik (normalisasi) | 10,675 |
| Teks < 5 karakter setelah normalisasi | 403 |

## 3. Panjang Teks

Min 0 · median 49 · maks 96

## 4. Masalah Penulisan

| Masalah | Jumlah baris |
|---|---|
| leading_or_trailing | 4,495 |
| double_space | 1,881 |
| tab_newline_nbsp | 1,211 |
| zero_width | 506 |
| emoji | 1,650 |
| html_entity_or_tag | 688 |
| all_caps | 721 |

## 5. Audit Label

String unik: 72 → setelah normalisasi 35

Label kosong: 525 · label tidak kanonik: 895

Nilai label teratas:

| Label | Jumlah |
|---|---|
| `sapaan_umum` | 1,818 |
| `harga` | 1,722 |
| `lokasi` | 1,710 |
| `pemesanan` | 1,709 |
| `status_pesanan` | 1,705 |
| `layanan` | 1,674 |
| `komplain` | 1,664 |
| `jam_operasional` | 1,652 |
| `` | 524 |
| `lainnya` | 131 |

## 6. Kanal dan Format Tanggal

| Kanal | Jumlah |
|---|---|
| `wa` | 2,041 |
| `wa business` | 2,034 |
| `Whatsapp` | 2,028 |
| `(kosong)` | 2,001 |
| `WhatsApp` | 1,999 |
| `WhatsApp Business` | 1,976 |
| `chat` | 1,964 |
| `WA` | 1,957 |

| Format tanggal | Jumlah |
|---|---|
| ISO 8601 | 4,060 |
| dd-mm-yyyy | 4,035 |
| yyyy-mm-dd hh:mm:ss | 3,999 |
| dd/mm/yyyy hh:mm | 3,906 |

## 7. Rencana Penanganan

1. Normalisasi representasi: unicode NFKC, hapus zero-width, unescape HTML, hapus tag, emoji.
2. Rapikan whitespace: strip, spasi ganda, tab/newline/NBSP.
3. Case folding untuk pelatihan; simpan kolom teks asli untuk audit.
4. Buang baris dengan teks < 5 karakter setelah normalisasi.
5. Perbaiki label: mapping ke 8 label kanonik, laporkan jumlah per kategori.
6. Deduplikasi bertahap: persis, lalu ternormalisasi.
7. Audit manual 20 baris per kelas setelah pembersihan.
8. Split dilakukan setelah pembersihan, bukan sebelumnya.

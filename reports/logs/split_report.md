# Ringkasan Split Data

Sumber: `data\processed\dataset_clean.csv` · kebijakan: grouped by template_id (template test tidak muncul di train)

| Split | Baris | Template |
|---|---|---|
| train | 8,336 | 230 |
| val | 1,055 | 29 |
| test | 1,042 | 29 |

Verifikasi kebocoran:
- Template yang muncul di train dan test: **0**
- Teks identik di train dan test: **0**
- Baris tanpa template (masuk train): 0

Distribusi kelas per split:

| Intent | Train | Val | Test |
|---|---|---|---|
| `harga` | 1,031 | 173 | 99 |
| `jam_operasional` | 1,080 | 126 | 89 |
| `komplain` | 954 | 145 | 207 |
| `layanan` | 933 | 230 | 141 |
| `lokasi` | 1,024 | 143 | 149 |
| `pemesanan` | 1,051 | 77 | 173 |
| `sapaan_umum` | 1,137 | 43 | 125 |
| `status_pesanan` | 1,126 | 118 | 59 |

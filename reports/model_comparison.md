# Perbandingan Model Baseline

Data uji: 1,042 baris, template ditahan (tidak muncul saat latih).

| Model | Val macro F1 | Test accuracy | Test macro F1 | Test weighted F1 |
|---|---|---|---|---|
| `logistic_regression` | 0.7850 | - | - | - |
| `linear_svc` | 0.8644 | 0.7610 | 0.7050 | 0.7410 |
| `logreg_union` | 0.8497 | - | - | - |

Model terpilih: **linear_svc**, berdasarkan macro F1 validasi tertinggi.
Hanya model terpilih yang dinilai pada split uji.

Split uji sintetis ini pernah dipakai untuk pemilihan model, jadi skornya hanya historis.
Untuk evaluasi independen, siapkan holdout baru yang ditulis manual.

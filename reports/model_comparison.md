# Perbandingan Model Baseline

Data uji sintetis: 1,042 baris, template ditahan (tidak muncul saat latih).

| Model | Group CV macro F1 | Val macro F1 | Test accuracy | Test macro F1 | Test weighted F1 |
|---|---|---|---|---|---|
| `logistic_regression` | 0.8184 ± 0.0773 | 0.8096 | - | - | - |
| `linear_svc` | 0.8282 ± 0.0748 | 0.8524 | - | - | - |
| `logreg_union` | 0.8623 ± 0.0684 | 0.8585 | 0.8244 | 0.8240 | 0.8189 |
| `svc_union_balanced` | 0.8485 ± 0.0691 | 0.8648 | - | - | - |

Model terpilih: **logreg_union**, berdasarkan `cv_macro_f1_mean` tertinggi (StratifiedGroupKFold 5-fold pada `train + val`).
Hanya model terpilih yang dinilai pada split uji.

Evaluasi holdout manual (`24` kalimat non-template): accuracy **0.9167**, macro F1 **0.9143**.

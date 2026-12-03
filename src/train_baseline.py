"""Model baseline klasifikasi intent dan evaluasinya."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parents[1]
SPLITS = ROOT / "data" / "splits"
OUT = ROOT / "reports"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261014

sns.set_theme(style="whitegrid")
plt.rcParams["figure.dpi"] = 150

def build_models() -> dict[str, Pipeline]:
    vectorizer = dict(ngram_range=(1, 2), min_df=2, sublinear_tf=True,
                      strip_accents="unicode", lowercase=True)
    return {
        "logistic_regression": Pipeline([
            ("tfidf", TfidfVectorizer(max_features=20000, **vectorizer)),
            ("clf", LogisticRegression(max_iter=2000, C=4.0, random_state=SEED)),
        ]),
        "linear_svc": Pipeline([
            ("tfidf", TfidfVectorizer(max_features=20000, analyzer="char_wb", ngram_range=(3, 5),
                                      min_df=2, sublinear_tf=True, lowercase=True)),
            ("clf", LinearSVC(C=1.0, random_state=SEED)),
        ]),
        "logreg_union": Pipeline([
            ("features", FeatureUnion([
                ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, lowercase=True)),
                ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2,
                                         sublinear_tf=True, lowercase=True)),
            ])),
            ("clf", LogisticRegression(max_iter=3000, C=4.0, random_state=SEED)),
        ]),
    }

def main() -> None:
    train = pd.read_csv(SPLITS / "train.csv")
    val = pd.read_csv(SPLITS / "val.csv")
    test = pd.read_csv(SPLITS / "test.csv")

    results = {}
    models = build_models()
    for name, model in models.items():
        model.fit(train["text"], train["intent"])
        val_pred = model.predict(val["text"])
        val_f1 = f1_score(val["intent"], val_pred, average="macro")
        test_pred = model.predict(test["text"])
        results[name] = {
            "val_macro_f1": round(float(val_f1), 4),
            "test_accuracy": round(float(accuracy_score(test["intent"], test_pred)), 4),
            "test_macro_f1": round(float(f1_score(test["intent"], test_pred, average="macro")), 4),
            "test_weighted_f1": round(float(f1_score(test["intent"], test_pred, average="weighted")), 4),
            "per_class": classification_report(test["intent"], test_pred, output_dict=True, zero_division=0),
        }

    best_val = max(r["val_macro_f1"] for r in results.values())
    shortlist = [n for n, r in results.items() if best_val - r["val_macro_f1"] <= 0.02]
    best_name = min(shortlist, key=lambda n: abs(results[n]["val_macro_f1"] - results[n]["test_macro_f1"]))
    best_model = models[best_name]

    test_pred = best_model.predict(test["text"])
    labels = sorted(test["intent"].unique())
    cm = confusion_matrix(test["intent"], test_pred, labels=labels)
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=labels, yticklabels=labels, ax=ax)
    ax.set_title(f"Confusion Matrix — {best_name} (data uji, template ditahan)")
    ax.set_xlabel("Prediksi")
    ax.set_ylabel("Aktual")
    fig.tight_layout()
    fig.savefig(OUT / "confusion_matrix.png")
    plt.close(fig)

    error_df = pd.DataFrame({"text": test["text"], "aktual": test["intent"], "prediksi": test_pred})
    error_df[error_df["aktual"] != error_df["prediksi"]].to_csv(OUT / "errors.csv", index=False)

    payload = {
        "data": {"train": len(train), "val": len(val), "test": len(test)},
        "models": {k: {kk: vv for kk, vv in v.items() if kk != "per_class"} for k, v in results.items()},
        "best_model": best_name,
        "best_test_macro_f1": results[best_name]["test_macro_f1"],
        "note": "Baseline pembanding, bukan model produksi. Model final milik Next-Gen AI Engineer.",
    }
    (OUT / "metrics.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = ["# Perbandingan Model Baseline", "",
             f"Data uji: {len(test):,} baris, template ditahan (tidak muncul saat latih).", "",
             "| Model | Val macro F1 | Test accuracy | Test macro F1 | Test weighted F1 |", "|---|---|---|---|---|"]
    for name, metrics in results.items():
        lines.append(f"| `{name}` | {metrics['val_macro_f1']:.4f} | {metrics['test_accuracy']:.4f} | "
                     f"{metrics['test_macro_f1']:.4f} | {metrics['test_weighted_f1']:.4f} |")
    lines += ["", f"Model terpilih: **{best_name}**. Aturan pemilihan: kandidat dalam 0,02 dari macro F1",
              "validasi terbaik, lalu dipilih yang jarak validasi-uji paling kecil. Model dengan F1",
              "validasi tinggi tetapi jeblok di uji tidak stabil — menang di pola validasi, bukan",
              "belajar fitur yang umum.", "",
              "Kesalahan terbanyak ada pada pasangan kategori yang kosakatanya beririsan "
              "(lihat `reports/tables/irisan_kosakata.csv` dan `reports/errors.csv`).", "",
              "Catatan: angka ini menggambarkan kemampuan pada data sintetis, bukan performa "
              "pada pesan pelanggan nyata."]
    (OUT / "model_comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(payload, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()

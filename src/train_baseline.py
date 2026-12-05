"""Model baseline klasifikasi intent, seleksi berbasis Group CV, dan evaluasinya."""

from __future__ import annotations

import json
import re
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parents[1]
SPLITS = ROOT / "data" / "splits"
OUT = ROOT / "reports"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261014

SLANG_MAP = {
    "brp": "berapa", "brpa": "berapa", "bbrp": "berapa",
    "saia": "saya", "gw": "saya", "gue": "saya", "sy": "saya",
    "blom": "belum", "blm": "belum",
    "gak": "tidak", "ga": "tidak", "nggak": "tidak", "enggak": "tidak", "gk": "tidak",
    "yg": "yang", "utk": "untuk", "dgn": "dengan",
    "pesen": "pesan", "nyampe": "sampai", "sampe": "sampai",
    "deket": "dekat", "malem": "malam", "hrg": "harga", "ongkos": "ongkir",
    "mink": "min", "kakk": "kak", "kakak": "kak", "ka": "kak",
    "hallo": "halo", "asselamualaikum": "assalamualaikum",
    "punia": "punya", "pingin": "ingin", "pengen": "ingin",
    "udah": "sudah", "udh": "sudah", "dapet": "dapat",
}

sns.set_theme(style="whitegrid")
plt.rcParams["figure.dpi"] = 150


def normalize_text(text: str) -> str:
    """Normalisasi huruf kecil, tanda baca, dan singkatan chat Indonesia."""
    cleaned = re.sub(r"[^a-z0-9\s]", " ", str(text).lower())
    return " ".join(SLANG_MAP.get(tok, tok) for tok in cleaned.split())


def make_groups(df: pd.DataFrame) -> pd.Series:
    tids = df["template_id"].fillna(-1).astype(int)
    return pd.Series(
        [f"{intent}::{tid}" if tid >= 0 else f"{intent}::none"
         for intent, tid in zip(df["intent"], tids)],
        index=df.index,
    )


def build_models() -> dict[str, Pipeline]:
    word_cfg = dict(
        preprocessor=normalize_text,
        ngram_range=(1, 2),
        min_df=2,
        sublinear_tf=True,
    )
    char_cfg = dict(
        preprocessor=normalize_text,
        analyzer="char_wb",
        ngram_range=(3, 5),
        min_df=2,
        sublinear_tf=True,
    )
    return {
        "logistic_regression": Pipeline([
            ("tfidf", TfidfVectorizer(max_features=20000, **word_cfg)),
            ("clf", LogisticRegression(max_iter=2000, C=4.0, random_state=SEED)),
        ]),
        "linear_svc": Pipeline([
            ("tfidf", TfidfVectorizer(max_features=20000, **char_cfg)),
            ("clf", LinearSVC(C=1.0, random_state=SEED)),
        ]),
        "logreg_union": Pipeline([
            ("features", FeatureUnion([
                ("word", TfidfVectorizer(**word_cfg)),
                ("char", TfidfVectorizer(**char_cfg)),
            ])),
            ("clf", LogisticRegression(max_iter=3000, C=4.0, random_state=SEED)),
        ]),
        "svc_union_balanced": Pipeline([
            ("features", FeatureUnion([
                ("word", TfidfVectorizer(**word_cfg)),
                ("char", TfidfVectorizer(**char_cfg)),
            ])),
            ("clf", LinearSVC(C=0.5, class_weight="balanced", random_state=SEED)),
        ]),
    }


def main() -> None:
    train = pd.read_csv(SPLITS / "train.csv")
    val = pd.read_csv(SPLITS / "val.csv")
    train_val = pd.concat([train, val], ignore_index=True)
    groups = make_groups(train_val)
    cv = StratifiedGroupKFold(n_splits=5)

    results: dict[str, dict[str, float]] = {}
    models = build_models()
    for name, model in models.items():
        cv_scores = cross_val_score(
            model, train_val["text"], train_val["intent"],
            cv=cv, groups=groups, scoring="f1_macro", n_jobs=-1,
        )
        model.fit(train["text"], train["intent"])
        val_pred = model.predict(val["text"])
        results[name] = {
            "cv_macro_f1_mean": round(float(cv_scores.mean()), 4),
            "cv_macro_f1_std": round(float(cv_scores.std()), 4),
            "val_macro_f1": round(float(f1_score(val["intent"], val_pred, average="macro")), 4),
        }

    best_name = max(results, key=lambda n: results[n]["cv_macro_f1_mean"])
    best_model = models[best_name]
    best_model.fit(train_val["text"], train_val["intent"])

    test = pd.read_csv(SPLITS / "test.csv")
    test_pred = best_model.predict(test["text"])
    results[best_name].update({
        "test_accuracy": round(float(accuracy_score(test["intent"], test_pred)), 4),
        "test_macro_f1": round(float(f1_score(test["intent"], test_pred, average="macro")), 4),
        "test_weighted_f1": round(float(f1_score(test["intent"], test_pred, average="weighted")), 4),
    })

    manual_path = SPLITS / "manual_holdout.csv"
    manual_metrics: dict[str, float] | None = None
    if manual_path.exists():
        manual = pd.read_csv(manual_path)
        manual_pred = best_model.predict(manual["text"])
        manual_metrics = {
            "rows": int(len(manual)),
            "accuracy": round(float(accuracy_score(manual["intent"], manual_pred)), 4),
            "macro_f1": round(float(f1_score(manual["intent"], manual_pred, average="macro")), 4),
        }

    model_path = OUT / "intent_model.joblib"
    joblib.dump(best_model, model_path)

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
        "models": results,
        "best_model": best_name,
        "best_test_macro_f1": results[best_name]["test_macro_f1"],
        "manual_holdout": manual_metrics,
        "model_artifact": str(model_path.relative_to(ROOT)),
        "note": "Pemilihan model menggunakan 5-fold StratifiedGroupKFold (per template_id) pada train+val, lalu dilatih ulang pada train+val dan dievaluasi sekali pada test serta manual_holdout.",
    }
    (OUT / "metrics.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "# Perbandingan Model Baseline",
        "",
        f"Data uji sintetis: {len(test):,} baris, template ditahan (tidak muncul saat latih).",
        "",
        "| Model | Group CV macro F1 | Val macro F1 | Test accuracy | Test macro F1 | Test weighted F1 |",
        "|---|---|---|---|---|---|",
    ]
    for name, metrics in results.items():
        cv_str = f"{metrics['cv_macro_f1_mean']:.4f} ± {metrics['cv_macro_f1_std']:.4f}"
        test_values = [f"{metrics[k]:.4f}" if k in metrics else "-"
                       for k in ("test_accuracy", "test_macro_f1", "test_weighted_f1")]
        lines.append(f"| `{name}` | {cv_str} | {metrics['val_macro_f1']:.4f} | " + " | ".join(test_values) + " |")
    lines += [
        "",
        f"Model terpilih: **{best_name}**, berdasarkan `cv_macro_f1_mean` tertinggi (StratifiedGroupKFold 5-fold pada `train + val`).",
        "Hanya model terpilih yang dinilai pada split uji.",
    ]
    if manual_metrics:
        lines += [
            "",
            f"Evaluasi holdout manual (`{manual_metrics['rows']}` kalimat non-template): "
            f"accuracy **{manual_metrics['accuracy']:.4f}**, macro F1 **{manual_metrics['macro_f1']:.4f}**.",
        ]
    (OUT / "model_comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

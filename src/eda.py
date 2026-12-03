"""Analisis eksploratif dataset bersih."""

from __future__ import annotations

import json
import re
from collections import Counter
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "processed" / "dataset_clean.csv"
OUT = ROOT / "reports"
FIG = OUT / "figures"
TAB = OUT / "tables"
LOG = OUT / "logs"
for _dir in (FIG, TAB, LOG):
    _dir.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 150
STOPWORDS = {"min", "kak", "mba", "mas", "bang", "ya", "dong", "nih", "sih", "yg", "yang",
             "di", "ke", "dari", "buat", "untuk", "saya", "aku", "gw", "gue", "sy", "ini",
             "itu", "apa", "apakah", "dong", "bisa", "gak", "gk", "nggak", "ga", "nya"}

def words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]+", text.lower()) if len(w) > 2 and w not in STOPWORDS]

def main() -> None:
    FIG.mkdir(exist_ok=True)
    TAB.mkdir(exist_ok=True)
    df = pd.read_csv(CLEAN, dtype={"text": str, "intent": str})
    df["word_count"] = df["text"].map(lambda t: len(t.split()))
    df["char_count"] = df["text"].str.len()

    order = df["intent"].value_counts().index.tolist()

    counts = df["intent"].value_counts()
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(x=counts.values, y=counts.index, hue=counts.index, palette="viridis", ax=ax, legend=False)
    ax.set_title("Jumlah Pesan per Jenis Pertanyaan")
    ax.set_xlabel("Jumlah pesan")
    ax.set_ylabel("Intent")
    for i, value in enumerate(counts.values):
        ax.text(value + 8, i, f"{value:,}", va="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / "01_distribusi_intent.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(df["word_count"], bins=30, kde=True, color="#3b6ea5", ax=ax)
    ax.set_title("Sebaran Panjang Pesan Pelanggan")
    ax.set_xlabel("Jumlah kata per pesan")
    ax.set_ylabel("Jumlah pesan")
    ax.axvline(df["word_count"].median(), color="crimson", linestyle="--",
               label=f"median {df['word_count'].median():.0f} kata")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG / "02_distribusi_panjang.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.boxplot(data=df, x="word_count", y="intent", order=order, palette="Set2", ax=ax, hue="intent", legend=False)
    ax.set_title("Sebaran Panjang Pesan per Jenis Pertanyaan")
    ax.set_xlabel("Jumlah kata")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(FIG / "03_panjang_per_intent.png")
    plt.close(fig)

    top_words: dict[str, list[tuple[str, int]]] = {}
    for intent in order:
        counter = Counter()
        for text in df.loc[df["intent"] == intent, "text"]:
            counter.update(words(text))
        top_words[intent] = counter.most_common(12)

    fig, axes = plt.subplots(4, 2, figsize=(12, 13))
    for ax, intent in zip(axes.ravel(), order):
        pairs = top_words[intent][::-1]
        labels = [p[0] for p in pairs]
        values = [p[1] for p in pairs]
        ax.barh(labels, values, color="#4c7fb0")
        ax.set_title(intent, fontsize=11)
        ax.set_xlabel("Frekuensi")
        ax.tick_params(labelsize=8)
    fig.suptitle("Kata Paling Sering Muncul per Jenis Pertanyaan", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(FIG / "04_kata_dominan_per_intent.png")
    plt.close(fig)

    signatures = {intent: {w for w, _ in top_words[intent][:30]} for intent in order}
    matrix = pd.DataFrame(index=order, columns=order, dtype=float)
    for a, b in combinations(order, 2):
        jac = len(signatures[a] & signatures[b]) / len(signatures[a] | signatures[b])
        matrix.loc[a, b] = matrix.loc[b, a] = jac
    for intent in order:
        matrix.loc[intent, intent] = 1.0

    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(matrix.astype(float), annot=True, fmt=".2f", cmap="rocket_r", vmin=0.05, vmax=0.45, ax=ax)
    ax.set_title("Irisan Kosakata Antar Jenis Pertanyaan (Jaccard 30 kata teratas)")
    fig.tight_layout()
    fig.savefig(FIG / "05_irisan_kosakata.png")
    plt.close(fig)

    df["intent"].value_counts().rename_axis("intent").reset_index(name="jumlah") \
        .to_csv(TAB / "distribusi_intent.csv", index=False)
    pd.DataFrame([{"intent": k, "kata": w, "frekuensi": c}
                  for k, pairs in top_words.items() for w, c in pairs]) \
        .to_csv(TAB / "kata_dominan.csv", index=False)
    matrix.to_csv(TAB / "irisan_kosakata.csv")

    summary = {
        "rows": int(len(df)),
        "class_counts": counts.to_dict(),
        "words": {"mean": round(df["word_count"].mean(), 2), "median": int(df["word_count"].median()),
                  "max": int(df["word_count"].max())},
        "vocabulary_size": len({w for text in df["text"] for w in words(text)}),
        "question_mark_share": round(df["text"].str.contains(r"\?").mean(), 3),
        "all_lowercase_share": round(df["text"].str.islower().mean(), 3),
        "most_overlapping_pairs": sorted(
            ({"pair": f"{a}~{b}", "jaccard": round(matrix.loc[a, b], 3)}
             for a, b in combinations(order, 2)),
            key=lambda d: -d["jaccard"])[:5],
    }
    (LOG / "eda_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    top_pair = summary["most_overlapping_pairs"][0]
    biggest = counts.idxmax()
    lines = [
        "# Temuan EDA", "",
        f"- Total pesan bersih: **{len(df):,}** dengan **{len(counts)}** jenis pertanyaan.",
        f"- Kategori terbanyak: **{biggest}** ({counts.max():,} pesan, "
        f"{counts.max() / len(df):.1%} dari total).",
        f"- Panjang pesan: rata-rata **{df['word_count'].mean():.1f} kata**, median "
        f"**{int(df['word_count'].median())} kata**, terpanjang {int(df['word_count'].max())} kata.",
        f"- Hanya **{summary['question_mark_share']:.1%}** pesan memakai tanda tanya, menandakan "
        "gaya chat informal yang tidak bergantung pada tata bahasa formal.",
        f"- Pasangan kategori paling beririsan: **{top_pair['pair']}** "
        f"(Jaccard {top_pair['jaccard']:.2f}); kategori ini yang paling perlu ditangani saat "
        "evaluasi model dan saat chatbot memutuskan klarifikasi.",
        f"- Kosakata unik setelah stopword: **{summary['vocabulary_size']:,}** kata.",
        "",
        "## Implikasi untuk solusi",
        "",
        f"1. Prioritas otomasi jatuh pada **{biggest}** karena volumenya paling besar; "
        "jawaban untuk kategori ini bisa disiapkan sebagai knowledge base tetap.",
        "2. Kategori dengan irisan tinggi sebaiknya diberi aturan klarifikasi (menanyakan detail) "
        "daripada dipaksa menjawab, agar tidak salah arah.",
        "3. Karena tanda tanya jarang dipakai, pemrosesan teks tidak boleh bergantung pada "
        "tanda baca; normalisasi dan klasifikasi berbasis kata lebih tepat.",
    ]
    (OUT / "findings.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"grafik: {FIG}")

if __name__ == "__main__":
    main()

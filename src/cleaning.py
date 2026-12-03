"""Pembersihan data mentah menjadi dataset siap latih."""

from __future__ import annotations

import html
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "dataset_intent_laundry_raw_16k.csv"
OUT = ROOT / "data" / "processed"
LOG = ROOT / "reports" / "logs"
OUT.mkdir(parents=True, exist_ok=True)
LOG.mkdir(parents=True, exist_ok=True)

CANONICAL = ["pemesanan", "status_pesanan", "harga", "layanan",
             "jam_operasional", "lokasi", "komplain", "sapaan_umum"]
LABEL_ALIASES = {
    "status": "status_pesanan",
    "sapaan": "sapaan_umum",
    "jam": "jam_operasional",
    "operasional": "jam_operasional",
    "lainnya": "",
    "other": "",
}
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F\u2B00-\u2BFF]")
ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")
TAG_RE = re.compile(r"<[^>]+>")

def repair_label(raw: str) -> str:
    label = unicodedata.normalize("NFKC", str(raw)).strip().lower()
    label = label.replace("label_", "").strip()
    if label in CANONICAL:
        return label
    if label in LABEL_ALIASES:
        return LABEL_ALIASES[label]
    for canon in CANONICAL:
        if label.startswith(canon) or canon.startswith(label) and len(label) >= 6:
            return canon
    return ""

def clean_text(raw: str) -> str:
    text = html.unescape(str(raw))
    text = TAG_RE.sub(" ", text)
    text = unicodedata.normalize("NFKC", text)
    text = ZERO_WIDTH_RE.sub("", text)
    text = text.replace("\u00a0", " ")
    text = EMOJI_RE.sub(" ", text)
    text = re.sub(r"[\t\r\n]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def normalize_key(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def main() -> None:
    df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
    log: list[dict[str, object]] = []

    def step(name: str, frame: pd.DataFrame, note: str = "") -> pd.DataFrame:
        log.append({"step": name, "rows_in": int(len(frame)), "rows_out": int(len(frame)),
                    "note": note})
        return frame

    df = step("mulai: data mentah", df, "sumber data/raw")
    df["text_original"] = df["text"]

    df["text"] = df["text"].map(clean_text)
    before = len(df)
    df = df[df["text"].str.len() >= 5]
    log.append({"step": "buang teks < 5 karakter", "rows_in": before, "rows_out": int(len(df)),
                "note": "teks kosong, tanda baca saja, atau tidak bermakna"})

    before = len(df)
    df["intent"] = df["intent"].map(repair_label)
    df = df[df["intent"] != ""]
    log.append({"step": "perbaiki label ke 8 kanonik", "rows_in": before, "rows_out": int(len(df)),
                "note": "label kosong / tidak dikenal dibuang"})

    df["text"] = df["text"].str.lower()
    df = step("case folding", df, "kolom text_original disimpan untuk audit")

    before = len(df)
    df = df.drop_duplicates(subset=["text"], keep="first")
    log.append({"step": "hapus duplikat persis", "rows_in": before, "rows_out": int(len(df)),
                "note": "subset kolom text setelah pembersihan"})

    before = len(df)
    df["text_norm"] = df["text"].map(normalize_key)
    df = df.drop_duplicates(subset=["text_norm"], keep="first")
    log.append({"step": "hapus duplikat ternormalisasi", "rows_in": before, "rows_out": int(len(df)),
                "note": "huruf, tanda baca, dan spasi diabaikan"})

    before = len(df)
    df = df[df["text_norm"].str.len() >= 5].copy()
    log.append({"step": "buang teks < 5 karakter setelah normalisasi", "rows_in": before,
                "rows_out": int(len(df)), "note": "sisa tanda baca atau potongan kata"})

    df["template_id"] = pd.to_numeric(df["template_id"], errors="coerce").fillna(-1).astype(int)
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce", format="mixed", dayfirst=True, utc=True)
    bad_dates = int(df["created_at"].isna().sum())
    df["channel"] = df["channel"].str.strip().str.lower().replace({"": "tidak diketahui"})

    final = df[["id", "text", "text_original", "intent", "template_id", "channel", "created_at"]]
    final.to_csv(OUT / "dataset_clean.csv", index=False, encoding="utf-8")

    counts = Counter(final["intent"])
    label_map = {label: label for label in CANONICAL}
    (LOG / "label_mapping.json").write_text(json.dumps({
        "canonical_labels": CANONICAL,
        "aliases": LABEL_ALIASES,
        "final_counts": dict(counts),
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    log.append({"step": "parse tanggal dan kanal", "rows_in": int(len(final)),
                "rows_out": int(len(final)), "note": f"{bad_dates} tanggal gagal diparse"})
    (LOG / "cleaning_log.json").write_text(json.dumps({
        "source": str(RAW.relative_to(ROOT)),
        "steps": log,
        "final_rows": int(len(final)),
        "final_class_counts": dict(counts),
        "imbalance_ratio_max_min": round(max(counts.values()) / min(counts.values()), 3),
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = ["# Laporan Pembersihan Data", "",
             f"Masukan: `{RAW.relative_to(ROOT)}` · keluaran: `dataset_clean.csv`", "",
             "## 1. Jejak Langkah", "",
             "| Langkah | Masuk | Keluar | Berkurang | Catatan |", "|---|---|---|---|---|"]
    for entry in log:
        delta = entry["rows_in"] - entry["rows_out"]
        lines.append(f"| {entry['step']} | {entry['rows_in']:,} | {entry['rows_out']:,} | "
                     f"{delta:,} | {entry['note']} |")
    lines += ["", "## 2. Distribusi Kelas Setelah Pembersihan", "",
              "| Intent | Baris |", "|---|---|"]
    for label, count in counts.most_common():
        lines.append(f"| `{label}` | {count:,} |")
    ratio = max(counts.values()) / min(counts.values())
    lines += ["", f"Rasio kelas terbesar/terkecil: **{ratio:.3f}**. "
                  + ("Seimbang (di bawah 1,2) — tidak perlu resampling."
                     if ratio < 1.2 else "Tidak seimbang — perlu penanganan pada tahap pemodelan."),
              "", "## 3. Catatan", "",
              f"- Tanggal gagal diparse: {bad_dates} baris (tetap disimpan, kolom tanggal dikosongkan).",
              "- Kolom `text_original` disimpan agar pengecekan manual tetap bisa dilakukan.",
              "- Pembersihan dilakukan sebelum split; split memakai `src/split.py`.",
              "- Dataset tetap sintetis; tidak ada data pelanggan."]
    (LOG / "quality_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({"rows_final": len(final), "classes": dict(counts),
                      "imbalance": round(ratio, 3)}, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()

"""Pemeriksaan kualitas data mentah."""

from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "dataset_intent_laundry_raw_16k.csv"
OUT = ROOT / "reports" / "logs"
OUT.mkdir(parents=True, exist_ok=True)

CANONICAL = ["pemesanan", "status_pesanan", "harga", "layanan",
             "jam_operasional", "lokasi", "komplain", "sapaan_umum"]
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]")

def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", str(text)).lower()
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&[a-z]+;", " ", text)
    text = re.sub(r"[\u200b-\u200f\u00a0]", " ", text)
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def main() -> None:
    df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
    df["text_norm"] = df["text"].map(normalize)
    df["label_norm"] = df["intent"].str.strip().str.lower().str.replace(r"^label_", "", regex=True)
    df["len_raw"] = df["text"].str.len()
    df["len_norm"] = df["text_norm"].str.len()

    date_shapes = Counter()
    for value in df["created_at"]:
        if "T" in value:
            date_shapes["ISO 8601"] += 1
        elif "/" in value:
            date_shapes["dd/mm/yyyy hh:mm"] += 1
        elif ":" in value:
            date_shapes["yyyy-mm-dd hh:mm:ss"] += 1
        else:
            date_shapes["dd-mm-yyyy"] += 1

    dup_exact = int(df["text"].duplicated().sum())
    dup_norm = int(df["text_norm"].duplicated().sum())
    short = int((df["len_norm"] < 5).sum())
    unknown_labels = sorted(set(df["label_norm"]) - set(CANONICAL))

    summary = {
        "file": str(RAW.relative_to(ROOT)),
        "rows": int(len(df)),
        "columns": list(df.columns),
        "missing_per_column": {c: int((df[c] == "").sum()) for c in df.columns if (df[c] == "").any()},
        "duplicate_text_exact": dup_exact,
        "duplicate_text_normalized": dup_norm,
        "unique_text_exact": int(df["text"].nunique()),
        "unique_text_normalized": int(df["text_norm"].nunique()),
        "text_under_5_chars_after_normalize": short,
        "length_raw": {"min": int(df["len_raw"].min()), "median": float(df["len_raw"].median()),
                       "max": int(df["len_raw"].max())},
        "whitespace_issues": {
            "leading_or_trailing": int((df["text"] != df["text"].str.strip()).sum()),
            "double_space": int(df["text"].str.contains("  ", regex=False).sum()),
            "tab_newline_nbsp": int(df["text"].str.contains(r"[\t\n\u00a0]", regex=True).sum()),
            "zero_width": int(df["text"].str.contains(r"[\u200b-\u200f]", regex=True).sum()),
        },
        "markup_and_symbols": {
            "emoji": int(df["text"].map(lambda t: bool(EMOJI_RE.search(t))).sum()),
            "html_entity_or_tag": int(df["text"].str.contains(r"&[a-z]+;|<[a-z/]", regex=True).sum()),
            "all_caps": int(df["text"].map(lambda t: t.isupper() and any(c.isalpha() for c in t)).sum()),
        },
        "label_audit": {
            "distinct_strings": int(df["intent"].nunique()),
            "distinct_after_normalize": int(df["label_norm"].nunique()),
            "empty": int((df["label_norm"] == "").sum()),
            "not_canonical": int((~df["label_norm"].isin(CANONICAL)).sum()),
            "unknown_values": unknown_labels,
            "top_10": Counter(df["intent"]).most_common(10),
        },
        "channel_values": Counter(df["channel"]).most_common(),
        "date_formats": date_shapes.most_common(),
        "template_id": {"min": int(df["template_id"].astype(int).min()),
                        "max": int(df["template_id"].astype(int).max()),
                        "missing_records": int((df["template_id"].astype(int) < 0).sum())},
    }

    (OUT / "assessing_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "# Laporan Assessing Data Mentah", "",
        f"Berkas: `{summary['file']}` · {summary['rows']:,} baris · {len(summary['columns'])} kolom", "",
        "## 1. Struktur", "",
        "| Kolom | Nilai kosong |", "|---|---|",
    ]
    for col in summary["columns"]:
        lines.append(f"| `{col}` | {summary['missing_per_column'].get(col, 0):,} |")

    lines += ["", "## 2. Duplikasi dan Keunikan", "",
              "| Pemeriksaan | Jumlah |", "|---|---|",
              f"| Duplikat persis | {dup_exact:,} |",
              f"| Duplikat setelah normalisasi | {dup_norm:,} |",
              f"| Teks unik (persis) | {summary['unique_text_exact']:,} |",
              f"| Teks unik (normalisasi) | {summary['unique_text_normalized']:,} |",
              f"| Teks < 5 karakter setelah normalisasi | {short:,} |",
              "", "## 3. Panjang Teks", "",
              f"Min {summary['length_raw']['min']} · median {summary['length_raw']['median']:.0f} · "
              f"maks {summary['length_raw']['max']}", "",
              "## 4. Masalah Penulisan", "",
              "| Masalah | Jumlah baris |", "|---|---|"]
    for key, val in summary["whitespace_issues"].items():
        lines.append(f"| {key} | {val:,} |")
    for key, val in summary["markup_and_symbols"].items():
        lines.append(f"| {key} | {val:,} |")

    lines += ["", "## 5. Audit Label", "",
              f"String unik: {summary['label_audit']['distinct_strings']} → setelah normalisasi "
              f"{summary['label_audit']['distinct_after_normalize']}", "",
              f"Label kosong: {summary['label_audit']['empty']:,} · label tidak kanonik: "
              f"{summary['label_audit']['not_canonical']:,}", "",
              "Nilai label teratas:", "", "| Label | Jumlah |", "|---|---|"]
    for label, count in summary["label_audit"]["top_10"]:
        lines.append(f"| `{label}` | {count:,} |")

    lines += ["", "## 6. Kanal dan Format Tanggal", "",
              "| Kanal | Jumlah |", "|---|---|"]
    for channel, count in summary["channel_values"]:
        lines.append(f"| `{channel or '(kosong)'}` | {count:,} |")
    lines += ["", "| Format tanggal | Jumlah |", "|---|---|"]
    for shape, count in summary["date_formats"]:
        lines.append(f"| {shape} | {count:,} |")

    lines += ["", "## 7. Rencana Penanganan", "",
              "1. Normalisasi representasi: unicode NFKC, hapus zero-width, unescape HTML, hapus tag, emoji.",
              "2. Rapikan whitespace: strip, spasi ganda, tab/newline/NBSP.",
              "3. Case folding untuk pelatihan; simpan kolom teks asli untuk audit.",
              "4. Buang baris dengan teks < 5 karakter setelah normalisasi.",
              "5. Perbaiki label: mapping ke 8 label kanonik, laporkan jumlah per kategori.",
              "6. Deduplikasi bertahap: persis, lalu ternormalisasi.",
              "7. Audit manual 20 baris per kelas setelah pembersihan.",
              "8. Split dilakukan setelah pembersihan, bukan sebelumnya."]
    (OUT / "assessing_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({k: summary[k] for k in ("rows", "duplicate_text_exact",
                                              "duplicate_text_normalized",
                                              "text_under_5_chars_after_normalize")}, indent=2))
    print(f"laporan: {OUT / 'assessing_report.md'}")

if __name__ == "__main__":
    main()

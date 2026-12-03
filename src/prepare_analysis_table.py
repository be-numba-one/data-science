"""Tabel siap analisis: dataset bersih ditambah kolom panjang teks dan tanda tanya."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "processed" / "dataset_clean.csv"
OUT = ROOT / "data" / "processed" / "dataset_analysis_ready.csv"


def main() -> None:
    df = pd.read_csv(SRC)
    df["jumlah_kata"] = df["text"].str.split().str.len()
    df["jumlah_karakter"] = df["text"].str.len()
    df["ada_tanda_tanya"] = df["text"].str.contains(r"\?", regex=True)
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True)
    cols = ["id", "intent", "text", "jumlah_kata", "jumlah_karakter",
            "ada_tanda_tanya", "template_id", "channel", "created_at"]
    df[cols].to_csv(OUT, index=False)
    print(f"{len(df):,} baris -> {OUT}")


if __name__ == "__main__":
    main()

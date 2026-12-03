"""Pembagian data latih, validasi, dan uji per pola kalimat."""

from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "processed" / "dataset_clean.csv"
OUT = ROOT / "reports" / "logs"
SPLITS = ROOT / "data" / "splits"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261014

def main() -> None:
    SPLITS.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CLEAN)
    df["template_id"] = df["template_id"].fillna(-1).astype(int)

    df["group"] = df.apply(
        lambda r: f"{r['intent']}::{r['template_id']}" if r["template_id"] >= 0
        else f"{r['intent']}::tanpa_template", axis=1)

    rng = random.Random(SEED)
    groups = sorted(df["group"].unique())
    rng.shuffle(groups)

    test_groups = groups[: max(1, round(len(groups) * 0.10))]
    val_groups = groups[len(test_groups): len(test_groups) + max(1, round(len(groups) * 0.10))]
    test_mask = df["group"].isin(test_groups)
    val_mask = df["group"].isin(val_groups) & ~test_mask
    train_mask = ~(test_mask | val_mask)

    frames = {"train": df[train_mask], "val": df[val_mask], "test": df[test_mask]}
    for name, frame in frames.items():
        drop_cols = [c for c in ("group", "text_norm") if c in frame.columns]
        frame.drop(columns=drop_cols).to_csv(SPLITS / f"{name}.csv", index=False, encoding="utf-8")

    overlaps = {
        "train_val_templates": len(set(frames["train"]["group"]) & set(frames["val"]["group"])),
        "train_test_templates": len(set(frames["train"]["group"]) & set(frames["test"]["group"])),
        "val_test_templates": len(set(frames["val"]["group"]) & set(frames["test"]["group"])),
    }
    assert overlaps["train_test_templates"] == 0, "kebocoran template train/test"

    text_sets = {name: set(frame["text"]) for name, frame in frames.items()}
    text_overlap = {
        "train_test": len(text_sets["train"] & text_sets["test"]),
        "train_val": len(text_sets["train"] & text_sets["val"]),
        "val_test": len(text_sets["val"] & text_sets["test"]),
    }
    assert text_overlap["train_test"] == 0, "ada teks identik di train dan test"

    summary = {
        "source": str(CLEAN.relative_to(ROOT)),
        "seed": SEED,
        "policy": "grouped by template_id (template test tidak muncul di train)",
        "sizes": {name: int(len(frame)) for name, frame in frames.items()},
        "class_counts": {name: dict(Counter(frame["intent"])) for name, frame in frames.items()},
        "template_overlap": overlaps,
        "text_overlap": text_overlap,
        "templates": {"total": len(groups), "test": len(test_groups), "val": len(val_groups)},
        "rows_without_template": int((df["template_id"] < 0).sum()),
    }
    (OUT / "split_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False),
                                            encoding="utf-8")

    lines = ["# Ringkasan Split Data", "",
             f"Sumber: `{summary['source']}` · kebijakan: {summary['policy']}", "",
             "| Split | Baris | Template |", "|---|---|---|",
             f"| train | {len(frames['train']):,} | {len(set(frames['train']['group']))} |",
             f"| val | {len(frames['val']):,} | {len(set(frames['val']['group']))} |",
             f"| test | {len(frames['test']):,} | {len(set(frames['test']['group']))} |",
             "", "Verifikasi kebocoran:",
             f"- Template yang muncul di train dan test: **{overlaps['train_test_templates']}**",
             f"- Teks identik di train dan test: **{text_overlap['train_test']}**",
             f"- Baris tanpa template (masuk train): {summary['rows_without_template']}", "",
             "Distribusi kelas per split:", "", "| Intent | Train | Val | Test |", "|---|---|---|---|"]
    labels = sorted(set(df["intent"]))
    for label in labels:
        row = [summary["class_counts"][s].get(label, 0) for s in ("train", "val", "test")]
        lines.append(f"| `{label}` | {row[0]:,} | {row[1]:,} | {row[2]:,} |")
    (OUT / "split_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({"sizes": summary["sizes"], "overlap": overlaps,
                      "text_overlap": text_overlap}, indent=2))

if __name__ == "__main__":
    main()

"""Pembuat data mentah 16.000 baris dengan cacat terkontrol."""

from __future__ import annotations

import collections
import csv
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intent_templates import generate, normalize

SEED = 20261014
TOTAL = 16_000
BASE_ROWS = 10_496
JUNK_ROWS = 400
OUT_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"

EMOJI = ["🙏", "😊", "🙏🏻", "👍", "😭", "🔥", "✨", "😅", "🥺", "💚"]
JUNK = ["", " ", "?", "min", "p", "0", "...", "test", "-", "kak", "halo?", "wa"]
CHANNELS = ["wa", "WhatsApp", "WA", "Whatsapp", "wa business", "chat", "WhatsApp Business", ""]
DATE_FORMATS = [
    "{y}-{m:02d}-{d:02d} {H:02d}:{M:02d}:{S:02d}",
    "{d:02d}/{m:02d}/{y} {H:02d}:{M:02d}",
    "{d:02d}-{m:02d}-{y}",
    "{y}-{m:02d}-{d:02d}T{H:02d}:{M:02d}:{S:02d}+07:00",
]

TYPO_SWAPS = [("ng", "n"), ("gk", "g"), ("y", "i"), ("u", "o"), ("a", "e")]

def mutate_case(text: str, rng: random.Random) -> str:
    roll = rng.random()
    if roll < 0.04:
        return text.upper()
    if roll < 0.10:
        return text.title()
    if roll < 0.14:
        return text.capitalize()
    return text

def mutate_surface(text: str, rng: random.Random) -> str:
    if rng.random() < 0.18:
        text = " " + text
    if rng.random() < 0.12:
        text = text + " "
    if rng.random() < 0.10:
        text = text.replace(" ", "  ", 1)
    if rng.random() < 0.08:
        text = text + rng.choice([".", "..", "!", "??", " ,", " ~"])
    if rng.random() < 0.09:
        text = text + " " + rng.choice(EMOJI)
    if rng.random() < 0.05:
        text = text.replace("&", "&amp;", 1)
    if rng.random() < 0.04:
        text = text + "<br>"
    if rng.random() < 0.04:
        text = text.replace(" ", "\u00a0", 1)
    if rng.random() < 0.03:
        text = text[:3] + "\u200b" + text[3:]
    if rng.random() < 0.03 and " " in text:
        cut = text.rfind(" ")
        text = text[:cut] + "\n" + text[cut + 1:]
    if rng.random() < 0.10 and len(text) > 12:
        a, b = rng.sample(TYPO_SWAPS, 1)[0]
        text = text.replace(a, b, 1)
    if rng.random() < 0.02:
        text = re.sub(r"\s+", " ", text).replace("kak", "kk", 1)
    return text

def mutate_label(label: str, rng: random.Random) -> str:
    roll = rng.random()
    if roll < 0.025:
        return ""
    if roll < 0.055:
        return label.upper()
    if roll < 0.085:
        return label.capitalize()
    if roll < 0.105:
        return label + " "
    if roll < 0.12:
        return label + rng.choice(["a", "n", "s"])
    if roll < 0.13:
        return "label_" + label
    return label

def make_dates(rng: random.Random, n: int) -> list[str]:
    out = []
    for _ in range(n):
        y, m, d = 2026, rng.randint(9, 11), rng.randint(1, 28)
        H, M, S = rng.randint(7, 20), rng.randint(0, 59), rng.randint(0, 59)
        fmt = rng.choice(DATE_FORMATS)
        out.append(fmt.format(y=y, m=m, d=d, H=H, M=M, S=S))
    return out

def build() -> tuple[list[dict[str, str]], dict[str, object]]:
    rng = random.Random(SEED)
    base = generate(BASE_ROWS, SEED)

    rows: list[dict[str, object]] = []
    for text, intent, tid in base:
        rows.append({"text": mutate_case(mutate_surface(text, rng), rng), "intent": intent,
                     "template_id": tid})

    dup_needed = TOTAL - BASE_ROWS - JUNK_ROWS
    for _ in range(dup_needed):
        src = dict(rng.choice(rows))
        if rng.random() < 0.4:
            src["text"] = mutate_case(mutate_surface(src["text"], rng), rng)
        rows.append(src)

    for _ in range(JUNK_ROWS):
        rows.append({"text": rng.choice(JUNK), "intent": rng.choice(["", "sapaan_umum", "lainnya"]),
                     "template_id": -1})

    for row in rows:
        row["intent"] = mutate_label(row["intent"], rng)
        row["channel"] = rng.choice(CHANNELS)

    rng.shuffle(rows)
    dates = make_dates(rng, len(rows))
    ids = [f"msg_{i:06d}" for i in range(1, len(rows) + 1)]
    out = [
        {"id": i, "text": r["text"], "intent": r["intent"], "channel": r["channel"],
         "created_at": d, "template_id": r["template_id"]}
        for i, r, d in zip(ids, rows, dates)
    ]

    profile = profile_of(out)
    return out, profile

def profile_of(rows: list[dict[str, object]]) -> dict[str, object]:
    texts = [r["text"] for r in rows]
    labels = [r["intent"] for r in rows]
    norm = [normalize(t) for t in texts]
    label_counter = collections.Counter(labels)
    return {
        "rows": len(rows),
        "exact_duplicate_texts": len(texts) - len(set(texts)),
        "near_duplicate_normalized": len(norm) - len(set(norm)),
        "empty_or_under_5_chars": sum(1 for t in texts if len(t.strip()) < 5),
        "has_leading_or_trailing_space": sum(1 for t in texts if t != t.strip()),
        "has_double_space": sum(1 for t in texts if "  " in t),
        "has_tab_newline_or_nbsp": sum(1 for t in texts if any(c in t for c in "\t\n\u00a0")),
        "has_zero_width": sum(1 for t in texts if "\u200b" in t),
        "has_emoji": sum(1 for t in texts if any(ch in t for ch in EMOJI)),
        "has_html_entity_or_tag": sum(1 for t in texts if "&amp;" in t or "<br>" in t),
        "all_caps_rows": sum(1 for t in texts if t and t.upper() == t and any(c.isalpha() for c in t)),
        "labels_empty": label_counter.get("", 0),
        "labels_not_canonical": sum(v for k, v in label_counter.items() if k not in
                                    {"pemesanan", "status_pesanan", "harga", "layanan",
                                     "jam_operasional", "lokasi", "komplain", "sapaan_umum"}),
        "distinct_label_strings": len(label_counter),
        "distinct_channels": len(set(r["channel"] for r in rows)),
        "distinct_date_formats": len(set(
            "iso" if "T" in r["created_at"] else ("slash" if "/" in r["created_at"]
             else ("dash" if "-" in r["created_at"] and ":" in r["created_at"] else "dateonly"))
            for r in rows)),
        "top_label_strings": label_counter.most_common(6),
    }

def main() -> None:
    rows, profile = build()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / "dataset_intent_laundry_raw_16k.csv"
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["id", "text", "intent", "channel", "created_at", "template_id"])
        writer.writeheader()
        writer.writerows(rows)

    (OUT_DIR / "raw_profile.json").write_text(
        json.dumps(profile, indent=2, ensure_ascii=False), encoding="utf-8")

    assert len(rows) == TOTAL, f"expected {TOTAL} rows, got {len(rows)}"
    assert profile["exact_duplicate_texts"] > 2000, "not dirty enough: check duplicate injection"
    print(json.dumps(profile, indent=2, ensure_ascii=False))
    print(f"\nwrote {path} ({path.stat().st_size:,} bytes)")

if __name__ == "__main__":
    main()

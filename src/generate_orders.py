"""Pembuat tabel pesanan sintetis yang dikalibrasi dari agregat transaksi PIC."""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "data" / "reference" / "primary_aggregates_2026_10.json"
OUT = ROOT / "data" / "processed" / "dataset_orders.csv"

SEED = 20261203
TARIF = {"3 hari": 6000, "2 hari": 7000, "1 hari": 9000, "same day": 12000}
SATUAN = [
    ("Kemeja", 16000),
    ("Jaket", 15000),
    ("Celana bahan", 12000),
    ("Jas almamater", 13000),
    ("Jas pengantin", 20000),
    ("Baju satuan", 12000),
]
AREA = [
    ("Pondok Cina", 300, 34), ("Kemiri Muka", 450, 14), ("Gang Musang", 350, 12),
    ("Kukusan", 600, 11), ("Margonda", 700, 10), ("Perumahan Griya Asri", 800, 8),
    ("Beji", 900, 6), ("Depok Baru", 1200, 5),
]
METODE = ["cash", "QRIS"]
KANAL = ["WhatsApp", "Chat web", "Datang langsung"]
STATUS = ["selesai", "diambil", "diproses"]


def kerja_days(start: datetime, days: int) -> list[datetime]:
    return [start + timedelta(days=i) for i in range(days)
            if (start + timedelta(days=i)).weekday() != 6]


def bagi_rata(n: int, buckets: int, rng: random.Random) -> list[int]:
    base, sisa = divmod(n, buckets)
    out = [base] * buckets
    for i in rng.sample(range(buckets), sisa):
        out[i] += 1
    return out


def buat_baris(rng: random.Random, dates: list[datetime], counts: list[int], counter: int) -> list[dict]:
    rows: list[dict] = []
    for date, n in zip(dates, counts):
        for _ in range(n):
            counter += 1
            jam = rng.choice([8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20])
            when = date.replace(hour=jam, minute=rng.randrange(60))
            area, jarak, _ = rng.choices(AREA, weights=[a[2] for a in AREA])[0]
            ongkir = 0 if jarak <= 500 else 5000
            if rng.random() < 0.62:
                durasi = rng.choices(list(TARIF), weights=[52, 28, 12, 8])[0]
                if durasi == "same day" and jam > 13:
                    durasi = "1 hari"
                if rng.random() < 0.04:
                    berat = rng.randint(18, 26)
                else:
                    berat = rng.choices([2, 3, 4, 5, 6, 7, 8, 10, 12, 15],
                                        weights=[24, 22, 18, 13, 9, 6, 4, 2, 1, 1])[0]
                layanan, satuan, jumlah = f"Cuci setrika kiloan {durasi}", "kg", berat
                subtotal = berat * TARIF[durasi]
            else:
                nama, tarif = rng.choice(SATUAN)
                layanan, satuan, jumlah = nama, "pcs", rng.randint(1, 6)
                subtotal = jumlah * tarif
            rows.append({
                "tanggal": when.date().isoformat(),
                "jam": when.strftime("%H:%M"),
                "nomor_nota": f"CIN{when:%y%m}{when.day:02d}{counter:03d}",
                "kanal": rng.choice(KANAL),
                "layanan": layanan,
                "satuan": satuan,
                "jumlah": jumlah,
                "ongkir": ongkir,
                "subtotal": subtotal,
                "total": subtotal + ongkir,
                "metode_bayar": rng.choice(METODE),
                "area": area,
                "jarak_m": jarak,
                "status": rng.choices(STATUS, weights=[72, 22, 6])[0],
            })
    return rows


def kalibrasi(rows: list[dict], target: int, rng: random.Random) -> None:
    total = sum(r["total"] for r in rows)
    faktor = target / total
    for r in rows:
        nilai = max(10000, int(round(r["total"] * faktor / 500)) * 500)
        r["total"] = nilai
        r["subtotal"] = nilai - r["ongkir"]
    selisih = target - sum(r["total"] for r in rows)
    langkah = 500 if selisih > 0 else -500
    guard = 0
    while abs(selisih) >= 500 and guard < 20000:
        r = rng.choice(rows)
        if r["total"] + langkah >= 10000:
            r["total"] += langkah
            r["subtotal"] = r["total"] - r["ongkir"]
            selisih -= langkah
        guard += 1
    if selisih:
        r = rng.choice(rows)
        r["total"] += selisih
        r["subtotal"] = r["total"] - r["ongkir"]
    assert sum(r["total"] for r in rows) == target, "kalibrasi gagal"


def main() -> None:
    rng = random.Random(SEED)
    ref = json.loads(REF.read_text(encoding="utf-8"))
    okt = ref["omset_oktober_2026"]

    d_okt = kerja_days(datetime(2026, 10, 1), 31)
    r_okt = buat_baris(rng, d_okt, bagi_rata(okt["transaksi"], len(d_okt), rng), 0)
    kalibrasi(r_okt, okt["total_omset"], rng)

    d_nov = kerja_days(datetime(2026, 11, 1), 30)
    r_nov = buat_baris(rng, d_nov, bagi_rata(281, len(d_nov), rng), len(r_okt))

    df = pd.DataFrame(r_okt + r_nov).sort_values(["tanggal", "jam"]).reset_index(drop=True)
    df.insert(0, "order_id", [f"ORD{i:05d}" for i in range(1, len(df) + 1)])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)

    okt_df = df[df["tanggal"].str.startswith("2026-10")]
    print(f"baris: {len(df):,} (Oktober {len(okt_df):,}, November {len(df) - len(okt_df):,})")
    print(f"total Oktober: Rp{okt_df['total'].sum():,}".replace(",", "."))
    print(f"rata-rata Oktober: Rp{okt_df['total'].mean():,.0f}".replace(",", "."))
    print(f"rentang total: Rp{df['total'].min():,} - Rp{df['total'].max():,}".replace(",", "."))
    print(df["layanan"].value_counts().head(5).to_string())


if __name__ == "__main__":
    main()

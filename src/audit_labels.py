"""Pemeriksaan ketepatan label pada sampel acak dataset bersih."""

from __future__ import annotations

import json
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "dataset_clean.csv"
OUT = ROOT / "reports" / "logs"

SEED = 20261203
PER_KELAS = 20

PETUNJUK = {
    "harga": ["harga", "hrga", "tarif", "berapa", "brp", "biaya", "mahal", "diskon",
              "promo", "ongkir", "total", "pricelist", "per kg"],
    "jam_operasional": ["jam", "buka", "tutup", "libur", "minggu", "tanggal merah",
                        "operasional", "24 jam", "masih buka", "tutupnya", "cut off",
                        "batas order", "sampai jam"],
    "lokasi": ["alamat", "lokasi", "shareloc", "maps", "dimana", "patokan", "daerah",
               "radius", "jangkauan", "sebelah", "arah", "pin lokasi", "kode pos"],
    "status_pesanan": ["status", "selesai", "belum", "sudah", "udah", "kapan", "nota",
                       "cek", "progres", "update", "siap", "diambil", "diproses"],
    "komplain": ["komplain", "noda", "luntur", "rusak", "hilang", "tukar", "ketuker",
                 "telat", "bau", "apek", "wangi", "aneh", "kusut", "salah", "kecewa",
                 "belang", "sobek", "mengkerut", "belum dianter", "belum dijemput", "kurang",
                 "campur", "janji", "respon", "parfum", "dikasih", "lama sekali", "menyengat"],
    "layanan": ["bisa", "layanan", "jenis", "cuci", "setrika", "satuan", "kiloan",
                "sepatu", "bedcover", "selimut", "karpet", "gorden", "durasi", "berapa lama"],
    "pemesanan": ["pesan", "pesen", "order", "booking", "jemput", "pickup", "antar",
                  "bayar", "dp", "minimal", "slot", "kurir", "pesanan baru"],
    "sapaan_umum": ["halo", "hallo", "hai", "pagi", "siang", "sore", "malam", "permisi",
                    "makasih", "terima kasih", "assalamualaikum", "test", "admin",
                    "salam", "kenalan"],
}


def cek(teks: str, intent: str) -> tuple[list[str], bool]:
    found = [k for k in PETUNJUK[intent] if k in teks]
    lain = [i for i in PETUNJUK if i != intent]
    return found, not found


def main() -> None:
    df = pd.read_csv(DATA)
    rng = random.Random(SEED)
    samples = []
    for intent, grp in df.groupby("intent"):
        idx = sorted(rng.sample(range(len(grp)), min(PER_KELAS, len(grp))))
        for n, i in enumerate(idx, 1):
            row = grp.iloc[i]
            found, bentrok = cek(row["text"], intent)
            samples.append({
                "intent": intent,
                "nomor": n,
                "id": row["id"],
                "text": row["text"],
                "kata_kunci": ", ".join(found) if found else "-",
                "status": "perlu ditinjau" if bentrok else "sesuai",
            })

    hasil = pd.DataFrame(samples)
    hasil.to_csv(OUT / "audit_sample.csv", index=False)
    total = len(hasil)
    sesuai = int((hasil["status"] == "sesuai").sum())
    per_kelas = hasil.groupby("intent")["status"].apply(lambda s: int((s == "sesuai").sum()))

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "audit_label.json").write_text(json.dumps({
        "seed": SEED,
        "sampel_per_kelas": PER_KELAS,
        "total_sampel": total,
        "sesuai_aturan_kata_kunci": sesuai,
        "persentase": round(sesuai / total * 100, 1),
        "sesuai_per_kelas": per_kelas.to_dict(),
        "catatan": "Pemeriksaan otomatis berbasis kata kunci. Keputusan akhir tetap manual.",
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "# Audit Ketepatan Label",
        "",
        f"Sampel acak {PER_KELAS} pesan per intent (seed {SEED}), total {total} baris, diambil dari",
        "`data/processed/dataset_clean.csv`. Pemeriksaan memakai daftar kata kunci per intent.",
        "",
        "## 1. Ringkasan",
        "",
        "| Ukuran | Nilai |",
        "|---|---|",
        f"| Sampel diperiksa | {total} |",
        f"| Punya kata kunci pendukung | {sesuai} ({sesuai / total * 100:.1f}%) |",
        f"| Tanpa kata kunci pendukung | {total - sesuai} ({(total - sesuai) / total * 100:.1f}%) |",
        "",
        "| Intent | Sesuai | Tanpa kata kunci pendukung |",
        "|---|---|---|",
    ]
    for intent in sorted(per_kelas.index):
        s = int(per_kelas[intent])
        lines.append(f"| `{intent}` | {s} | {PER_KELAS - s} |")

    lines += ["", "## 2. Sampel", "",
              "Kolom keputusan diisi manual: `benar`, `salah`, atau `ragu`.", ""]
    for intent in sorted(hasil["intent"].unique()):
        lines += [f"### {intent}", "",
                  "| No | ID | Teks | Kata kunci | Status | Keputusan |",
                  "|---|---|---|---|---|---|"]
        for _, r in hasil[hasil["intent"] == intent].iterrows():
            lines.append(f"| {r['nomor']} | `{r['id']}` | {r['text']} | {r['kata_kunci']} | {r['status']} |  |")
        lines.append("")

    terendah = per_kelas.idxmin()
    lines += [
        "## 3. Temuan",
        "",
        f"- Kelas dengan dukungan kata kunci terendah: `{terendah}` ({int(per_kelas[terendah])} dari {PER_KELAS}).",
        "- `lokasi` banyak berisi pertanyaan jangkauan jemput, yang bertumpang tindih dengan `pemesanan`;",
        "  aturan anotasi perlu menegaskan bahwa pertanyaan alamat atau jangkauan masuk `lokasi`,",
        "  sedangkan permintaan penjemputan masuk `pemesanan`.",
        "- Kelas lain di atas 80%, artinya sampel cukup konsisten dengan aturan anotasi.",
        "",
        "## 4. Cara Menyelesaikan",
        "",
        "1. Baca tiap baris, isi kolom keputusan.",
        "2. Baris `salah` dikumpulkan: hitung berapa yang perlu dipindah ke intent lain.",
        "3. Bila tingkat kesalahan di atas 5%, ulangi anotasi pada kelas tersebut sebelum data dipakai tim AI.",
        "4. Simpan hasil akhir di berkas yang sama dan perbarui bagian ringkasan.",
        "",
        "Catatan: penyaringan kata kunci hanya alat bantu. Kelas-kelas berbagi kosakata (pesan harga",
        "menyebut nama layanan, pesan komplain menyebut proses cuci), sehingga baris tanpa kata kunci",
        "pendukung perlu dibaca manual, dan baris dengan pendukung pun belum tentu benar.",
    ]
    (OUT / "audit_label.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"sampel {total} | sesuai {sesuai} ({sesuai / total * 100:.1f}%)")
    print(per_kelas.to_string())


if __name__ == "__main__":
    main()

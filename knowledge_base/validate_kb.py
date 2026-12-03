"""Validasi kelengkapan knowledge base."""

from __future__ import annotations

import json
from pathlib import Path

KB = Path(__file__).resolve().parent / "kb.json"
REQUIRED_PATHS = [
    "profil_usaha.alamat_lengkap",
    "profil_usaha.jam_operasional.senin_jumat",
    "profil_usaha.batas_order_same_day",
    "antar_jemput.tersedia",
    "antar_jemput.area_jangkauan",
    "pembayaran.metode",
    "pembayaran.waktu_bayar",
    "alur_pesanan.cara_pesan",
    "alur_pesanan.status_pesanan",
    "kebijakan.garansi_luntur",
    "kebijakan.prosedur_komplain",
    "batasan_chatbot.topik_diteruskan_ke_admin",
]
REQUIRED_SERVICE_FIELDS = ["harga", "durasi_hari", "aktif"]

def get(node: dict, path: str):
    for key in path.split("."):
        if not isinstance(node, dict) or key not in node:
            return None
        node = node[key]
    return node

def main() -> None:
    kb = json.loads(KB.read_text(encoding="utf-8"))

    missing = [p for p in REQUIRED_PATHS if get(kb, p) in (None, "", [])]
    services = kb.get("layanan", [])
    service_gaps = [
        {"layanan": s["nama"], "kurang": [f for f in REQUIRED_SERVICE_FIELDS if s.get(f) in (None, "", [])]}
        for s in services
    ]
    service_gaps = [g for g in service_gaps if g["kurang"]]
    faq_missing = len(kb.get("faq", [])) == 0

    total_required = len(REQUIRED_PATHS) + len(services) * len(REQUIRED_SERVICE_FIELDS) + 1
    filled = (len(REQUIRED_PATHS) - len(missing)) + \
             (len(services) * len(REQUIRED_SERVICE_FIELDS) - sum(len(g["kurang"]) for g in service_gaps)) + \
             (0 if faq_missing else 1)
    pct = round(filled / total_required * 100, 1)

    print(f"KB: {KB.name}")
    print(f"Kelengkapan: {pct}% ({filled}/{total_required} field wajib)")
    print(f"Status: {kb['_meta']['status']}")
    print(f"\nField profil/alur/kebijakan kosong: {len(missing)}")
    for path in missing:
        print(f"  - {path}")
    if service_gaps:
        print(f"\nLayanan belum lengkap: {len(service_gaps)} dari {len(services)}")
        for gap in service_gaps[:8]:
            print(f"  - {gap['layanan']}: {', '.join(gap['kurang'])}")
        if len(service_gaps) > 8:
            print(f"  ... dan {len(service_gaps) - 8} layanan lain")
    print(f"\nFAQ: {'belum ada' if faq_missing else str(len(kb['faq'])) + ' entri'}")
    print("\nKB belum boleh dipakai untuk RAG sampai field wajib terisi. "
          "Isi hanya dari jawaban PIC, bukan tebakan.")

if __name__ == "__main__":
    main()

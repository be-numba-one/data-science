"""Dashboard penjelajah data Cinta Laundry (Streamlit)."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
ORDERS = ROOT / "data" / "processed" / "dataset_orders.csv"
INTENTS = ROOT / "data" / "processed" / "dataset_analysis_ready.csv"
AGG = ROOT / "data" / "reference" / "primary_aggregates_2026_10.json"

st.set_page_config(page_title="Data Science — Cinta Laundry", page_icon="🧺", layout="wide")


@st.cache_data
def load_orders() -> pd.DataFrame:
    df = pd.read_csv(ORDERS, parse_dates=["tanggal"])
    df["bulan"] = df["tanggal"].dt.strftime("%Y-%m")
    return df


@st.cache_data
def load_intents() -> pd.DataFrame:
    df = pd.read_csv(INTENTS)
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True)
    return df


@st.cache_data
def load_agg() -> dict:
    return json.loads(AGG.read_text(encoding="utf-8"))


def rupiah(value: float) -> str:
    return "Rp" + f"{value:,.0f}".replace(",", ".")


def tab_pesanan() -> None:
    agg = load_agg()["omset_oktober_2026"]
    orders = load_orders()

    st.caption(
        "Angka acuan Oktober 2026 berasal dari laporan transaksi PIC (data primer). "
        "Bagian di bawah ini hanya simulasi. Jumlah baris Oktober mengikuti jumlah transaksi PIC; omzet simulasinya berbeda."
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Transaksi acuan (Okt 2026)", f"{agg['transaksi']:,}".replace(",", "."))
    col2.metric("Omset acuan", rupiah(agg["total_omset"]))
    col3.metric("Rata-rata transaksi", rupiah(agg["nominal_rata_rata"]))
    col4.metric("Pelanggan unik (acuan)", f"{agg['pelanggan_unik']}")

    st.divider()
    bulan = st.multiselect("Bulan", sorted(orders["bulan"].unique()), default=sorted(orders["bulan"].unique()))
    layanan = st.multiselect("Layanan", sorted(orders["layanan"].unique()))
    area = st.multiselect("Area", sorted(orders["area"].unique()))

    view = orders[orders["bulan"].isin(bulan)]
    if layanan:
        view = view[view["layanan"].isin(layanan)]
    if area:
        view = view[view["area"].isin(area)]

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Pesanan", f"{len(view):,}".replace(",", "."))
    k2.metric("Omset", rupiah(view["total"].sum()))
    k3.metric("Rata-rata", rupiah(view["total"].mean()) if len(view) else "-")
    k4.metric("Ongkir terkumpul", rupiah(view["ongkir"].sum()))

    kiri, kanan = st.columns(2)
    with kiri:
        st.subheader("Omset per bulan")
        st.bar_chart(view.groupby("bulan")["total"].sum())
        st.subheader("Metode pembayaran")
        st.bar_chart(view["metode_bayar"].value_counts())
    with kanan:
        st.subheader("Layanan terlaris")
        st.bar_chart(view["layanan"].value_counts().head(10))
        st.subheader("Status pesanan")
        st.bar_chart(view["status"].value_counts())

    st.subheader("Omset harian")
    st.line_chart(view.groupby("tanggal")["total"].sum())

    st.subheader("Tabel pesanan")
    st.dataframe(view.sort_values(["tanggal", "jam"], ascending=[False, False]), use_container_width=True, height=380)
    st.download_button("Unduh CSV", view.to_csv(index=False).encode("utf-8"),
                       file_name="pesanan_terfilter.csv", mime="text/csv")


def tab_intent() -> None:
    df = load_intents()
    st.caption("Data intent bersifat sintetis, dibuat oleh tim untuk melatih klasifikasi pesan pelanggan.")

    k1, k2, k3 = st.columns(3)
    k1.metric("Pesan bersih", f"{len(df):,}".replace(",", "."))
    k2.metric("Jumlah intent", df["intent"].nunique())
    k3.metric("Rata-rata kata", f"{df['jumlah_kata'].mean():.1f}")

    intent = st.multiselect("Intent", sorted(df["intent"].unique()), default=sorted(df["intent"].unique()))
    batas_kata = (int(df["jumlah_kata"].min()), int(df["jumlah_kata"].max()))
    kata = st.slider("Panjang pesan (kata)", *batas_kata, value=batas_kata)
    cari = st.text_input("Cari teks", "")

    view = df[df["intent"].isin(intent) & df["jumlah_kata"].between(*kata)]
    if cari:
        view = view[view["text"].str.contains(cari, case=False, na=False, regex=False)]

    kiri, kanan = st.columns(2)
    with kiri:
        st.subheader("Distribusi intent")
        st.bar_chart(view["intent"].value_counts())
    with kanan:
        st.subheader("Rata-rata kata per intent")
        st.bar_chart(view.groupby("intent")["jumlah_kata"].mean())

    st.subheader("Contoh pesan")
    st.dataframe(view[["intent", "text", "jumlah_kata", "template_id", "channel"]]
                 .head(300), use_container_width=True, height=380)
    st.download_button("Unduh CSV", view.to_csv(index=False).encode("utf-8"),
                       file_name="pesan_terfilter.csv", mime="text/csv")


st.title("Cinta Laundry — Data Science")
st.caption("Capstone A26-CS199 · beNumbaOne · Program Asah 2026")

tab1, tab2 = st.tabs(["Pesanan dan omset", "Dataset intent"])
with tab1:
    tab_pesanan()
with tab2:
    tab_intent()

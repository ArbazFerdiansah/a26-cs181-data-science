from __future__ import annotations

from pathlib import Path
import hashlib
import io
import json
import os
import warnings

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from api_connector import extract_records, normalise_daily_records, normalise_transaction_records, request_json

from forecast_engine import (
    DASHBOARD_DATA,
    add_price_scenarios,
    json_records,
    load_model_package,
    make_projection,
    normalise_daily_history,
)

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "templates"

st.set_page_config(
    page_title="Dashboard Gurami Mang Ujang",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# Visual identity: clean, calm teal/sage dashboard, following the supplied HTML.
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
      html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
      .stApp { background: #f6f8f6; color: #172b28; }
      [data-testid="stSidebar"] { background: #eef4f0; border-right: 1px solid #dce7e0; }
      [data-testid="stSidebar"] * { color: #1e3932; }
      .block-container { padding-top: 1.8rem; padding-bottom: 2.5rem; max-width: 1500px; }
      .hero { background: linear-gradient(115deg,#0b5145,#1d8068); color: white;
              padding: 1.35rem 1.55rem; border-radius: 18px; margin-bottom: 1rem; }
      .hero h1 { font-size: 1.55rem; font-weight: 700; margin: 0 0 .25rem 0; color: white; }
      .hero p { margin: 0; color: #d9eee5; font-size: .92rem; }
      .eyebrow { text-transform: uppercase; letter-spacing: .11em; font-size: .68rem;
                 font-weight: 700; color: #b7e0d0; margin-bottom: .38rem; }
      .section-kicker { color: #55766d; font-size: .78rem; font-weight: 700;
                        text-transform: uppercase; letter-spacing: .09em; }
      .subtle { color: #6b827b; font-size: .86rem; }
      .notice { background: #fff8e8; border: 1px solid #f0dfb7; border-left: 4px solid #d9a441;
                color: #705520; padding: .8rem 1rem; border-radius: 10px; margin: .6rem 0 1rem 0; }
      .good-note { background: #eaf5ef; border: 1px solid #d3e8db; color: #245c48;
                   padding: .75rem 1rem; border-radius: 10px; margin: .5rem 0 1rem 0; }
      div[data-testid="stMetric"] { background: white; border: 1px solid #e1eae4;
                  border-radius: 14px; padding: 15px 16px; box-shadow: 0 2px 8px rgba(21,60,48,.035); }
      div[data-testid="stMetricLabel"] { color: #668078; font-weight: 600; }
      div[data-testid="stMetricValue"] { color: #123f35; font-weight: 700; }
      div[data-testid="stMetricDelta"] { font-size: .78rem; }
      .source-pill { display:inline-block; background:#e3f1eb; color:#17634f;
                     border-radius:999px; padding:.22rem .6rem; font-size:.74rem; font-weight:700; }
      .stTabs [data-baseweb="tab"] { font-weight: 600; }
      div[data-testid="stDataFrame"] { border: 1px solid #e3eae5; border-radius: 10px; overflow: hidden; }
      .small-foot { color:#7d9189; font-size:.75rem; margin-top:1.5rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def money(value: float | int | None, compact: bool = False) -> str:
    if value is None or pd.isna(value):
        return "—"
    value = float(value)
    if compact:
        if abs(value) >= 1_000_000:
            return f"Rp{value / 1_000_000:,.2f} jt".replace(",", "X").replace(".", ",").replace("X", ".")
        if abs(value) >= 1_000:
            return f"Rp{value / 1_000:,.1f} rb".replace(",", "X").replace(".", ",").replace("X", ".")
    return "Rp" + f"{value:,.0f}".replace(",", ".")


def number(value: float | int | None, digits: int = 1) -> str:
    if value is None or pd.isna(value):
        return "—"
    return f"{float(value):,.{digits}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def load_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(DASHBOARD_DATA / name)


@st.cache_data(show_spinner=False)
def default_history() -> pd.DataFrame:
    return pd.read_csv(DASHBOARD_DATA / "riwayat_harian_penjualan_stok_sintetis.csv")


@st.cache_data(show_spinner=False)
def default_model_metrics() -> pd.DataFrame:
    return pd.read_csv(DASHBOARD_DATA / "evaluasi_model_permintaan_7_14_21_28_hari.csv")


def current_history() -> pd.DataFrame:
    uploaded = st.session_state.get("uploaded_history")
    if uploaded is not None:
        return uploaded.copy()
    return default_history().copy()


def current_transactions() -> pd.DataFrame | None:
    uploaded = st.session_state.get("uploaded_transactions")
    return uploaded.copy() if uploaded is not None else None


def read_transaction_upload(file) -> pd.DataFrame:
    df = pd.read_csv(file)
    df.columns = [str(c).strip().lower() for c in df.columns]
    if "periode" not in df.columns:
        if "tanggal" in df.columns or "tanggal_transaksi" in df.columns:
            col = "tanggal" if "tanggal" in df.columns else "tanggal_transaksi"
            date = pd.to_datetime(df[col], errors="coerce")
            df["periode"] = date.dt.strftime("%Y-%m")
        else:
            raise ValueError("CSV transaksi wajib memiliki kolom 'periode' atau 'tanggal'.")
    required = ["jumlah_ekor", "berat_kg", "uang_masuk_rp"]
    for col in required:
        if col not in df.columns:
            df[col] = np.nan
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["periode"] = df["periode"].astype(str).str.slice(0, 7)
    df = df[df["periode"].str.match(r"^\d{4}-\d{2}$", na=False)].copy()
    if df.empty:
        raise ValueError("Tidak ada nilai periode valid dengan format YYYY-MM.")
    if "id_penjualan" not in df.columns:
        df["id_penjualan"] = [f"UPLOAD-{i + 1:04d}" for i in range(len(df))]
    if "harga_per_kg_rp" not in df.columns:
        df["harga_per_kg_rp"] = np.nan
    df["harga_per_kg_rp"] = pd.to_numeric(df["harga_per_kg_rp"], errors="coerce")
    missing_price = df["harga_per_kg_rp"].isna() & df["berat_kg"].gt(0) & df["uang_masuk_rp"].notna()
    df.loc[missing_price, "harga_per_kg_rp"] = (
        df.loc[missing_price, "uang_masuk_rp"] / df.loc[missing_price, "berat_kg"]
    )
    return df


def make_primary_summary(upload: pd.DataFrame | None) -> tuple[pd.DataFrame, pd.DataFrame, bool]:
    if upload is None:
        summary = load_csv("ringkasan_penjualan_primer.csv")
        dist = load_csv("distribusi_berat_primer.csv")
        return summary, dist, False

    rows = []
    for period, group in upload.groupby("periode", sort=True):
        def count_present(column: str) -> int:
            return int(group[column].notna().sum()) if column in group else 0
        rows.append({
            "periode": period,
            "transaksi": len(group),
            "total_ekor": group["jumlah_ekor"].sum(min_count=1),
            "transaksi_ada_ekor": count_present("jumlah_ekor"),
            "total_kg": group["berat_kg"].sum(min_count=1),
            "transaksi_ada_berat": count_present("berat_kg"),
            "total_uang_rp": group["uang_masuk_rp"].sum(min_count=1),
            "transaksi_ada_uang": count_present("uang_masuk_rp"),
            "rata_ekor_per_transaksi": group["jumlah_ekor"].mean(),
            "median_ekor_per_transaksi": group["jumlah_ekor"].median(),
            "rata_kg_per_transaksi": group["berat_kg"].mean(),
            "median_kg_per_transaksi": group["berat_kg"].median(),
            "rata_uang_per_transaksi_rp": group["uang_masuk_rp"].mean(),
            "median_uang_per_transaksi_rp": group["uang_masuk_rp"].median(),
        })
    summary = pd.DataFrame(rows)
    bands = ["<1 kg", "1–<2 kg", "2–<3 kg", "3–<5 kg", "≥5 kg"]
    bins = [-np.inf, 1, 2, 3, 5, np.inf]
    dist_rows = []
    for period, group in upload.groupby("periode", sort=True):
        cat = pd.cut(group["berat_kg"], bins=bins, labels=bands, right=False)
        counts = cat.value_counts().reindex(bands, fill_value=0)
        dist_rows.append({"periode": period, **counts.to_dict()})
    dist = pd.DataFrame(dist_rows)
    return summary, dist, True


def add_hero() -> None:
    st.markdown(
        "<div class='hero'><div class='eyebrow'>Business intelligence · Data science</div>"
        "<h1>Gurami Mang Ujang</h1>"
        "<p>Dasbor penjualan, pemantauan stok, dan estimasi permintaan untuk membantu keputusan usaha.</p></div>",
        unsafe_allow_html=True,
    )


def show_page_title(title: str, subtitle: str = "") -> None:
    st.title(title)
    if subtitle:
        st.caption(subtitle)


def show_source_notice(source_label: str, text: str) -> None:
    st.markdown(
        f"<div class='notice'><b>{source_label}</b><br>{text}</div>",
        unsafe_allow_html=True,
    )


def page_book_results() -> None:
    show_page_title("Hasil Buku 2026", "Rekapitulasi transaksi dari catatan buku penjualan UMKM.")
    transactions = current_transactions()
    summary, distribution, uploaded = make_primary_summary(transactions)
    source_label = st.session_state.get("transaction_source_label", "Data primer · buku penjualan UMKM")
    if uploaded:
        st.markdown(f"<span class='source-pill'>{source_label}</span>", unsafe_allow_html=True)
        st.caption("Angka dihitung ulang dari CSV yang diunggah pada sesi ini.")
    else:
        show_source_notice(
            "DATA PRIMER UMKM · REKAP NOTEBOOK",
            "Angka berikut berasal dari rekap 72 transaksi pada buku Februari dan Juni 2026. "
            "File mentah per transaksi tidak tersedia dalam paket unggahan, sehingga dashboard "
            "tidak membuat ulang baris transaksi yang tidak ada.",
        )

    period_options = ["Semua periode"] + summary["periode"].astype(str).tolist()
    selected_period = st.selectbox("Filter periode", period_options, key="book_period")
    shown = summary if selected_period == "Semua periode" else summary[summary["periode"].astype(str) == selected_period]
    txn = int(shown["transaksi"].sum())
    cash = shown["total_uang_rp"].sum(min_count=1)
    fish = shown["total_ekor"].sum(min_count=1)
    kg = shown["total_kg"].sum(min_count=1)
    if uploaded:
        complete_fields = int(transactions.loc[
            transactions["periode"].isin(shown["periode"]),
            ["jumlah_ekor", "berat_kg", "uang_masuk_rp"],
        ].notna().all(axis=1).sum())
    else:
        # Notebook reports 62 fully filled transaction rows out of 72.
        complete_fields = 62 if selected_period == "Semua periode" else (28 if selected_period == "2026-02" else 34)
    completeness = 100 * complete_fields / txn if txn else np.nan

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jumlah transaksi", f"{txn:,}".replace(",", "."))
    c2.metric("Uang masuk", money(cash, compact=True))
    c3.metric("Ikan terjual", f"{number(fish, 0)} ekor", f"± {number(kg, 1)} kg tercatat")
    c4.metric("Kelengkapan transaksi", f"{number(completeness, 1)}%", f"{txn - complete_fields} transaksi perlu dilengkapi")

    left, right = st.columns([1.15, 1])
    with left:
        st.subheader("Uang masuk per periode")
        chart_data = shown[["periode", "total_uang_rp"]].copy()
        chart_data["periode_label"] = chart_data["periode"].map({"2026-02": "Februari 2026", "2026-06": "Juni 2026"}).fillna(chart_data["periode"])
        fig = px.bar(chart_data, x="periode_label", y="total_uang_rp", text_auto=".2s", labels={"periode_label": "Periode", "total_uang_rp": "Uang masuk (Rp)"})
        fig.update_traces(marker_color="#16866b", texttemplate="Rp%{y:,.0f}", textposition="outside")
        fig.update_layout(height=330, margin=dict(l=10,r=10,t=25,b=10), yaxis_tickprefix="Rp", yaxis_tickformat="~s")
        st.plotly_chart(fig, use_container_width=True)
        if selected_period == "Semua periode" and len(summary) >= 2:
            feb = float(summary.iloc[0]["total_uang_rp"])
            jun = float(summary.iloc[1]["total_uang_rp"])
            st.caption(f"Juni mencatat uang masuk {((jun / feb) - 1) * 100:.1f}% lebih tinggi daripada Februari.")

    with right:
        st.subheader("Berat per transaksi")
        if uploaded:
            dist_long = distribution.melt(id_vars="periode", var_name="kelompok_berat", value_name="jumlah_transaksi")
            if selected_period != "Semua periode":
                dist_long = dist_long[dist_long["periode"].astype(str) == selected_period]
            dist_long["periode"] = dist_long["periode"].astype(str)
        else:
            dist_long = distribution.melt(id_vars="kelompok_berat", var_name="periode", value_name="jumlah_transaksi")
            dist_long["periode"] = dist_long["periode"].replace({"Februari 2026": "2026-02", "Juni 2026": "2026-06"})
            if selected_period != "Semua periode":
                dist_long = dist_long[dist_long["periode"] == selected_period]
            dist_long["periode"] = dist_long["periode"].replace({"2026-02": "Februari 2026", "2026-06": "Juni 2026"})
        fig2 = px.bar(dist_long, x="kelompok_berat", y="jumlah_transaksi", color="periode", barmode="group", labels={"kelompok_berat":"Berat ikan", "jumlah_transaksi":"Jumlah transaksi", "periode":"Periode"}, color_discrete_sequence=["#9ed8c6", "#16866b"])
        fig2.update_layout(height=330, margin=dict(l=10,r=10,t=25,b=10), legend_title_text="")
        st.plotly_chart(fig2, use_container_width=True)
        if not uploaded:
            st.caption("Pembelian 1 sampai di bawah 2 kg merupakan kelompok terbanyak (25 dari 62 transaksi dengan berat tercatat; ±40%).")

    st.subheader("Perbandingan periode")
    display = shown.copy()
    display["periode"] = display["periode"].replace({"2026-02":"Februari 2026", "2026-06":"Juni 2026"})
    st.dataframe(display.rename(columns={
        "periode":"Periode", "transaksi":"Transaksi", "total_ekor":"Total ekor", "transaksi_ada_ekor":"Transaksi dengan data ekor",
        "total_kg":"Total berat (kg)", "transaksi_ada_berat":"Transaksi dengan data berat", "total_uang_rp":"Uang masuk (Rp)",
        "transaksi_ada_uang":"Transaksi dengan data uang", "rata_kg_per_transaksi":"Rata-rata kg/transaksi", "median_kg_per_transaksi":"Median kg/transaksi",
        "rata_uang_per_transaksi_rp":"Rata-rata uang/transaksi (Rp)", "median_uang_per_transaksi_rp":"Median uang/transaksi (Rp)"
    }), use_container_width=True, hide_index=True)
    st.caption("Catatan penting: catatan sumber tidak menyimpan tanggal per transaksi. Karena itu, grafik harian tidak ditampilkan untuk data primer historis.")

    if not uploaded:
        with st.expander("Harga UMKM dibandingkan harga pasar Jombang"):
            prices = load_csv("harga_primer_dan_pasar.csv")
            prices = prices if selected_period == "Semua periode" else prices[prices["periode"] == selected_period]
            st.dataframe(prices.rename(columns={
                "periode":"Periode", "median_harga_umkm_rp_per_kg":"Median harga UMKM (Rp/kg)",
                "median_pasar_rp_per_kg":"Median pasar (Rp/kg)", "min_pasar_rp_per_kg":"Minimum pasar (Rp/kg)",
                "max_pasar_rp_per_kg":"Maksimum pasar (Rp/kg)", "wilayah_pasar":"Wilayah", "n_sampel_pasar":"Jumlah sampel pasar"
            }), use_container_width=True, hide_index=True)
            st.caption("Data pembanding FishInfo Jatim diakses 28 November 2026; masing-masing ringkasan periode memakai 4 catatan harga mingguan. Harga bukan prediksi model.")


def page_business_monitor() -> None:
    show_page_title("Pemantauan Usaha", "Pantau pergerakan penjualan, panen, dan saldo stok berdasarkan riwayat harian.")
    history = current_history()
    label = st.session_state.get("history_source_label", "Data contoh sintetis")
    is_simulated = "sintetis" in label.lower() or "simulasi" in label.lower()
    if is_simulated:
        show_source_notice(
            "DATA SIMULASI SINTETIS · BUKAN STOK AKTUAL UMKM",
            "Grafik historis harian berikut berasal dari dataset simulasi 3 Maret 2024–23 Desember 2026. "
            "Gunakan sebagai demo visual. Saldo stok asli UMKM belum dapat dihitung dari buku penjualan karena stok masuk/panen tidak dicatat.",
        )
    else:
        show_source_notice(
            "DATA HARIAN DIUNGGAH PENGGUNA",
            "Sumber data ditandai sebagai data aktual oleh pengunggah. Tetap periksa kesesuaian saldo stok, tanggal, dan transaksi sebelum menjadikannya dasar keputusan.",
        )

    history = normalise_daily_history(history)
    min_date, max_date = history.index.min().date(), history.index.max().date()
    server_date = pd.Timestamp.now().date()
    if max_date > server_date:
        st.warning(
            f"Tanggal terakhir dataset adalah {max_date:%d %B %Y}, lebih maju dari tanggal server "
            f"({server_date:%d %B %Y}). Data ini bukan pembaruan real-time; verifikasi tanggal sebelum dipakai."
        )
    selected_range = st.date_input("Rentang pemantauan", value=(min_date, max_date), min_value=min_date, max_value=max_date, key="monitor_range")
    if isinstance(selected_range, (tuple, list)) and len(selected_range) == 2:
        start_date, end_date = selected_range
    else:
        start_date, end_date = min_date, max_date
    view = history.loc[pd.Timestamp(start_date):pd.Timestamp(end_date)].copy()
    if view.empty:
        st.info("Tidak ada catatan pada rentang yang dipilih.")
        return

    threshold = st.number_input("Batas minimum stok (kg)", min_value=0.0, max_value=10000.0, value=10.0, step=1.0)
    last = view.iloc[-1]
    sold = view["penjualan_kg"].sum()
    harvest = view["panen_kg"].sum()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Saldo stok terakhir", f"{number(last['stok_kg'], 1)} kg", f"{number(last['stok_ekor'], 0)} ekor")
    c2.metric("Penjualan tercatat", f"{number(sold, 1)} kg", f"{number(view['penjualan_ekor'].sum(), 0)} ekor")
    c3.metric("Panen tercatat", f"{number(harvest, 1)} kg", f"{number(view['panen_ekor'].sum(), 0)} ekor")
    c4.metric("Jumlah transaksi", f"{number(view['jumlah_transaksi'].sum(), 0)}")

    stock_fig = go.Figure()
    stock_fig.add_trace(go.Scatter(x=view.index, y=view["stok_kg"], mode="lines", name="Saldo stok (kg)", line=dict(color="#16866b", width=2.4), fill="tozeroy", fillcolor="rgba(22,134,107,.08)"))
    stock_fig.add_hline(y=threshold, line_dash="dash", line_color="#d39b35", annotation_text="Batas minimum")
    stock_fig.update_layout(title="Saldo stok harian (data sesuai sumber terpilih)", height=360, margin=dict(l=10,r=15,t=45,b=10), yaxis_title="Stok (kg)", xaxis_title="Tanggal", legend_title_text="")
    st.plotly_chart(stock_fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        fig = px.area(view.reset_index(), x="tanggal", y="penjualan_kg", labels={"tanggal":"Tanggal", "penjualan_kg":"Penjualan (kg)"}, title="Penjualan harian")
        fig.update_traces(line_color="#2b8a70", fillcolor="rgba(43,138,112,.16)")
        fig.update_layout(height=300, margin=dict(l=10,r=10,t=45,b=10))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        grouped = view.resample("MS").agg(panen_kg=("panen_kg","sum"), penjualan_kg=("penjualan_kg","sum")).reset_index()
        long = grouped.melt(id_vars="tanggal", var_name="Jenis", value_name="Berat (kg)")
        fig = px.bar(long, x="tanggal", y="Berat (kg)", color="Jenis", barmode="group", title="Penjualan dan panen per bulan", color_discrete_sequence=["#16866b", "#a9d8c7"])
        fig.update_layout(height=300, margin=dict(l=10,r=10,t=45,b=10), legend_title_text="")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Catatan stok dan aktivitas terbaru")
    st.dataframe(view.tail(30).reset_index().sort_values("tanggal", ascending=False), use_container_width=True, hide_index=True)
    st.download_button("Unduh riwayat terpilih (CSV)", view.reset_index().to_csv(index=False).encode("utf-8"), "riwayat_harian_terpilih.csv", "text/csv")


def page_forecast() -> None:
    show_page_title("Estimasi Ekor dan Berat", "Kalkulator konversi ikan dan forecast permintaan/stok untuk mendukung keputusan usaha.")

    st.subheader("Kalkulator estimasi ekor dan berat")
    st.caption("Gunakan sebagai perkiraan cepat. Berat dan jumlah akhir tetap perlu dikonfirmasi dengan timbangan dan hitungan aktual.")
    calc_left, calc_right = st.columns(2)
    with calc_left:
        calculator_weight = st.number_input("Berat ikan (kg)", min_value=0.0, max_value=1000.0, value=2.0, step=0.5, key="calc_weight")
        estimated_fish = max(0, round(3.97792 * calculator_weight + 0.11953))
        st.metric("Perkiraan jumlah ikan", f"± {estimated_fish:,}".replace(",", ".") + " ekor")
        st.caption("Acuan prototipe: rata-rata kesalahan estimasi sekitar 1–2 ekor.")
    with calc_right:
        calculator_fish = st.number_input("Jumlah ikan (ekor)", min_value=1, max_value=100000, value=10, step=1, key="calc_fish")
        estimated_weight = 0.242706 * calculator_fish + 0.037352
        st.metric("Perkiraan berat", f"± {number(estimated_weight, 2)} kg")
        st.caption("Acuan prototipe: rata-rata kesalahan estimasi sekitar 0,35 kg.")

    with st.expander("Detail evaluasi kalkulator pada prototipe"):
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("MAE berat", "0,353 kg", "baseline 0,365 kg")
        m2.metric("MAE jumlah ikan", "1,45 ekor", "baseline 1,45 ekor")
        m3.metric("Algoritma", "HuberRegressor")
        m4.metric("Data uji", "62 transaksi")
        st.caption(
            "Angka evaluasi dan koefisien ini direproduksi dari prototipe HTML. Berkas model HuberRegressor "
            "tidak disertakan dalam ZIP; kalkulator menggunakan persamaan pendekatan yang tertulis pada prototipe, "
            "bukan memuat model Huber terpisah. Karena itu, perlakukan hasil sebagai estimasi awal."
        )

    st.divider()
    st.subheader("Forecast permintaan dan pemantauan stok")
    label = st.session_state.get("history_source_label", "Data contoh sintetis")
    show_source_notice(
        "MODEL DILATIH DENGAN DATA SINTETIS",
        "Prediksi adalah simulasi permintaan/penjualan terlayani (bukan seluruh permintaan pelanggan atau lost sales). "
        "Walaupun Anda mengunggah riwayat aktual, model belum tervalidasi pada operasi UMKM. Hasil multi-bulan bersifat eksploratif.",
    )
    st.caption(f"Sumber riwayat yang dipakai: {label} · tanggal acuan data: {pd.to_datetime(current_history()['tanggal']).max().date() if 'tanggal' in current_history().columns else pd.to_datetime(current_history().index).max().date()}")

    col1, col2, col3 = st.columns(3)
    with col1:
        quantity = st.number_input("Durasi prediksi", min_value=1, max_value=3650, value=6, step=1)
    with col2:
        unit = st.selectbox("Satuan durasi", ["hari", "bulan", "tahun"], index=1)
    with col3:
        interval = st.selectbox("Interval hasil", ["harian", "mingguan", "bulanan"], index=2)

    st.subheader("Rencana panen (opsional)")
    st.caption("Isi tanggal dan kuantitas panen yang diperkirakan. Tanpa input, sistem menganggap tidak ada panen tambahan.")
    # Normalisasi state lama sebelum diberikan ke DateColumn/NumberColumn.
    # State versi sebelumnya bisa menyimpan tanggal sebagai string sehingga
    # Streamlit menolak mengeditnya sebagai kolom bertipe date.
    plan_seed = st.session_state.get("harvest_editor_data")
    if plan_seed is None:
        plan_seed = pd.DataFrame(columns=["tanggal", "kg", "ekor"])
    else:
        plan_seed = pd.DataFrame(plan_seed).copy()

    for column in ["tanggal", "kg", "ekor"]:
        if column not in plan_seed.columns:
            plan_seed[column] = pd.Series(index=plan_seed.index, dtype="object")

    plan_seed = plan_seed[["tanggal", "kg", "ekor"]].copy()
    plan_seed["tanggal"] = pd.to_datetime(plan_seed["tanggal"], errors="coerce")
    plan_seed["kg"] = pd.to_numeric(plan_seed["kg"], errors="coerce")
    plan_seed["ekor"] = pd.to_numeric(plan_seed["ekor"], errors="coerce")

    edited_plan = st.data_editor(
        plan_seed,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "tanggal": st.column_config.DateColumn("Tanggal panen", format="DD/MM/YYYY"),
            "kg": st.column_config.NumberColumn("Berat (kg)", min_value=0.0, step=1.0),
            "ekor": st.column_config.NumberColumn("Jumlah ikan (ekor)", min_value=0.0, step=1.0),
        },
        key="harvest_plan_editor_v2",
    )
    # Simpan hasil editor pada key aplikasi, bukan key widget Streamlit.
    st.session_state["harvest_editor_data"] = edited_plan.copy()

    if st.button("Jalankan estimasi", type="primary", use_container_width=False):
        try:
            history = current_history()
            model = load_model_package()
            harvest_plan: dict[str, dict[str, float]] = {}
            for _, row in edited_plan.iterrows():
                if pd.notna(row.get("tanggal")):
                    day = pd.Timestamp(row["tanggal"]).date().isoformat()
                    kg_value = pd.to_numeric(row.get("kg", 0), errors="coerce")
                    fish_value = pd.to_numeric(row.get("ekor", 0), errors="coerce")
                    kg_value = 0.0 if pd.isna(kg_value) else float(kg_value)
                    fish_value = 0.0 if pd.isna(fish_value) else float(fish_value)
                    if kg_value < 0 or fish_value < 0:
                        raise ValueError("Berat panen dan jumlah ikan tidak boleh negatif.")
                    harvest_plan[day] = {"kg": kg_value, "ekor": fish_value}
            with st.spinner("Menghitung estimasi permintaan dan stok..."):
                summary, daily = make_projection(history, model, int(quantity), unit, interval, harvest_plan)
                summary = add_price_scenarios(summary)
            st.session_state["forecast_summary"] = summary
            st.session_state["forecast_daily"] = daily
            st.success("Estimasi selesai dihitung dari model dan riwayat yang dipilih.")
        except Exception as exc:
            st.error(f"Estimasi belum dapat dijalankan: {exc}")

    summary = st.session_state.get("forecast_summary")
    daily = st.session_state.get("forecast_daily")
    if summary is None or daily is None:
        st.info("Atur durasi dan rencana panen, lalu klik **Jalankan estimasi** untuk menghasilkan proyeksi baru.")
    else:
        demand = summary["permintaan_prediksi_kg"].sum()
        demand_fish = summary["permintaan_prediksi_ekor"].sum()
        total_short = summary["indikasi_kekurangan_kg"].sum()
        stock_last = summary.iloc[-1]["proyeksi_stok_akhir_kg"]
        revenue = summary["estimasi_omzet_tengah_rp"].sum()
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Estimasi permintaan", f"{number(demand, 1)} kg", f"{number(demand_fish, 0)} ekor")
        k2.metric("Proyeksi stok akhir", f"{number(stock_last, 1)} kg")
        k3.metric("Potensi kekurangan", f"{number(total_short, 1)} kg")
        k4.metric("Estimasi omzet kotor", money(revenue, compact=True), "skenario harga tengah")

        fig = go.Figure()
        fig.add_trace(go.Bar(x=daily["tanggal"], y=daily["permintaan_prediksi_kg"], name="Prediksi permintaan (kg)", marker_color="#9bd2bf", opacity=.8))
        fig.add_trace(go.Scatter(x=daily["tanggal"], y=daily["proyeksi_stok_akhir_kg"], name="Proyeksi stok akhir (kg)", mode="lines", line=dict(color="#0b6552", width=2.5), yaxis="y2"))
        fig.update_layout(
            title="Prediksi permintaan dan proyeksi stok harian",
            height=390, barmode="overlay", margin=dict(l=10,r=10,t=45,b=10),
            xaxis_title="Tanggal", yaxis=dict(title="Permintaan (kg)"),
            yaxis2=dict(title="Stok akhir (kg)", overlaying="y", side="right", showgrid=False),
            legend=dict(orientation="h", y=1.12),
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Ringkasan estimasi sesuai interval")
        table = summary.copy()
        table["tanggal_mulai"] = pd.to_datetime(table["tanggal_mulai"]).dt.strftime("%d/%m/%Y")
        table["tanggal_target"] = pd.to_datetime(table["tanggal_target"]).dt.strftime("%d/%m/%Y")
        st.dataframe(table[[
            "tanggal_mulai", "tanggal_target", "permintaan_prediksi_kg", "permintaan_prediksi_ekor",
            "panen_kg", "panen_ekor", "proyeksi_stok_akhir_kg", "proyeksi_stok_akhir_ekor",
            "indikasi_kekurangan_kg", "status_stok", "skenario_harga", "harga_skenario_tengah_rp_per_kg",
            "estimasi_omzet_tengah_rp",
        ]].rename(columns={
            "tanggal_mulai":"Mulai", "tanggal_target":"Akhir", "permintaan_prediksi_kg":"Prediksi (kg)",
            "permintaan_prediksi_ekor":"Prediksi (ekor)", "panen_kg":"Rencana panen (kg)", "panen_ekor":"Rencana panen (ekor)",
            "proyeksi_stok_akhir_kg":"Stok akhir (kg)", "proyeksi_stok_akhir_ekor":"Stok akhir (ekor)",
            "indikasi_kekurangan_kg":"Kekurangan (kg)", "status_stok":"Status stok", "skenario_harga":"Skenario harga",
            "harga_skenario_tengah_rp_per_kg":"Harga tengah (Rp/kg)", "estimasi_omzet_tengah_rp":"Estimasi omzet kotor (Rp)"
        }), use_container_width=True, hide_index=True)
        st.caption("Harga dan omzet memakai skenario statis dari acuan UMKM. Estimasi omzet kotor bukan laba dan tidak mengurangi biaya operasional.")
        c1, c2 = st.columns(2)
        c1.download_button("Unduh ringkasan proyeksi (CSV)", summary.to_csv(index=False).encode("utf-8"), "forecast_ringkasan.csv", "text/csv")
        c2.download_button("Unduh prediksi harian (CSV)", daily.to_csv(index=False).encode("utf-8"), "forecast_harian.csv", "text/csv")

    with st.expander("Detail evaluasi model (holdout sintetis)"):
        metrics = default_model_metrics()
        full = metrics[metrics["model"] == "RandomForest_fitur_lengkap"].copy()
        kg = full[full["target"] == "permintaan_kg"][["horizon_hari", "MAE", "RMSE", "WAPE_pct", "R2"]]
        fish = full[full["target"] == "permintaan_ekor"][["horizon_hari", "MAE", "RMSE", "WAPE_pct", "R2"]]
        a, b = st.columns(2)
        with a:
            st.markdown("**Target permintaan berat (kg)**")
            st.dataframe(kg.round(3), use_container_width=True, hide_index=True)
        with b:
            st.markdown("**Target jumlah ikan (ekor)**")
            st.dataframe(fish.round(3), use_container_width=True, hide_index=True)
        st.caption("Pengujian dilakukan pada holdout kronologis data sintetis. WAPE/MAE bukan hasil uji data transaksi aktual UMKM.")
        wape = full.pivot(index="horizon_hari", columns="target", values="WAPE_pct").reset_index()
        figm = px.line(wape, x="horizon_hari", y=["permintaan_kg", "permintaan_ekor"], markers=True, title="WAPE menurut horizon (lebih rendah lebih baik)", labels={"horizon_hari":"Horizon (hari)", "value":"WAPE (%)", "variable":"Target"}, color_discrete_sequence=["#16866b", "#d69b46"])
        figm.update_layout(height=290, margin=dict(l=10,r=10,t=45,b=10))
        st.plotly_chart(figm, use_container_width=True)


def _secret_or_env(key: str, default: str = "") -> str:
    """Read deployment secrets without requiring a local secrets.toml file."""
    try:
        value = st.secrets.get(key, None)
        if value is not None:
            return str(value)
    except Exception:
        pass
    return os.getenv(key, default)


def api_connection_section() -> None:
    """Connect the dashboard to REST endpoints supplied by the Kanvaz team."""
    st.markdown("### Koneksi API backend Kanvaz")
    st.caption(
        "Ambil data transaksi dan riwayat stok langsung dari backend. Masukkan URL endpoint "
        "sesuai dokumentasi API; respons JSON akan dipetakan ke format dashboard."
    )

    with st.expander("Pengaturan autentikasi API", expanded=False):
        auth_mode = st.selectbox(
            "Metode autentikasi",
            ["Tanpa autentikasi", "Bearer token", "X-API-Key"],
            index=1,
            key="kanvaz_api_auth_mode",
        )
        api_token = st.text_input(
            "Token / API key",
            value=_secret_or_env("KANVAZ_API_TOKEN"),
            type="password",
            help="Tidak ditampilkan kembali dan jangan menaruh token langsung pada source code.",
            key="kanvaz_api_token",
        )
        st.caption("Untuk deploy, simpan token pada Streamlit Secrets sebagai KANVAZ_API_TOKEN.")

    tx_col, hist_col = st.columns(2)
    with tx_col:
        st.markdown("**API transaksi penjualan**")
        tx_url = st.text_input(
            "URL endpoint transaksi",
            value=_secret_or_env("KANVAZ_API_TRANSACTIONS_URL"),
            placeholder="https://domain-api/.../transaksi",
            key="kanvaz_transactions_url",
        )
        tx_method = st.selectbox("Metode transaksi", ["GET", "POST"], key="kanvaz_transactions_method")
        tx_path = st.text_input(
            "Path array data (opsional)",
            value=_secret_or_env("KANVAZ_API_TRANSACTIONS_PATH"),
            placeholder="data.items",
            key="kanvaz_transactions_path",
        )
        tx_body = st.text_area(
            "Body JSON untuk POST (opsional)", value="{}", height=74,
            key="kanvaz_transactions_body",
        ) if tx_method == "POST" else ""
        if st.button("Panggil API transaksi", type="primary", key="call_kanvaz_transactions", disabled=not tx_url.strip()):
            try:
                with st.spinner("Mengambil transaksi dari backend..."):
                    payload = request_json(tx_url, tx_method, api_token, auth_mode, tx_body)
                    raw_records = extract_records(payload, tx_path)
                    parsed = normalise_transaction_records(raw_records)
                st.session_state["api_transactions_pending"] = parsed
                st.session_state["api_transactions_label"] = "Data primer UMKM · API backend Kanvaz"
                st.success(f"API transaksi berhasil dipanggil: {len(parsed):,} record terbaca.")
            except Exception as exc:
                st.error(f"Pemanggilan API transaksi gagal: {exc}")
        if st.session_state.get("api_transactions_pending") is not None:
            preview = st.session_state["api_transactions_pending"]
            st.dataframe(preview.head(8), use_container_width=True, hide_index=True)
            if st.button("Terapkan data API ke Hasil Buku 2026", key="apply_kanvaz_transactions"):
                st.session_state["uploaded_transactions"] = preview.copy()
                st.session_state["transaction_source_label"] = "Data primer UMKM · API backend Kanvaz"
                st.session_state["transaction_signature"] = "api-kanvaz-transactions"
                st.success("Data API transaksi kini dipakai pada halaman Hasil Buku 2026.")

    with hist_col:
        st.markdown("**API stok / operasional harian**")
        hist_url = st.text_input(
            "URL endpoint riwayat harian",
            value=_secret_or_env("KANVAZ_API_DAILY_URL"),
            placeholder="https://domain-api/.../stok-harian",
            key="kanvaz_daily_url",
        )
        hist_method = st.selectbox("Metode riwayat harian", ["GET", "POST"], key="kanvaz_daily_method")
        hist_path = st.text_input(
            "Path array data (opsional)",
            value=_secret_or_env("KANVAZ_API_DAILY_PATH"),
            placeholder="data.records",
            key="kanvaz_daily_path",
        )
        hist_body = st.text_area(
            "Body JSON untuk POST (opsional)", value="{}", height=74,
            key="kanvaz_daily_body",
        ) if hist_method == "POST" else ""
        if st.button("Panggil API riwayat harian", type="primary", key="call_kanvaz_daily", disabled=not hist_url.strip()):
            try:
                with st.spinner("Mengambil riwayat stok dari backend..."):
                    payload = request_json(hist_url, hist_method, api_token, auth_mode, hist_body)
                    raw_records = extract_records(payload, hist_path)
                    parsed = normalise_daily_records(raw_records)
                    validated = normalise_daily_history(parsed)
                st.session_state["api_daily_pending"] = validated.reset_index()
                st.success(
                    f"API riwayat berhasil dipanggil: {len(validated):,} hari valid, "
                    f"{validated.index.min().date()} s.d. {validated.index.max().date()}."
                )
            except Exception as exc:
                st.error(f"Pemanggilan API riwayat gagal: {exc}")
        if st.session_state.get("api_daily_pending") is not None:
            preview_hist = st.session_state["api_daily_pending"]
            st.dataframe(preview_hist.tail(8), use_container_width=True, hide_index=True)
            if st.button("Terapkan data API ke Pemantauan & Prediksi", key="apply_kanvaz_daily"):
                st.session_state["uploaded_history"] = preview_hist.copy()
                st.session_state["history_source_label"] = "Data operasional · API backend Kanvaz"
                st.session_state["history_signature"] = "api-kanvaz-daily"
                st.session_state.pop("forecast_summary", None)
                st.session_state.pop("forecast_daily", None)
                st.success("Riwayat API kini dipakai pada Pemantauan Usaha dan Estimasi Permintaan.")

    st.caption(
        "Pemetaan otomatis mengenali nama kolom umum seperti tanggal/date, berat_kg/weight_kg, "
        "jumlah_ekor/fish_count, stok_kg/stock_kg, dan uang_masuk/revenue. Bila respons API "
        "memakai nama berbeda, sesuaikan nama field di backend atau beri tahu tim Data Science untuk menambah alias."
    )


def page_data_sources() -> None:
    show_page_title("Data & Sumber", "Perbarui data melalui API backend atau unggahan CSV; periksa sumber sebelum analisis.")
    api_connection_section()
    st.divider()
    st.markdown("### Unggah data transaksi")
    st.caption("CSV transaksi dipakai untuk memperbarui rekap penjualan. Kolom minimum: `periode` (YYYY-MM); kolom nilai: `jumlah_ekor`, `berat_kg`, `uang_masuk_rp`.")
    transaction_source_label = st.selectbox(
        "Label sumber CSV transaksi",
        ["Data primer UMKM", "Data simulasi/sintetis", "Data publik/eksternal"],
        key="transaction_source_selector",
    )
    transaction_file = st.file_uploader("Pilih file transaksi (.csv)", type=["csv"], key="transaction_uploader")
    transaction_signature = hashlib.sha256(transaction_file.getvalue()).hexdigest() if transaction_file is not None else None
    if transaction_signature is None:
        st.session_state.pop("skip_transaction_signature", None)
    if transaction_signature == st.session_state.get("transaction_signature"):
        st.session_state["transaction_source_label"] = transaction_source_label
    if transaction_signature and transaction_signature != st.session_state.get("skip_transaction_signature"):
        if transaction_signature != st.session_state.get("transaction_signature"):
            try:
                parsed = read_transaction_upload(transaction_file)
                st.session_state["uploaded_transactions"] = parsed
                st.session_state["transaction_source_label"] = transaction_source_label
                st.session_state["transaction_signature"] = transaction_signature
                st.success(f"CSV transaksi berhasil dibaca: {len(parsed)} baris.")
                st.dataframe(parsed.head(10), use_container_width=True, hide_index=True)
            except Exception as exc:
                st.error(f"CSV transaksi tidak dapat digunakan: {exc}")
    if st.session_state.get("uploaded_transactions") is not None:
        if st.button("Gunakan rekap bawaan notebook", key="clear_transactions"):
            st.session_state.pop("uploaded_transactions", None)
            st.session_state.pop("transaction_source_label", None)
            st.session_state.pop("transaction_signature", None)
            st.session_state["skip_transaction_signature"] = transaction_signature
            st.rerun()

    st.divider()
    st.markdown("### Unggah riwayat harian untuk pemantauan dan prediksi")
    st.caption("CSV harian wajib berisi tanggal, stok kg/ekor, penjualan kg/ekor, jumlah transaksi, serta panen kg/ekor.")
    history_source_label = st.selectbox(
        "Label sumber riwayat harian",
        ["Data aktual UMKM (belum divalidasi)", "Data simulasi/sintetis"],
        key="history_source_selector",
    )
    history_file = st.file_uploader("Pilih file riwayat harian (.csv)", type=["csv"], key="history_uploader")
    history_signature = hashlib.sha256(history_file.getvalue()).hexdigest() if history_file is not None else None
    if history_signature is None:
        st.session_state.pop("skip_history_signature", None)
    if history_signature == st.session_state.get("history_signature"):
        st.session_state["history_source_label"] = history_source_label
    if history_signature and history_signature != st.session_state.get("skip_history_signature"):
        if history_signature != st.session_state.get("history_signature"):
            try:
                parsed_history = normalise_daily_history(pd.read_csv(history_file))
                st.session_state["uploaded_history"] = parsed_history.reset_index()
                st.session_state["history_source_label"] = history_source_label
                st.session_state["history_signature"] = history_signature
                st.session_state.pop("forecast_summary", None)
                st.session_state.pop("forecast_daily", None)
                st.success(f"Riwayat harian berhasil dibaca: {len(parsed_history)} hari, {parsed_history.index.min().date()} s.d. {parsed_history.index.max().date()}.")
                st.dataframe(parsed_history.tail(10).reset_index(), use_container_width=True, hide_index=True)
            except Exception as exc:
                st.error(f"Riwayat harian tidak dapat digunakan: {exc}")
    if st.session_state.get("uploaded_history") is not None:
        if st.button("Gunakan riwayat simulasi bawaan", key="clear_history"):
            st.session_state.pop("uploaded_history", None)
            st.session_state.pop("history_source_label", None)
            st.session_state.pop("history_signature", None)
            st.session_state.pop("forecast_summary", None)
            st.session_state.pop("forecast_daily", None)
            st.session_state["skip_history_signature"] = history_signature
            st.rerun()

    st.divider()
    st.markdown("### Unduh template CSV")
    t1, t2, t3 = st.columns(3)
    for col, filename, label, download_name in [
        (t1, "template_transaksi_umkm.csv", "Template transaksi", "template_transaksi_umkm.csv"),
        (t2, "template_riwayat_harian.csv", "Template riwayat harian", "template_riwayat_harian.csv"),
        (t3, "template_rencana_panen.csv", "Template rencana panen", "template_rencana_panen.csv"),
    ]:
        with col:
            st.download_button(label, (TEMPLATE_DIR / filename).read_bytes(), download_name, "text/csv", use_container_width=True)

    st.divider()
    st.markdown("### Inventaris sumber data yang dipakai")
    sources = pd.DataFrame([
        ["Buku penjualan UMKM", "Primer", "Februari & Juni 2026", "72 transaksi; ringkasan historis"],
        ["Backend Kanvaz API", "Primer (setelah diverifikasi)", "Sesuai respons endpoint", "Transaksi dan riwayat operasional melalui REST API"],
        ["Informasi produk UMKM", "Primer", "Jawaban pemilik Nov 2026", "Harga acuan Rp38.000/kg; musim ramai Rp45.000–50.000/kg"],
        ["Benchmark FishInfo Jatim", "Eksternal", "Februari & Juni 2026", "Harga eceran gurami Kabupaten Jombang"],
        ["Riwayat harian dan proyeksi", "Sintetis", "03 Mar 2024–23 Des 2026", "Demo stok, panen, penjualan, dan model"],
    ], columns=["Sumber", "Jenis", "Periode", "Keterangan"])
    st.dataframe(sources, use_container_width=True, hide_index=True)
    st.markdown(
        "<div class='notice'><b>Catatan implementasi produksi</b><br>File unggahan disimpan pada sesi Streamlit, bukan database permanen. "
        "Untuk penggunaan bersama tim dan penyimpanan lintas pengguna, hubungkan uploader ke API/database backend. "
        "Model yang tersedia saat ini masih dilatih dengan data sintetis.</div>",
        unsafe_allow_html=True,
    )
    st.caption("Data primer historis belum menyimpan tanggal transaksi per baris dan catatan stok/panen yang memadai. Untuk validasi forecasting, mulai kumpulkan transaksi bertanggal, stok awal/akhir, panen, kematian ikan, ukuran ikan, dan harga aktual.")


# -----------------------------------------------------------------------------
# Sidebar navigation, consistent with the four pages in the supplied prototype.
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🐟 Gurami Mang Ujang")
    st.caption("Dasbor pemantauan bisnis")
    page = st.radio(
        "Navigasi",
        ["Hasil Buku 2026", "Pemantauan Usaha", "Estimasi Ekor dan Berat", "Data & Sumber"],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Status data**")
    if st.session_state.get("uploaded_transactions") is not None:
        st.success("Transaksi: CSV unggahan")
    else:
        st.info("Transaksi: rekap notebook")
    if st.session_state.get("uploaded_history") is not None:
        source_history = st.session_state.get("history_source_label", "CSV unggahan")
        st.success(f"Riwayat: {source_history}")
    else:
        st.warning("Riwayat: simulasi sintetis")
    st.divider()
    st.caption("Capstone Project Asah 2026 · Jalur Data Science")

add_hero()
if page == "Hasil Buku 2026":
    page_book_results()
elif page == "Pemantauan Usaha":
    page_business_monitor()
elif page == "Estimasi Ekor dan Berat":
    page_forecast()
else:
    page_data_sources()

st.markdown("<div class='small-foot'>Dashboard DS · Gurami Konsumsi Mang Ujang · Data dan prediksi harus diverifikasi sebelum menjadi keputusan operasional.</div>", unsafe_allow_html=True)

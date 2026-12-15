"""Dasbor penjualan dan stok Gurami Konsumsi Mang Ujang (tim A26-CS181).

Jalankan dari root repo:  streamlit run dashboard/app.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import data_loader as dl
import perkiraan as pk
import tampilan as tp
from pembaca_unggahan import baca_transaksi

st.set_page_config(
    page_title="Dasbor Penjualan Gurami Mang Ujang",
    page_icon="🐟",
    layout="wide",
)
tp.pasang_template()

KONFIG_GRAFIK = {"displayModeBar": False}
TEMPLATE_CSV = dl.REPO_ROOT / "dashboard" / "templates" / "template_transaksi_umkm.csv"


# ---------------------------------------------------------------------------
# Komponen kecil
# ---------------------------------------------------------------------------
def label_sumber(jenis: str) -> None:
    pilihan = {
        "asli": ("Data asli · buku penjualan UMKM", "green"),
        "publik": ("Data publik · FishInfo Jatim", "blue"),
        "contoh": ("Data contoh (sintetis) · bukan data asli UMKM", "orange"),
        "model": ("Hasil model · dilatih dan diuji pada data contoh", "violet"),
        "unggahan": ("Data unggahan · belum diverifikasi", "gray"),
    }
    teks, warna = pilihan[jenis]
    st.badge(teks, color=warna)


def grafik(fig: go.Figure, tinggi: int = 340) -> None:
    fig.update_layout(height=tinggi)
    st.plotly_chart(fig, width="stretch", theme=None, config=KONFIG_GRAFIK)


def perubahan(baru: float, lama: float, keterangan: str) -> str | None:
    """Teks delta untuk st.metric. Tanda '-' ASCII agar panahnya benar."""
    if lama is None or lama == 0 or pd.isna(lama) or pd.isna(baru):
        return None
    rasio = baru / lama - 1
    tanda = "+" if rasio >= 0 else "-"
    return f"{tanda}{tp.angka(abs(rasio) * 100, 0)}% {keterangan}"


def kpi(kolom, judul: str, nilai: str, delta: str | None = None, bantuan: str | None = None,
        warna_delta: str = "normal", panah: str = "auto", keterangan_delta: str | None = None) -> None:
    kolom.metric(judul, nilai, delta=delta, help=bantuan, border=True, delta_color=warna_delta,
                 delta_arrow=panah, delta_description=keterangan_delta)


def kaki(teks: str) -> None:
    st.caption(teks)


# ---------------------------------------------------------------------------
# Data (di-cache)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def data_buku():
    return dl.muat_penjualan_asli(), dl.muat_harga_pasar()


@st.cache_data(show_spinner=False)
def data_pantau():
    return dl.data_pantau(), dl.muat_produk_toko()


@st.cache_resource(show_spinner=False)
def paket_model():
    import forecast_engine as fe

    return fe.load_model_package()


@st.cache_data(show_spinner=False)
def perkiraan_model() -> pd.DataFrame:
    return pk.keluaran_langsung(dl.muat_riwayat(), paket_model())


# ---------------------------------------------------------------------------
# Halaman 1: Buku penjualan 2026 (data asli)
# ---------------------------------------------------------------------------
def halaman_buku() -> None:
    st.title("Dasbor Penjualan Gurami Mang Ujang")
    st.markdown(
        "Ringkasan penjualan dan stok usaha gurami konsumsi Mang Ujang, Jombang. "
        "Data asli dari buku penjualan dan data contoh diberi label terpisah."
    )
    st.subheader("Buku penjualan Februari dan Juni 2026")
    label_sumber("asli")

    penjualan, pasar = data_buku()
    periode_ada = sorted(penjualan["periode"].unique())
    nama = {p: tp.nama_periode(p) for p in periode_ada}
    pilihan = [nama[p] for p in periode_ada] + ["Keduanya"]
    dipilih = st.segmented_control("Periode", pilihan, default=nama[periode_ada[-1]], key="periode_buku")
    dipilih = dipilih or nama[periode_ada[-1]]

    if dipilih == "Keduanya":
        data = penjualan
        pembanding = None
    else:
        kode = next(p for p, n in nama.items() if n == dipilih)
        data = penjualan[penjualan["periode"] == kode]
        idx = periode_ada.index(kode)
        pembanding = penjualan[penjualan["periode"] == periode_ada[idx - 1]] if idx > 0 else None

    ind = dl.hitung_indikator(data)
    lama = dl.hitung_indikator(pembanding) if pembanding is not None else None
    ket = f"dari {tp.nama_periode(periode_ada[periode_ada.index(kode) - 1])}" if lama else ""

    def d(kunci: str) -> str | None:
        return perubahan(ind[kunci], lama[kunci], ket) if lama else None

    b1, b2 = st.columns(2)
    kpi(b1, "Uang masuk", tp.rupiah(ind["total_uang_rp"]), d("total_uang_rp"),
        "Jumlah semua uang masuk yang tercatat di buku.")
    kpi(b2, "Ikan terjual (kg)", f"{tp.angka(ind['total_kg'], 1)} kg", d("total_kg"),
        "Dari transaksi yang beratnya tercatat.")
    b3, b4 = st.columns(2)
    bantuan_ekor = "Dari transaksi yang jumlah ekornya tercatat."
    if lama:
        bantuan_ekor += (f" Naik-turunnya tidak diwarnai karena jumlah ekor ikut ukuran ikan: "
                         f"{tp.angka(ind['ekor_per_kg'], 2)} ekor/kg dibanding {tp.angka(lama['ekor_per_kg'], 2)} "
                         f"ekor/kg {ket}. Ikan lebih besar berarti ekor lebih sedikit untuk berat yang sama.")
    kpi(b3, "Ikan terjual (ekor)", f"{tp.angka(ind['total_ekor'])} ekor", d("total_ekor"), bantuan_ekor,
        warna_delta="off")
    kpi(b4, "Harga rata-rata per kg", tp.rupiah(ind["harga_tertimbang_rp"]), d("harga_tertimbang_rp"),
        "Uang masuk dibagi berat, dari transaksi yang berat dan uangnya tercatat.")
    kaki(
        f"{ind['jumlah_transaksi']} transaksi, {ind['transaksi_lengkap']} di antaranya tercatat lengkap "
        "(ekor, berat, dan uang). Buku hanya mencatat dua bulan ini, jadi perbandingan dibaca antar-bulan, "
        "bukan tren."
    )

    per_bulan = {p: dl.hitung_indikator(g) for p, g in penjualan.groupby("periode")}
    label_bulan = [tp.nama_periode(p) for p in per_bulan]

    # Grafik 1: uang masuk dan berat per bulan
    awal, akhir = per_bulan[periode_ada[0]], per_bulan[periode_ada[-1]]
    naik_uang = akhir["total_uang_rp"] / awal["total_uang_rp"] - 1
    st.markdown(
        f"#### Uang masuk {'naik' if naik_uang >= 0 else 'turun'} {tp.angka(abs(naik_uang) * 100, 0)}% "
        f"dari {label_bulan[0]} ke {label_bulan[-1]}, berat terjual hampir sama"
    )
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Uang masuk", "Berat terjual"), horizontal_spacing=0.12)
    uang = [v["total_uang_rp"] for v in per_bulan.values()]
    kg = [v["total_kg"] for v in per_bulan.values()]
    fig.add_bar(x=label_bulan, y=uang, marker_color=tp.WARNA_TERJUAL, text=[tp.rupiah(v) for v in uang],
                textposition="outside", hovertemplate="%{x}: Rp%{y:,.0f}<extra></extra>", row=1, col=1)
    fig.add_bar(x=label_bulan, y=kg, marker_color=tp.WARNA_UTAMA, text=[f"{tp.angka(v, 1)} kg" for v in kg],
                textposition="outside", hovertemplate="%{x}: %{y:,.1f} kg<extra></extra>", row=1, col=2)
    fig.update_yaxes(rangemode="tozero", showticklabels=False, range=[0, max(uang) * 1.2], row=1, col=1)
    fig.update_yaxes(rangemode="tozero", showticklabels=False, range=[0, max(kg) * 1.2], row=1, col=2)
    fig.update_layout(showlegend=False)
    grafik(fig, 320)

    # Grafik 2: harga Mang Ujang vs harga pasar
    pasar = pasar[pasar["periode"].isin(periode_ada)].set_index("periode")
    harga_umkm = [per_bulan[p]["harga_tertimbang_rp"] for p in periode_ada]
    terakhir = periode_ada[-1]
    if terakhir in pasar.index:
        selisih = per_bulan[terakhir]["harga_tertimbang_rp"] - pasar.loc[terakhir, "median_rp"]
        posisi = "di bawah" if selisih < 0 else "di atas"
        st.markdown(
            f"#### {tp.nama_periode(terakhir)}: harga Mang Ujang {tp.rupiah(abs(selisih))}/kg {posisi} "
            "harga umum pasar Jombang"
        )
    else:
        st.markdown("#### Harga Mang Ujang dibanding harga pasar Jombang")
    label_sumber("publik")
    fig = go.Figure()
    fig.add_bar(name="Harga Mang Ujang (rata-rata per kg)", x=label_bulan, y=harga_umkm,
                marker_color=tp.WARNA_TERJUAL, text=[tp.rupiah(v) for v in harga_umkm], textposition="inside",
                insidetextanchor="middle", textfont_color="white",
                hovertemplate="%{x}: Rp%{y:,.0f}/kg<extra>Mang Ujang</extra>")
    median_pasar = [pasar.loc[p, "median_rp"] if p in pasar.index else np.nan for p in periode_ada]
    atas = [pasar.loc[p, "max_rp"] - pasar.loc[p, "median_rp"] if p in pasar.index else 0 for p in periode_ada]
    bawah = [pasar.loc[p, "median_rp"] - pasar.loc[p, "min_rp"] if p in pasar.index else 0 for p in periode_ada]
    fig.add_bar(name="Harga pasar Jombang (median, garis = rentang)", x=label_bulan, y=median_pasar,
                marker_color=tp.WARNA_PASAR, text=[tp.rupiah(v) for v in median_pasar], textposition="inside",
                insidetextanchor="middle", textfont_color="white",
                error_y=dict(type="data", symmetric=False, array=atas, arrayminus=bawah, color="#57534e"),
                hovertemplate="%{x}: Rp%{y:,.0f}/kg<extra>Pasar Jombang</extra>")
    fig.update_layout(barmode="group", yaxis=dict(showticklabels=False, range=[0, max(pasar["max_rp"].max(), max(harga_umkm)) * 1.2]))
    grafik(fig, 340)
    kaki("Harga pasar: median harga eceran gurami Kabupaten Jombang di FishInfo Jatim (diakses 28 Nov 2026), "
         "4 catatan per bulan. Data pasar disimpan terpisah dan tidak digabung dengan data UMKM.")

    # Grafik 3: ukuran pembelian
    dist = dl.distribusi_berat(penjualan)
    umum = dist.groupby("kelompok_berat", observed=False)["jumlah_transaksi"].sum().idxmax()
    ekor_kg = [per_bulan[p]["ekor_per_kg"] for p in periode_ada]
    st.markdown(
        f"#### Pembelian paling sering {umum} per transaksi; ikan {label_bulan[-1]} lebih besar "
        f"({tp.angka(ekor_kg[-1], 2)} ekor/kg dibanding {tp.angka(ekor_kg[0], 2)} ekor/kg)"
        if ekor_kg[-1] < ekor_kg[0] else f"#### Pembelian paling sering {umum} per transaksi"
    )
    fig = go.Figure()
    warna = [tp.WARNA_TERJUAL_MUDA, tp.WARNA_TERJUAL]
    jumlah = dist.groupby("periode")["jumlah_transaksi"].sum()
    tertinggi = 0.0
    for i, p in enumerate(periode_ada):
        bagian = dist[dist["periode"] == p]
        pct = bagian["jumlah_transaksi"] / jumlah[p] * 100
        tertinggi = max(tertinggi, float(pct.max()))
        fig.add_bar(name=f"{tp.nama_periode(p)} ({jumlah[p]} transaksi)", x=bagian["kelompok_berat"].astype(str),
                    y=pct, marker_color=warna[i % 2], text=[f"{tp.angka(v)}%" for v in pct], textposition="outside",
                    customdata=bagian["jumlah_transaksi"],
                    hovertemplate="%{x}: %{y:.0f}% (%{customdata} dari " + str(jumlah[p]) + " transaksi)<extra>"
                                  + tp.nama_periode(p) + "</extra>")
    fig.update_layout(barmode="group", xaxis_title="Berat ikan per transaksi", yaxis_title="Persen transaksi bulan itu",
                      yaxis_range=[0, tertinggi * 1.25], yaxis_ticksuffix="%")
    grafik(fig, 320)
    kaki("Persen dihitung terhadap transaksi yang beratnya tercatat di bulan yang sama, karena jumlah transaksi "
         "kedua bulan berbeda. Transaksi tanpa catatan berat tidak masuk grafik ini.")


# ---------------------------------------------------------------------------
# Halaman 2: Pantau stok dan penjualan (data contoh)
# ---------------------------------------------------------------------------
def halaman_pantau() -> None:
    st.title("Pantau stok dan penjualan")
    label_sumber("contoh")
    (data, tidak_cocok), produk = data_pantau()
    awal_data, akhir = data["tanggal"].min(), data["tanggal"].max()
    st.info(
        f"Halaman ini memakai **data contoh**, bukan data asli UMKM, untuk memperlihatkan cara pemantauan "
        f"sampai pencatatan di web berjalan. Data contoh mencakup {tp.tanggal(awal_data)} sampai {tp.tanggal(akhir)}."
    )

    rentang = {"30 hari": 30, "90 hari": 90, "1 tahun": 365, "Semua": None, "Pilih tanggal": "bebas"}
    pilih = st.segmented_control("Rentang waktu", list(rentang), default="90 hari", key="rentang_pantau") or "90 hari"
    if rentang[pilih] == "bebas":
        nilai = st.date_input("Dari tanggal sampai tanggal", value=(akhir - pd.Timedelta(days=89), akhir),
                              min_value=awal_data, max_value=akhir, format="DD/MM/YYYY", key="tanggal_pantau")
        if not isinstance(nilai, (tuple, list)) or len(nilai) < 2:
            st.caption("Pilih tanggal akhir di kalender untuk menampilkan data.")
            return
        mulai, selesai = pd.Timestamp(nilai[0]), pd.Timestamp(nilai[1])
        nama = f"{mulai:%d/%m/%y}–{selesai:%d/%m/%y}"
    elif rentang[pilih] is None:
        mulai, selesai, nama = awal_data, akhir, "semua"
    else:
        selesai = akhir
        mulai = akhir - pd.Timedelta(days=rentang[pilih] - 1)
        nama = pilih
    lihat = data[(data["tanggal"] >= mulai) & (data["tanggal"] <= selesai)]
    panjang = len(lihat)
    # Pembanding: periode dengan panjang sama tepat sebelum rentang, bila datanya lengkap.
    sebelum = data[(data["tanggal"] >= mulai - pd.Timedelta(days=panjang)) & (data["tanggal"] < mulai)]
    if len(sebelum) < panjang:
        sebelum = None
    ket = f"dari {panjang} hari sebelumnya"

    batas = produk["batas_stok_menipis_kg"]
    stok = float(lihat["stok_kg"].iloc[-1])
    stok_ekor = float(lihat["stok_ekor"].iloc[-1])
    kg = lihat["penjualan_kg"].sum()
    uang = lihat["pendapatan_rp"].sum()
    habis = int((lihat["stok_kg"] <= 0).sum())

    b1, b2 = st.columns(2)
    kpi(b1, f"Stok per {tp.tanggal(selesai)}", f"{tp.angka(stok, 1)} kg · {tp.angka(stok_ekor)} ekor",
        f"{'+' if stok >= batas else '-'}{tp.angka(abs(stok - batas), 1)} kg dari batas menipis {tp.angka(batas)} kg",
        "Batas stok menipis diambil dari pengaturan toko contoh.")
    kpi(b2, f"Terjual ({nama})", f"{tp.angka(kg, 1)} kg",
        perubahan(kg, sebelum["penjualan_kg"].sum(), ket) if sebelum is not None else None,
        "Dari transaksi selesai; transaksi batal tidak dihitung.")
    b3, b4 = st.columns(2)
    kpi(b3, f"Pendapatan ({nama})", tp.rupiah(uang),
        perubahan(uang, sebelum["pendapatan_rp"].sum(), ket) if sebelum is not None else None,
        "Jumlah total_rp dari transaksi selesai.")
    habis_lama = int((sebelum["stok_kg"] <= 0).sum()) if sebelum is not None else None
    kpi(b4, "Hari stok kosong", f"{habis} dari {panjang} hari",
        (f"{'+' if habis >= habis_lama else '-'}{abs(habis - habis_lama)} hari {ket}" if habis_lama is not None else None),
        "Hari dengan stok 0 kg. Pada hari itu pembeli tidak bisa dilayani.", warna_delta="inverse")
    if tidak_cocok:
        st.warning(f"Pada {len(tidak_cocok)} tanggal, penjualan di riwayat stok berbeda dengan catatan transaksi. "
                   "Angka pendapatan pada tanggal itu perlu dicek.")

    # Grafik stok harian: satu pesan, yaitu berapa lama stok kosong.
    if habis:
        st.markdown(f"#### Stok kosong {habis} dari {panjang} hari")
    else:
        st.markdown(f"#### Stok selalu ada; paling sedikit {tp.angka(lihat['stok_kg'].min(), 1)} kg")
    fig = go.Figure()
    fig.add_scatter(x=lihat["tanggal"], y=lihat["stok_kg"], mode="lines", name="Stok (kg)",
                    line=dict(color=tp.WARNA_UTAMA, width=2), fill="tozeroy", fillcolor="rgba(19,78,65,0.10)",
                    hovertemplate="%{x|%d/%m/%Y}: %{y:,.1f} kg<extra>Stok</extra>")
    panen = lihat[lihat["panen_kg"] > 0]
    if not panen.empty:
        fig.add_scatter(x=panen["tanggal"], y=panen["stok_kg"], mode="markers", name="Hari panen",
                        marker=dict(symbol="triangle-up", size=10, color=tp.WARNA_TERJUAL),
                        hovertemplate="%{x|%d/%m/%Y}: panen<extra></extra>")
    fig.add_hline(y=batas, line_dash="dash", line_color=tp.WARNA_PERINGATAN,
                  annotation_text=f"Batas menipis {tp.angka(batas)} kg", annotation_position="top left",
                  annotation_font_color=tp.WARNA_PERINGATAN)
    fig.update_layout(yaxis_title="kg", xaxis_tickformat="%d/%m/%y")
    grafik(fig, 320)

    # Grafik penjualan mingguan: minggu tidak penuh dipudarkan dan tidak masuk rata-rata.
    minggu = dl.ringkas_mingguan(lihat)
    dihitung = minggu[minggu["penuh"] & minggu["ada_stok"]]
    penuh = minggu[minggu["penuh"]]
    kosong = int((~penuh["ada_stok"]).sum())
    if dihitung.empty:
        st.markdown("#### Belum ada minggu penuh yang ada stoknya di rentang ini")
    else:
        st.markdown(f"#### Saat ada stok, rata-rata terjual {tp.angka(dihitung['penjualan_kg'].mean(), 1)} kg per minggu")
    warna = [tp.WARNA_TERJUAL if p else tp.WARNA_TERJUAL_MUDA for p in minggu["penuh"]]
    keterangan = ["7 hari" if p else f"hanya {n} dari 7 hari" for p, n in zip(minggu["penuh"], minggu["n_hari"])]
    fig = go.Figure()
    fig.add_bar(x=minggu["tanggal"], y=minggu["penjualan_kg"], marker_color=warna, name="Terjual (kg)",
                customdata=[[float(r), k] for r, k in zip(minggu["pendapatan_rp"], keterangan)],
                hovertemplate="Minggu berakhir %{x|%d/%m/%Y} (%{customdata[1]})<br>%{y:,.1f} kg · "
                              "Rp%{customdata[0]:,.0f}<extra></extra>")
    fig.update_layout(yaxis_title="kg per minggu", showlegend=False, xaxis_tickformat="%d/%m/%y")
    grafik(fig, 300)
    kaki(f"{kosong} dari {len(penuh)} minggu penuh tidak ada stok sama sekali dan tidak dihitung dalam rata-rata. "
         "Batang pudar adalah minggu yang terpotong rentang (kurang dari 7 hari), juga tidak dihitung. "
         "Sumber: data contoh di data/sintetis (transaksi, panen, mutasi stok) yang diringkas per hari oleh "
         "notebook model.")


# ---------------------------------------------------------------------------
# Halaman 3: Perkiraan kebutuhan (model, data contoh)
# ---------------------------------------------------------------------------
def halaman_perkiraan() -> None:
    st.title("Perkiraan kebutuhan stok")
    label_sumber("model")
    label_sumber("contoh")
    (data, _), produk = data_pantau()
    akhir = data["tanggal"].max()
    stok_kg = float(data["stok_kg"].iloc[-1])
    stok_ekor = float(data["stok_ekor"].iloc[-1])
    try:
        with st.spinner("Menghitung perkiraan..."):
            hasil = perkiraan_model()
    except Exception:
        st.error("Model belum bisa dimuat di server ini, jadi perkiraan tidak dapat ditampilkan. "
                 "Halaman lain tetap bisa dipakai.")
        return
    mae = pk.mae_per_horizon(dl.muat_evaluasi()).set_index("horizon_hari")
    n_akhir = int(hasil["horizon_hari"].iloc[-1])
    n_minggu = len(hasil)
    tgl_akhir = hasil["tanggal_akhir"].iloc[-1]

    satuan = st.segmented_control("Hitung dalam", ["ekor", "kg"], default="ekor", key="satuan") or "ekor"
    ekor_mode = satuan == "ekor"
    stok = stok_ekor if ekor_mode else stok_kg
    desimal = 0 if ekor_mode else 1
    rasio = stok_ekor / stok_kg if stok_kg > 0 else float(hasil["ekor"].iloc[-1] / hasil["kg"].iloc[-1])
    batas = produk["batas_stok_menipis_kg"] * (rasio if ekor_mode else 1)

    def f(nilai: float) -> str:
        return f"{tp.angka(nilai, desimal)} {satuan}"

    def rentang_minggu(i: int) -> str:
        mulai = akhir + pd.Timedelta(days=7 * (i - 1) + 1)
        return f"{mulai:%d/%m}–{(mulai + pd.Timedelta(days=6)):%d/%m}"

    slot_status = st.container()
    slot_kpi = st.container()
    slot_grafik = st.container()

    # Rencana panen: pemilik bisa mencoba panen tambahan dan langsung melihat dampaknya.
    with st.container(border=True):
        st.markdown("**Coba rencana panen**  \nMasukkan panen yang direncanakan untuk melihat apakah stok jadi cukup.")
        c1, c2 = st.columns(2)
        panen = c1.number_input(f"Jumlah panen ({satuan})", min_value=0.0, value=0.0,
                                step=5.0 if ekor_mode else 1.0, format="%.0f" if ekor_mode else "%.1f",
                                key=f"panen_{satuan}")
        minggu_panen = c2.selectbox("Masuk stok pada", list(range(1, n_minggu + 1)), key="minggu_panen",
                                    format_func=lambda i: f"Minggu {i} ({rentang_minggu(i)})")
        if panen > 0:
            setara = panen / rasio if ekor_mode else panen * rasio
            st.caption(f"Setara sekitar {tp.angka(setara, 1 if ekor_mode else 0)} {'kg' if ekor_mode else 'ekor'}, "
                       f"memakai ukuran ikan stok sekarang ({tp.angka(rasio, 1)} ekor/kg).")

    aktif = panen > 0
    hari_panen = 7.0 * (minggu_panen - 1) if aktif else None
    # Hitung di kedua satuan supaya tanggal dan kekurangan tidak berubah saat satuan diganti.
    panen_satuan = {
        "ekor": panen if ekor_mode else panen * rasio,
        "kg": panen / rasio if ekor_mode else panen,
    }
    stok_satuan = {"ekor": stok_ekor, "kg": stok_kg}
    rencana = {u: pk.rencana_mingguan(hasil, stok_satuan[u], u, panen_satuan[u] if aktif else 0.0,
                                      minggu_panen if aktif else None) for u in ("ekor", "kg")}
    hari_u = [pk.hari_stok_habis(hasil, stok_satuan[u], u, panen_satuan[u] if aktif else 0.0, hari_panen)
              for u in ("ekor", "kg")]
    hari_u = [h for h in hari_u if h is not None]
    hari = min(hari_u) if hari_u else None
    tgl_habis = akhir + pd.Timedelta(days=int(hari)) if hari is not None else None
    tabel = rencana[satuan]
    kurang_ekor = max(0.0, -float(rencana["ekor"]["sisa"].min()))
    kurang_kg = max(0.0, -float(rencana["kg"]["sisa"].min()))

    with slot_status:
        if hari is not None:
            bagian = [f"{tp.angka(kurang_ekor)} ekor"] if kurang_ekor >= 0.5 else []
            bagian += [f"{tp.angka(kurang_kg, 1)} kg"] if kurang_kg >= 0.05 else []
            teks_kurang = f"{bagian[0]} ({bagian[1]})" if len(bagian) == 2 else (bagian[0] if bagian else f(0))
            pesan = (f"**Stok diperkirakan habis sekitar {tp.tanggal(tgl_habis)} ({int(hari)} hari lagi).** "
                     f"Sampai {tp.tanggal(tgl_akhir)} masih kurang sekitar **{teks_kurang}**")
            if aktif:
                pesan += f", walaupun sudah ditambah panen {f(panen)} di minggu {minggu_panen}."
            else:
                pesan += (f". Siapkan panen minimal sebanyak itu sebelum {tp.tanggal(tgl_habis)}, lalu coba "
                          "angkanya di kotak rencana panen di bawah.")
            st.warning(pesan, icon=":material/warning:")
        else:
            sisa_akhir = float(tabel["sisa"].iloc[-1])
            awal = f"Dengan panen {f(panen)} di minggu {minggu_panen}, stok" if aktif else "Stok sekarang"
            st.success(f"**{awal} cukup sampai {tp.tanggal(tgl_akhir)}.** Sisa sekitar {f(sisa_akhir)} di akhir "
                       f"minggu ke-{n_minggu}.", icon=":material/check_circle:")

    with slot_kpi:
        b1, b2, b3 = st.columns(3)
        kpi(b1, f"Stok per {tp.tanggal(akhir)}", f"{tp.angka(stok_ekor)} ekor · {tp.angka(stok_kg, 1)} kg",
            bantuan="Stok terakhir di data contoh.")
        kpi(b2, f"Perkiraan terjual {n_minggu} minggu",
            f"{tp.angka(hasil['ekor'].iloc[-1])} ekor · {tp.angka(hasil['kg'].iloc[-1], 1)} kg",
            f"±{tp.angka(mae.loc[n_akhir, 'mae_ekor'])} ekor · ±{tp.angka(mae.loc[n_akhir, 'mae_kg'], 1)} kg",
            "Penjualan yang terlayani, bukan seluruh permintaan. Angka ± adalah rata-rata meleset model pada "
            "data uji.", warna_delta="off", panah="off", keterangan_delta="rata-rata meleset")
        kpi(b3, "Stok habis sekitar", tp.tanggal(tgl_habis) if tgl_habis is not None else f"Cukup {n_minggu} minggu",
            f"{int(hari)} hari lagi" if hari is not None else None,
            "Dihitung dari perkiraan terjual dan stok sekarang, ditambah rencana panen bila diisi.",
            warna_delta="off", panah="off")

    with slot_grafik:
        st.markdown("#### Sisa stok di akhir tiap minggu")
        x = [f"Sekarang<br>{akhir:%d/%m}"] + [
            f"Minggu {m}<br>{(akhir + pd.Timedelta(days=7 * (m - 1) + 1)):%d/%m}" for m in tabel["minggu"]]
        y = [stok] + list(tabel["sisa"])

        def warna(v: float) -> str:
            return "#9f1239" if v < 0 else (tp.WARNA_PERINGATAN if v < batas else tp.WARNA_UTAMA)

        def label(v: float) -> str:
            return f"kurang {tp.angka(-v, desimal)}" if v < 0 else tp.angka(v, desimal)

        terjual = [None] + list(tabel["terjual"])
        masuk = [0.0] + list(tabel["panen"])
        hover = [f"Stok sekarang: {f(stok)}"] + [
            f"Perkiraan terjual {f(t)}" + (f"<br>Panen masuk {f(p)}" if p > 0 else "")
            + (f"<br>Kurang {f(-s)}" if s < 0 else f"<br>Sisa {f(s)}")
            for t, p, s in zip(terjual[1:], masuk[1:], y[1:])
        ]
        fig = go.Figure()
        fig.add_bar(x=x, y=y, marker_color=[warna(v) for v in y], text=[label(v) for v in y],
                    textposition="outside", cliponaxis=False, customdata=hover,
                    hovertemplate="%{customdata}<extra></extra>")
        fig.add_hline(y=0, line_color="#57534e", line_width=1)
        fig.add_hline(y=batas, line_dash="dash", line_color=tp.WARNA_PERINGATAN,
                      annotation_text=f"Batas menipis {tp.angka(batas, desimal)} {satuan}",
                      annotation_position="top right", annotation_font_color=tp.WARNA_PERINGATAN)
        rendah, tinggi = min(min(y), 0), max(max(y), batas)
        jarak = (tinggi - rendah) * 0.18
        fig.update_layout(showlegend=False, yaxis_title=satuan, xaxis_tickangle=0, xaxis_tickfont_size=11, yaxis_range=[rendah - (jarak if rendah < 0 else 0),
                                                                              tinggi + jarak])
        grafik(fig, 340)
        kaki("Tanggal di bawah tiap minggu adalah hari pertamanya. Hijau: aman. Cokelat: di bawah batas menipis. "
             "Merah: stok tidak cukup, angka di bawah garis nol adalah kekurangannya. Perkiraan terjual per minggu "
             "adalah selisih keluaran model untuk 7, 14, 21, dan 28 hari.")

    rincian = pd.DataFrame({
        "Minggu": [f"Minggu {m}" for m in tabel["minggu"]],
        "Tanggal": [rentang_minggu(m) for m in tabel["minggu"]],
        "Perkiraan terjual": [f(v) for v in tabel["terjual"]],
        "Panen rencana": [f(v) if v > 0 else "–" for v in tabel["panen"]],
        "Sisa akhir minggu": [label(v) + (f" {satuan}" if v >= 0 else f" {satuan}") for v in tabel["sisa"]],
        "Status": ["Kurang" if v < 0 else ("Menipis" if v < batas else "Aman") for v in tabel["sisa"]],
    })
    st.dataframe(rincian, hide_index=True, width="stretch")
    kaki("Yang diperkirakan adalah **penjualan yang terlayani**, bukan seluruh permintaan: saat stok kosong, "
         "pembeli yang datang tidak tercatat. Model dilatih dan diuji pada data contoh yang panennya rutin, "
         "jadi angka ini gambaran cara kerja, bukan angka pasti.")

    with st.expander("Seberapa akurat perkiraan ini?"):
        ev = dl.muat_evaluasi()
        base = ev[ev["model"] == "Baseline_rata28hari"].pivot_table(index="horizon_hari", columns="target",
                                                                     values="MAE")
        akurasi = pd.DataFrame({
            "Total sampai": [f"{h} hari" for h in hasil["horizon_hari"]],
            "Perkiraan (ekor)": [tp.angka(v) for v in hasil["ekor"]],
            "Perkiraan (kg)": [tp.angka(v, 1) for v in hasil["kg"]],
            "Rata-rata meleset (ekor)": [tp.angka(mae.loc[h, "mae_ekor"], 1) for h in hasil["horizon_hari"]],
            "Rata-rata meleset (kg)": [tp.angka(mae.loc[h, "mae_kg"], 2) for h in hasil["horizon_hari"]],
            "Cara sederhana rata-rata 28 hari (kg)": [tp.angka(base.loc[h, "permintaan_kg"], 2)
                                                       for h in hasil["horizon_hari"]],
        })
        st.dataframe(akurasi, hide_index=True, width="stretch")
        minggu = data[data["tanggal"] >= pd.Timestamp("2026-06-01")].set_index("tanggal")
        mingguan = minggu.resample("W-MON", label="left", closed="left").agg({"stok_kg": "max", "penjualan_kg": "sum"})
        kosong = int(((mingguan["stok_kg"] <= 0) & (mingguan["penjualan_kg"] == 0)).sum())
        st.markdown(
            "- Data uji adalah periode terakhir data contoh dan tidak dipakai saat melatih model.\n"
            f"- Catatan jujur: sejak 1 Juni 2026, {kosong} dari {len(mingguan)} minggu tidak ada stok dan tidak ada "
            "penjualan. Minggu seperti itu mudah ditebak, sehingga angka akurasi terlihat lebih baik daripada saat "
            "musim ramai.\n"
            "- Model memberi total untuk 7, 14, 21, dan 28 hari. Tanggal stok habis di antara dua titik itu "
            "ditaksir dengan garis lurus, jadi dibaca sebagai perkiraan kasar.\n"
            "- Rencana panen hanya ditambahkan ke stok; perkiraan terjual tidak dihitung ulang."
        )
    kaki("Model: Random Forest dari notebook model permintaan, keluaran langsung 7/14/21/28 hari. "
         "Angka evaluasi diambil dari hasil ekspor notebook tanpa diubah.")


# ---------------------------------------------------------------------------
# Halaman 4: Tentang data dan unggah
# ---------------------------------------------------------------------------
def halaman_tentang() -> None:
    st.title("Tentang data")
    penjualan, pasar = data_buku()
    (pantau, _), _ = data_pantau()
    bulan_buku = " dan ".join(tp.nama_periode(p) for p in sorted(penjualan["periode"].unique()))
    bulan_pasar = " dan ".join(tp.nama_periode(p) for p in sorted(pasar["periode"].unique()))
    awal, akhir = pantau["tanggal"].min(), pantau["tanggal"].max()
    st.markdown(
        "| Bagian | Sumber | Rentang data | Label |\n|---|---|---|---|\n"
        f"| Buku penjualan 2026 | Buku catatan Mang Ujang, diketik ulang lalu dibersihkan | {bulan_buku}, per bulan "
        "(buku tidak mencatat tanggal transaksi) | Data asli |\n"
        f"| Harga pasar | FishInfo Jatim, harga eceran gurami Kabupaten Jombang (diakses 28 Nov 2026) | {bulan_pasar} "
        "| Data publik |\n"
        f"| Pantau stok dan penjualan | Data contoh buatan tim yang meniru pencatatan di web | {tp.tanggal(awal)} – "
        f"{tp.tanggal(akhir)} | Data contoh (sintetis) |\n"
        f"| Perkiraan kebutuhan | Model Random Forest yang dilatih pada data contoh | 7–28 hari setelah "
        f"{tp.tanggal(akhir)} | Hasil model |\n"
    )
    st.markdown(
        f"**Batasan.** Buku hanya mencatat dua bulan dan tidak mencatat stok, jadi stok dan perkiraan memakai data "
        f"contoh. Data contoh berakhir {tp.tanggal(akhir)}, sehingga angka stok dan perkiraan dihitung per tanggal "
        "itu, bukan per hari ini. Data asli dan data contoh tidak pernah digabung dalam satu angka atau grafik."
    )

    st.subheader("Coba data transaksi sendiri")
    label_sumber("unggahan")
    st.markdown(
        "Unggah CSV transaksi dengan kolom `periode` (contoh `2026-06`) atau `tanggal`, serta `jumlah_ekor`, "
        "`berat_kg`, dan `uang_masuk_rp`. Angka boleh berformat Indonesia, misalnya `1,5` atau `Rp 70.000`. "
        "Data unggahan hanya dipakai selama halaman ini terbuka, tidak disimpan, dan tidak mengganti data buku."
    )
    st.download_button("Unduh template CSV", TEMPLATE_CSV.read_bytes(), file_name="template_transaksi.csv",
                       mime="text/csv")
    berkas = st.file_uploader("Pilih file CSV (maksimal 5 MB)", type=["csv"])
    if berkas is None:
        return
    try:
        data, catatan = baca_transaksi(berkas)
    except ValueError as exc:
        st.error(f"File belum bisa dipakai: {exc}")
        return
    for c in catatan:
        st.warning(c)
    baris = []
    for periode, grup in data.groupby("periode"):
        ind = dl.hitung_indikator(grup)
        baris.append({
            "Periode": tp.nama_periode(periode),
            "Transaksi": ind["jumlah_transaksi"],
            "Uang masuk": tp.rupiah(ind["total_uang_rp"]),
            "Terjual (kg)": tp.angka(ind["total_kg"], 1),
            "Terjual (ekor)": tp.angka(ind["total_ekor"]),
            "Harga rata-rata per kg": tp.rupiah(ind["harga_tertimbang_rp"]),
        })
    st.markdown(f"**{len(data)} baris terbaca.** Ringkasan per periode (data unggahan, belum diverifikasi):")
    st.dataframe(pd.DataFrame(baris), hide_index=True, width="stretch")


# ---------------------------------------------------------------------------
# Navigasi
# ---------------------------------------------------------------------------
halaman = [
    st.Page(halaman_buku, title="Buku penjualan 2026", icon=":material/menu_book:", url_path="buku", default=True),
    st.Page(halaman_pantau, title="Pantau stok dan penjualan", icon=":material/monitoring:", url_path="pantau"),
    st.Page(halaman_perkiraan, title="Perkiraan kebutuhan", icon=":material/trending_up:", url_path="perkiraan"),
    st.Page(halaman_tentang, title="Tentang data", icon=":material/info:", url_path="tentang"),
]
st.navigation(halaman, position="top").run()
st.caption("Tim A26-CS181 · Capstone Asah 2026 · Data contoh dan data asli diberi label terpisah.")

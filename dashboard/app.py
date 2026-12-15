"""Dasbor penjualan dan stok Gurami Konsumsi Mang Ujang (tim A26-CS181).

Jalankan dari root repo:  streamlit run dashboard/app.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import analisis_buku as ab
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
def label_sumber(*jenis: str) -> None:
    """Satu baris label sumber data; beberapa label ditampilkan berdampingan."""
    pilihan = {
        "asli": ("Data asli · buku penjualan UMKM", "green"),
        "publik": ("Data publik · FishInfo Jatim", "blue"),
        "contoh": ("Data contoh (sintetis) · bukan data asli UMKM", "orange"),
        "model": ("Hasil model · dilatih dan diuji pada data contoh", "violet"),
        "unggahan": ("Data unggahan · belum diverifikasi", "gray"),
    }
    st.markdown(" ".join(f":{pilihan[j][1]}-badge[{pilihan[j][0]}]" for j in jenis))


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
    bulan = {p: nama[p].split()[0] for p in periode_ada}

    # Temuan utama: jawaban singkat P1–P6 beserta saran, supaya terbaca tanpa membuka tab.
    # Tiap temuan: satu kalimat temuan dan satu saran yang selalu terlihat; angka lengkap di Rincian.
    with st.container(border=True):
        st.markdown("**Temuan utama dari buku**")
        for t in ab.temuan_utama(penjualan, pasar):
            st.markdown(f"**{t['judul']}.** {t['ringkas']}  \n:material/lightbulb: **Saran:** {t['saran']}")
            with st.expander(f"Rincian {t['judul'].lower()}"):
                st.markdown(f"{t['rincian']}  \nGrafiknya ada di tab **{t['tab']}** di bawah.")
    awal = ab.keterangan_awal_februari()
    if awal:
        st.caption(f"Judul halaman pertama buku Februari bertuliskan \"{awal}\", jadi catatan Februari kemungkinan "
                   "baru dimulai tanggal itu dan belum tentu mewakili sebulan penuh. Buku hanya mencatat dua bulan "
                   "ini, jadi perbandingan dibaca antar-bulan, bukan tren.")

    pilihan = [nama[p] for p in periode_ada] + ["Keduanya"]
    dipilih = st.segmented_control("Periode", pilihan, default=nama[periode_ada[-1]], key="periode",
                                   bind="query-params") or nama[periode_ada[-1]]
    if dipilih == "Keduanya":
        data, kode, pembanding = penjualan, None, None
    else:
        kode = next(p for p, n in nama.items() if n == dipilih)
        data = penjualan[penjualan["periode"] == kode]
        idx = periode_ada.index(kode)
        pembanding = penjualan[penjualan["periode"] == periode_ada[idx - 1]] if idx > 0 else None
    ind = dl.hitung_indikator(data)
    lama = dl.hitung_indikator(pembanding) if pembanding is not None else None
    ket = f"dari {nama[periode_ada[periode_ada.index(kode) - 1]]}" if lama else ""

    def d(kunci: str) -> str | None:
        return perubahan(ind[kunci], lama[kunci], ket) if lama else None

    b1, b2, b3 = st.columns(3)
    kpi(b1, "Uang masuk", tp.rupiah(ind["total_uang_rp"]), d("total_uang_rp"),
        "Jumlah semua uang masuk yang tercatat di buku.")
    kpi(b2, "Jumlah transaksi", tp.angka(ind["jumlah_transaksi"]), d("jumlah_transaksi"),
        "Banyaknya baris penjualan di buku.")
    kpi(b3, "Belanja umum per transaksi", tp.rupiah(ind["median_uang_per_transaksi_rp"]),
        d("median_uang_per_transaksi_rp"),
        f"Nilai tengah (median) uang per transaksi. Rata-ratanya {tp.rupiah(ind['rata_uang_per_transaksi_rp'])}, "
        "lebih tinggi karena ada beberapa pembelian besar.")
    b4, b5, b6 = st.columns(3)
    kpi(b4, "Ikan terjual (kg)", f"{tp.angka(ind['total_kg'], 1)} kg", d("total_kg"),
        "Dari transaksi yang beratnya tercatat.")
    bantuan_ekor = "Dari transaksi yang jumlah ekornya tercatat."
    if lama:
        bantuan_ekor += (f" Naik-turunnya tidak diwarnai karena jumlah ekor ikut ukuran ikan: "
                         f"{tp.angka(ind['ekor_per_kg'], 2)} ekor/kg dibanding {tp.angka(lama['ekor_per_kg'], 2)} "
                         f"ekor/kg {ket}. Ikan lebih besar berarti ekor lebih sedikit untuk berat yang sama.")
    kpi(b5, "Ikan terjual (ekor)", f"{tp.angka(ind['total_ekor'])} ekor", d("total_ekor"), bantuan_ekor,
        warna_delta="off")
    kpi(b6, "Harga rata-rata per kg", tp.rupiah(ind["harga_tertimbang_rp"]), d("harga_tertimbang_rp"),
        "Uang masuk dibagi berat, dari transaksi yang berat dan uangnya tercatat.")
    kaki(f"{ind['jumlah_transaksi']} transaksi, {ind['transaksi_lengkap']} di antaranya tercatat lengkap "
         "(ekor, berat, dan uang).")

    tab = st.tabs(["Ringkasan", "Harga", "Pembelian", "Stok keluar", "Pencatatan"], key="tab", bind="query-params")
    per_bulan = {p: dl.hitung_indikator(g) for p, g in penjualan.groupby("periode")}
    a, b = periode_ada[0], periode_ada[-1]
    warna_bulan = {a: tp.WARNA_TERJUAL_MUDA, b: tp.WARNA_TERJUAL}

    with tab[0]:
        if tab[0].open is not False:
            ukuran = [("Jumlah transaksi", "jumlah_transaksi", lambda v: tp.angka(v)),
                      ("Uang masuk", "total_uang_rp", tp.rupiah),
                      ("Harga rata-rata per kg", "harga_tertimbang_rp", tp.rupiah),
                      ("Berat terjual", "total_kg", lambda v: f"{tp.angka(v, 1)} kg"),
                      ("Ekor terjual", "total_ekor", lambda v: f"{tp.angka(v)} ekor")]
            ubah = [(lbl, per_bulan[b][k] / per_bulan[a][k] - 1, f(per_bulan[a][k]), f(per_bulan[b][k]))
                    for lbl, k, f in ukuran]
            st.markdown(f"#### {bulan[b]} dibanding {bulan[a]}: transaksi lebih banyak, ikan lebih besar, "
                        "harga per kg naik")
            fig = go.Figure()
            fig.add_bar(y=[u[0] for u in ubah][::-1], x=[u[1] * 100 for u in ubah][::-1], orientation="h",
                        marker_color=tp.WARNA_TERJUAL, text=[tp.persen(u[1]) for u in ubah][::-1],
                        textposition="outside", cliponaxis=False,
                        customdata=[[u[2], u[3]] for u in ubah][::-1],
                        hovertemplate=f"%{{y}}<br>{bulan[a]}: %{{customdata[0]}}<br>{bulan[b]}: "
                                      "%{customdata[1]}<extra></extra>")
            lebar = max(abs(u[1]) for u in ubah) * 100 * 1.3
            fig.add_vline(x=0, line_color="#57534e", line_width=1)
            fig.update_layout(xaxis=dict(range=[-lebar * 0.4, lebar], ticksuffix="%", title=None),
                              yaxis=dict(title=None), showlegend=False)
            grafik(fig, 300)
            kaki("Uang masuk naik terutama karena harga per kg naik. Jumlah ekor turun karena ikan "
                 f"{bulan[b]} lebih besar, bukan karena penjualan turun. Arahkan kursor ke batang untuk melihat "
                 "angka kedua bulan.")

    with tab[1]:
        if tab[1].open:
            harga = ab.harga_transaksi(penjualan)
            ps = pasar[pasar["periode"].isin(periode_ada)].set_index("periode")
            if b in ps.index:
                di_dalam = ps.loc[b, "min_rp"] <= per_bulan[b]["harga_median_rp"] <= ps.loc[b, "max_rp"]
                st.markdown(f"#### {bulan[b]}: harga tengah {tp.rupiah(per_bulan[b]['harga_median_rp'])}/kg, "
                            f"{'di dalam' if di_dalam else 'di luar'} rentang harga pasar Jombang")
            label_sumber("asli", "publik")
            rng = np.random.default_rng(7)
            sudah: set[str] = set()
            fig = go.Figure()
            for i, p in enumerate(periode_ada):
                g = harga[harga["periode"] == p]
                if p in ps.index:
                    fig.add_shape(type="rect", x0=i - 0.42, x1=i + 0.42, y0=ps.loc[p, "min_rp"], y1=ps.loc[p, "max_rp"],
                                  fillcolor="rgba(180,83,9,0.12)", line_width=0, layer="below")
                    fig.add_shape(type="line", x0=i - 0.42, x1=i + 0.42, y0=ps.loc[p, "median_rp"],
                                  y1=ps.loc[p, "median_rp"], line=dict(color=tp.WARNA_PASAR, dash="dash", width=1.5))
                for y0, gaya in ((g["batas_bawah"].iloc[0], "dot"), (g["batas_atas"].iloc[0], "dot")):
                    fig.add_shape(type="line", x0=i - 0.3, x1=i + 0.3, y0=y0, y1=y0,
                                  line=dict(color=tp.WARNA_ABU, dash=gaya, width=1))
                med = per_bulan[p]["harga_median_rp"]
                fig.add_shape(type="line", x0=i - 0.3, x1=i + 0.3, y0=med, y1=med,
                              line=dict(color=tp.WARNA_UTAMA, width=3))
                x = i + rng.uniform(-0.18, 0.18, len(g))
                luar = g["harga_di_luar_iqr"].astype(bool).to_numpy()
                for mask, nama_seri, warna, simbol in ((~luar, "Transaksi", tp.WARNA_TERJUAL, "circle"),
                                                      (luar, "Jauh dari harga umum", tp.WARNA_PERINGATAN, "diamond")):
                    if mask.any():
                        gg = g[mask]
                        fig.add_scatter(x=x[mask], y=gg["harga_per_kg_rp"], mode="markers", name=nama_seri,
                                        legendgroup=nama_seri, showlegend=nama_seri not in sudah,
                                        marker=dict(color=warna, size=9 if simbol == "circle" else 12, symbol=simbol,
                                                    line=dict(color="white", width=1)),
                                        customdata=[[r, e, k, u] for r, e, k, u in zip(
                                            gg["ref"], gg["jumlah_ekor"].fillna(0), gg["berat_kg"],
                                            gg["uang_masuk_rp"])],
                                        hovertemplate="%{customdata[0]}<br>Rp%{y:,.0f}/kg · %{customdata[2]} kg · "
                                                      "Rp%{customdata[3]:,.0f}<extra></extra>")
                        sudah.add(nama_seri)
            fig.add_scatter(x=[None], y=[None], mode="lines", name="Harga tengah buku",
                            line=dict(color=tp.WARNA_UTAMA, width=3))
            fig.add_scatter(x=[None], y=[None], mode="lines", name="Batas wajar (IQR)",
                            line=dict(color=tp.WARNA_ABU, dash="dot"))
            fig.add_scatter(x=[None], y=[None], mode="lines", name="Pasar Jombang (median, pita = rentang)",
                            line=dict(color=tp.WARNA_PASAR, dash="dash"))
            fig.update_layout(xaxis=dict(tickvals=list(range(len(periode_ada))), ticktext=[nama[p] for p in periode_ada],
                                         range=[-0.6, len(periode_ada) - 0.4], zeroline=False, showgrid=False),
                              yaxis=dict(title="Rp per kg", tickformat=",.0f", rangemode="normal"))
            grafik(fig, 380)
            ringkas = pd.DataFrame([{
                "Bulan": nama[p],
                "Harga rata-rata": tp.rupiah(per_bulan[p]["harga_tertimbang_rp"]),
                "Harga tengah": tp.rupiah(per_bulan[p]["harga_median_rp"]),
                "Termurah–termahal": f"{tp.rupiah(per_bulan[p]['harga_min_rp'])}–{tp.rupiah(per_bulan[p]['harga_maks_rp'])}",
                "Pasar Jombang (tengah, rentang)": (f"{tp.rupiah(ps.loc[p, 'median_rp'])} "
                                                    f"({tp.rupiah(ps.loc[p, 'min_rp'])}–{tp.rupiah(ps.loc[p, 'max_rp'])})")
                if p in ps.index else "–",
            } for p in periode_ada])
            st.dataframe(ringkas, hide_index=True, width="stretch")
            luar = harga[harga["harga_di_luar_iqr"].astype(bool)]
            if len(luar):
                st.markdown(f"**{len(luar)} transaksi harganya jauh di atas harga umum bulannya** (di luar batas "
                            "wajar IQR). Menurut UMKM, beda harga yang jauh dalam satu bulan berasal dari biaya "
                            "COD/ongkir.")
                st.dataframe(pd.DataFrame({
                    "Di buku": luar["ref"], "Bulan": luar["periode"].map(bulan),
                    "Ekor": luar["jumlah_ekor"].map(lambda v: tp.angka(v)),
                    "Berat": luar["berat_kg"].map(lambda v: f"{tp.angka(v, 2)} kg"),
                    "Uang": luar["uang_masuk_rp"].map(tp.rupiah),
                    "Harga per kg": luar["harga_per_kg_rp"].map(tp.rupiah),
                }), hide_index=True, width="stretch")
            kaki("Harga tengah = harga yang paling umum (median). Batas wajar dihitung dengan metode IQR per bulan. "
                 "Harga pasar: harga eceran gurami Kabupaten Jombang di FishInfo Jatim (diakses 28 Nov 2026), "
                 "4 catatan per bulan, disimpan terpisah dan tidak digabung dengan data UMKM.")

    with tab[2]:
        if tab[2].open:
            dist = dl.distribusi_berat(penjualan)
            umum = dist.groupby("kelompok_berat", observed=False)["jumlah_transaksi"].sum().idxmax()
            st.markdown(f"#### Pembelian paling sering {umum} per transaksi")
            fig = go.Figure()
            jumlah = dist.groupby("periode")["jumlah_transaksi"].sum()
            tertinggi = 0.0
            for p in periode_ada:
                bagian = dist[dist["periode"] == p]
                pct = bagian["jumlah_transaksi"] / jumlah[p] * 100
                tertinggi = max(tertinggi, float(pct.max()))
                fig.add_bar(name=f"{nama[p]} ({jumlah[p]} transaksi)", x=bagian["kelompok_berat"].astype(str),
                            y=pct, marker_color=warna_bulan[p], text=[f"{tp.angka(v)}%" for v in pct],
                            textposition="outside", customdata=bagian["jumlah_transaksi"],
                            hovertemplate="%{x}: %{y:.0f}% (%{customdata} dari " + str(jumlah[p])
                                          + " transaksi)<extra>" + nama[p] + "</extra>")
            fig.update_layout(barmode="group", xaxis_title="Berat ikan per transaksi",
                              yaxis_title="Persen transaksi bulan itu", yaxis_range=[0, tertinggi * 1.25],
                              yaxis_ticksuffix="%")
            grafik(fig, 320)
            kaki("Persen dihitung terhadap transaksi yang beratnya tercatat di bulan yang sama, karena jumlah "
                 "transaksi kedua bulan berbeda.")

            ekor = ab.ekor_per_kg_transaksi(penjualan)
            lo, hi = ab.UKURAN_UMKM
            ket = [f"{bulan[p]} {tp.angka(per_bulan[p]['ekor_per_kg'], 2)}" for p in periode_ada]
            st.markdown(f"#### Ukuran ikan (ekor per kg): {', '.join(ket)}; ukuran menurut UMKM 3–4 ekor/kg")
            rng = np.random.default_rng(11)
            fig = go.Figure()
            fig.add_hrect(y0=lo, y1=hi, fillcolor="rgba(19,78,65,0.10)", line_width=0,
                          annotation_text="Ukuran menurut UMKM: 3–4 ekor/kg", annotation_position="top left",
                          annotation_font_color=tp.WARNA_UTAMA)
            for i, p in enumerate(periode_ada):
                g = ekor[ekor["periode"] == p]
                fig.add_scatter(x=i + rng.uniform(-0.18, 0.18, len(g)), y=g["ekor_per_kg"], mode="markers",
                                name=nama[p], marker=dict(color=warna_bulan[p], size=9,
                                                          line=dict(color="white", width=1)),
                                customdata=np.column_stack([g["ref"], g["jumlah_ekor"], g["berat_kg"]]),
                                hovertemplate="%{customdata[0]}<br>%{customdata[1]} ekor / %{customdata[2]} kg = "
                                              "%{y:.2f} ekor/kg<extra></extra>")
                med = per_bulan[p]["ekor_per_kg"]
                fig.add_shape(type="line", x0=i - 0.3, x1=i + 0.3, y0=med, y1=med,
                              line=dict(color=tp.WARNA_UTAMA, width=3))
                fig.add_annotation(x=i + 0.32, y=med, text=f"tengah {tp.angka(med, 2)}", showarrow=False,
                                   xanchor="left", font=dict(color=tp.WARNA_UTAMA))
            fig.update_layout(showlegend=False, yaxis=dict(title="ekor per kg", rangemode="tozero"),
                              xaxis=dict(tickvals=list(range(len(periode_ada))),
                                         ticktext=[nama[p] for p in periode_ada], range=[-0.6, len(periode_ada) - 0.2],
                                         zeroline=False, showgrid=False))
            grafik(fig, 320)
            kaki("Setiap titik satu transaksi yang ekor dan beratnya tercatat. Makin besar angkanya, makin kecil "
                 "ikannya. Garis hijau tebal = nilai tengah bulan itu.")

    with tab[3]:
        if tab[3].open:
            keluar = ab.stok_keluar(penjualan)
            habis = ab.titik_habis(penjualan, b)
            satuan = st.segmented_control("Satuan", ["ekor", "kg"], default="ekor", key="satuan_buku") or "ekor"
            kolom = "ekor_kumulatif" if satuan == "ekor" else "kg_kumulatif"
            st.markdown(f"#### {bulan[b]}: {tp.angka(per_bulan[b]['total_ekor'])} ekor "
                        f"({tp.angka(per_bulan[b]['total_kg'], 1)} kg) keluar, stok tercatat habis setelah "
                        f"transaksi ke-{int(habis['urutan'])}")
            fig = go.Figure()
            for p in periode_ada:
                g = keluar[keluar["periode"] == p]
                fig.add_scatter(x=g["urutan"], y=g[kolom], mode="lines+markers", name=nama[p],
                                line=dict(color=warna_bulan[p], width=2.5), marker=dict(size=5),
                                customdata=g["ref"],
                                hovertemplate="Transaksi ke-%{x} (%{customdata})<br>%{y:,.1f} " + satuan
                                              + " sejak awal bulan<extra>" + nama[p] + "</extra>")
                tulis = g[g["tertulis_habis"].astype(bool)]
                if len(tulis):
                    fig.add_scatter(x=tulis["urutan"], y=tulis[kolom], mode="markers", name="Tertulis \"habis\"",
                                    marker=dict(symbol="x", size=12, color=tp.WARNA_PERINGATAN),
                                    customdata=tulis["ref"],
                                    hovertemplate="Tertulis \"habis\" (%{customdata})<extra></extra>")
            fig.add_scatter(x=[habis["urutan"]], y=[habis[kolom]], mode="markers+text", name="Stok habis",
                            marker=dict(symbol="star", size=16, color="#9f1239"), text=[f"habis ({habis['ref']})"],
                            textposition="middle left", hovertemplate="Stok habis (%{text})<extra></extra>")
            fig.update_layout(xaxis_title="Transaksi ke- (urutan baris di buku)", yaxis_title=f"{satuan} keluar")
            grafik(fig, 360)
            kosong = int(penjualan["berat_kg"].isna().sum())
            kaki("Urutan baris di buku dianggap urutan waktu. Titik habis = transaksi terakhir Juni, karena UMKM "
                 "menyatakan stok layak jual tahun itu sudah habis. Tulisan \"habis\" di tiga baris lain dicatat "
                 "sebagai temuan, bukan titik habis, karena penjualan masih berlanjut setelahnya."
                 + (f" Pada satuan kg, {kosong} transaksi tanpa berat dihitung 0, jadi garisnya lebih rendah dari "
                    "sebenarnya." if satuan == "kg" else ""))
            st.page_link(halaman[1], label="Contoh naik-turun stok: halaman Pantau",
                         icon=":material/monitoring:")

    with tab[4]:
        if tab[4].open:
            kual = ab.kualitas(penjualan).set_index("periode")
            total_tidak = int(kual["tidak_lengkap"].sum())
            st.markdown(f"#### {total_tidak} dari {int(kual['transaksi'].sum())} transaksi tidak lengkap; "
                        "yang paling sering kosong adalah berat")
            k = st.columns(len(periode_ada))
            for kolom_kpi, p in zip(k, periode_ada):
                kpi(kolom_kpi, f"Tercatat lengkap, {nama[p]}", tp.angka(kual.loc[p, "persen_lengkap"] * 100) + "%",
                    f"{int(kual.loc[p, 'lengkap'])} dari {int(kual.loc[p, 'transaksi'])} transaksi",
                    "Lengkap = jumlah ekor, berat, dan uang masuk tercatat.", warna_delta="off", panah="off")
            fig = go.Figure()
            isian = [("Berat", "berat_kosong"), ("Jumlah ekor", "ekor_kosong"), ("Uang masuk", "uang_kosong")]
            for p in periode_ada:
                nilai = [int(kual.loc[p, c]) for _, c in isian]
                fig.add_bar(name=nama[p], x=[n for n, _ in isian], y=nilai, marker_color=warna_bulan[p],
                            text=nilai, textposition="outside",
                            hovertemplate="%{x} kosong: %{y} transaksi<extra>" + nama[p] + "</extra>")
            fig.update_layout(barmode="group", yaxis_title="Transaksi dengan isian kosong",
                              yaxis_range=[0, kual[[c for _, c in isian]].to_numpy().max() * 1.3])
            grafik(fig, 280)
            st.markdown("**Selisih hitungan tulisan tangan.** Uang masuk cocok dengan total berjalan, tetapi "
                        "subtotal ekor dan berat yang ditulis pemilik berbeda dengan hitungan ulang:")
            st.dataframe(ab.SELISIH_SUBTOTAL, hide_index=True, width="stretch")
            koreksi = penjualan[penjualan["catatan_cleaning"].fillna("").str.contains("tertulis")]
            for _, r in koreksi.iterrows():
                st.markdown(f"- {ab.ref_pendek(r['ref_sumber'])}: {r['catatan_cleaning']}.")
            st.markdown("**Tidak pernah dicatat di buku:** " + ", ".join(ab.TIDAK_DICATAT) + ".")
            kaki("Sumber selisih subtotal: pemeriksaan buku saat pengetikan ulang (catatan pengumpulan data). "
                 "Isian kosong dihitung dari data hasil pembersihan.")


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
    k1, k2 = st.columns([3, 1], vertical_alignment="bottom")
    pilih = k1.segmented_control("Rentang waktu", list(rentang), default="90 hari", key="rentang",
                                 bind="query-params") or "90 hari"
    satuan = k2.segmented_control("Hitung dalam", ["ekor", "kg"], default="ekor", key="satuan",
                                  bind="query-params") or "ekor"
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

    ekor = satuan == "ekor"
    kol_stok = "stok_ekor" if ekor else "stok_kg"
    kol_jual = "penjualan_ekor" if ekor else "penjualan_kg"

    def f(v: float) -> str:
        return f"{tp.angka(v)} ekor" if ekor else f"{tp.angka(v, 1)} kg"

    rasio = produk["rata_ikan_per_kg"]
    batas_kg = produk["batas_stok_menipis_kg"]
    batas = round(batas_kg * rasio) if ekor else batas_kg
    teks_batas = (f"±{tp.angka(batas)} ekor" if ekor else f"{tp.angka(batas)} kg")
    stok = float(lihat[kol_stok].iloc[-1])
    jual = lihat[kol_jual].sum()
    uang = lihat["pendapatan_rp"].sum()
    n_trx = int(lihat["jumlah_transaksi"].sum())
    habis = int((lihat["stok_kg"] <= 0).sum())

    b1, b2 = st.columns(2)
    kpi(b1, f"Stok per {tp.tanggal(selesai)}", f(stok),
        f"{'+' if stok >= batas else '-'}{f(abs(stok - batas))} dari batas menipis {teks_batas}",
        f"Batas stok menipis {tp.angka(batas_kg)} kg diambil dari pengaturan toko contoh"
        + (f"; dalam ekor dihitung dengan ukuran rata-rata {tp.angka(rasio, 1)} ekor/kg." if ekor else "."))
    kpi(b2, f"Terjual ({nama})", f(jual),
        perubahan(jual, sebelum[kol_jual].sum(), ket) if sebelum is not None else None,
        f"Dari {tp.angka(n_trx)} transaksi selesai; transaksi batal tidak dihitung.")
    b3, b4 = st.columns(2)
    kpi(b3, f"Pendapatan ({nama})", tp.rupiah_singkat(uang),
        perubahan(uang, sebelum["pendapatan_rp"].sum(), ket) if sebelum is not None else None,
        f"Tepatnya {tp.rupiah(uang)}: jumlah total_rp dari transaksi selesai.")
    habis_lama = int((sebelum["stok_kg"] <= 0).sum()) if sebelum is not None else None
    kpi(b4, "Hari stok kosong", f"{habis} dari {panjang} hari",
        (f"{'+' if habis >= habis_lama else '-'}{abs(habis - habis_lama)} hari {ket}" if habis_lama is not None else None),
        "Hari dengan stok 0 di akhir hari. Pada hari itu pembeli tidak bisa dilayani.", warna_delta="inverse")
    if tidak_cocok:
        st.warning(f"Pada {len(tidak_cocok)} tanggal, penjualan di riwayat stok berbeda dengan catatan transaksi. "
                   "Angka pendapatan pada tanggal itu perlu dicek.")

    tab = st.tabs(["Stok", "Penjualan", "Musim"], key="tab", bind="query-params")

    with tab[0]:
        if tab[0].open is not False:
            _pantau_stok(lihat, mulai, selesai, panjang, habis, ekor, kol_stok, batas, teks_batas, f)
    with tab[1]:
        if tab[1].open:
            _pantau_penjualan(lihat, mulai, selesai, panjang, ekor, kol_jual, f)
    with tab[2]:
        if tab[2].open:
            _pantau_musim(data, ekor, kol_jual, f)


def _pantau_stok(lihat, mulai, selesai, panjang, habis, ekor, kol_stok, batas, teks_batas, f) -> None:
    if habis:
        st.markdown(f"#### Stok kosong {habis} dari {panjang} hari")
    else:
        st.markdown(f"#### Stok selalu ada; paling sedikit {f(lihat[kol_stok].min())}")
    satu = "ekor" if ekor else "kg"
    fig = go.Figure()
    fig.add_scatter(x=lihat["tanggal"], y=lihat[kol_stok], mode="lines", name=f"Stok ({satu})",
                    line=dict(color=tp.WARNA_UTAMA, width=2), fill="tozeroy", fillcolor="rgba(19,78,65,0.10)",
                    hovertemplate=f"%{{x|%d/%m/%Y}}: %{{y:,.{0 if ekor else 1}f}} {satu}<extra>Stok</extra>")
    panen = lihat[lihat["panen_kg"] > 0]
    if not panen.empty:
        fig.add_scatter(x=panen["tanggal"], y=panen[kol_stok], mode="markers", name="Hari panen",
                        marker=dict(symbol="triangle-up", size=10, color=tp.WARNA_TERJUAL),
                        hovertemplate="%{x|%d/%m/%Y}: panen<extra></extra>")
    fig.add_hline(y=batas, line_dash="dash", line_color=tp.WARNA_PERINGATAN,
                  annotation_text=f"Batas menipis {teks_batas}", annotation_position="top left",
                  annotation_font_color=tp.WARNA_PERINGATAN)
    fig.update_layout(yaxis_title=satu, xaxis_tickformat="%d/%m/%y", showlegend=False)
    grafik(fig, 320)

    nr = dl.neraca_stok(mulai, selesai)
    st.markdown(f"##### Neraca stok {tp.tanggal(mulai)} sampai {tp.tanggal(selesai)}")
    baris = [
        ("Stok awal", f"awal hari {tp.tanggal(mulai)}", nr["awal_ekor"], nr["awal_kg"]),
        ("+ Masuk dari panen", "ikan layak jual yang masuk kolam penjualan", nr["masuk_ekor"], nr["masuk_kg"]),
        ("− Terjual", "transaksi selesai", nr["terjual_ekor"], nr["terjual_kg"]),
        ("− Ikan mati", "contoh (asumsi)", nr["mati_ekor"], nr["mati_kg"]),
        ("± Koreksi hitung ulang", "contoh (asumsi), negatif = stok berkurang", nr["koreksi_ekor"], nr["koreksi_kg"]),
        ("= Stok akhir", f"akhir hari {tp.tanggal(selesai)}", nr["akhir_ekor"], nr["akhir_kg"]),
    ]
    st.dataframe(pd.DataFrame({
        "Komponen": [b[0] for b in baris],
        "Ekor": [tp.angka(b[2]) for b in baris],
        "Kg": [tp.angka(b[3], 2) for b in baris],
        "Keterangan": [b[1] for b in baris],
    }), hide_index=True, width="stretch")
    catatan = []
    if nr["n_batal"]:
        catatan.append(f"{nr['n_batal']} transaksi dibatalkan di rentang ini; stoknya sudah dikembalikan, "
                       "jadi tidak dihitung terjual.")
    panen_kg, panen_ekor = lihat["panen_kg"].sum(), lihat["panen_ekor"].sum()
    if panen_kg - nr["masuk_kg"] > 0.005:
        catatan.append(f"Panen ditimbang {tp.angka(panen_kg, 2)} kg ({tp.angka(panen_ekor)} ekor); "
                       f"{tp.angka(panen_ekor - nr['masuk_ekor'])} ekor ({tp.angka(panen_kg - nr['masuk_kg'], 2)} kg) "
                       "dikembalikan ke kolam budidaya karena belum layak jual, jadi tidak masuk stok.")
    if abs(nr["akhir_kg"] - float(lihat["stok_kg"].iloc[-1])) > 1e-6:
        st.warning("Stok akhir di neraca berbeda dengan stok harian. Data mutasi perlu dicek.")
    kaki(" ".join(catatan + ["Sumber: data contoh di data/sintetis/mutasi_stok.csv."]))


def _pantau_penjualan(lihat, mulai, selesai, panjang, ekor, kol_jual, f) -> None:
    ukuran = st.segmented_control("Ukuran", ["Terjual", "Pendapatan", "Transaksi"], default="Terjual",
                                  key="ukuran", bind="query-params") or "Terjual"
    frek = dl.frekuensi_otomatis(panjang)
    satuan_waktu = {"harian": "hari", "mingguan": "minggu", "bulanan": "bulan"}[frek]
    rk = dl.ringkas_periode(lihat, frek)
    kolom = {"Terjual": kol_jual, "Pendapatan": "pendapatan_rp", "Transaksi": "jumlah_transaksi"}[ukuran]
    format_nilai = {"Terjual": f, "Pendapatan": tp.rupiah,
                    "Transaksi": lambda v: f"{tp.angka(v, 1 if v % 1 else 0)} transaksi"}[ukuran]
    dihitung = rk[rk["penuh"] & rk["ada_stok"]]
    if dihitung.empty:
        st.markdown(f"#### Belum ada {satuan_waktu} penuh yang ada stoknya di rentang ini")
    else:
        rata = dihitung[kolom].mean()
        kata = {"Terjual": "terjual", "Pendapatan": "pendapatan", "Transaksi": "ada"}[ukuran]
        st.markdown(f"#### Saat ada stok, rata-rata {kata} {format_nilai(rata)} per {satuan_waktu}")

    def label(r) -> str:
        if frek == "harian":
            return tp.tanggal(r["mulai"])
        if frek == "mingguan":
            return f"{r['mulai']:%d/%m}–{r['akhir']:%d/%m/%Y}"
        return f"{tp.NAMA_BULAN[r['mulai'].month]} {r['mulai'].year}"

    def catatan(r) -> str:
        if not r["penuh"]:
            return f" (hanya {r['n_hari']} hari masuk rentang)"
        if not r["ada_stok"]:
            return " (tidak ada stok)"
        return ""

    warna = [tp.WARNA_TERJUAL if p and s else tp.WARNA_TERJUAL_MUDA for p, s in zip(rk["penuh"], rk["ada_stok"])]
    data_hover = [[label(r) + catatan(r), f(r[kol_jual]), tp.rupiah(r["pendapatan_rp"]),
                   tp.angka(r["jumlah_transaksi"])] for _, r in rk.iterrows()]
    fig = go.Figure()
    fig.add_bar(x=rk["mulai"], y=rk[kolom], marker_color=warna, customdata=data_hover,
                hovertemplate="%{customdata[0]}<br>Terjual %{customdata[1]}<br>Pendapatan %{customdata[2]}<br>"
                              "%{customdata[3]} transaksi<extra></extra>")
    if not dihitung.empty:
        fig.add_hline(y=rata, line_dash="dot", line_color=tp.WARNA_ABU, annotation_text="rata-rata saat ada stok",
                      annotation_position="top left", annotation_font_color=tp.WARNA_ABU)
    judul_y = {"Terjual": "ekor" if ekor else "kg", "Pendapatan": "Rp", "Transaksi": "transaksi"}[ukuran]
    fig.update_layout(yaxis=dict(title=f"{judul_y} per {satuan_waktu}", tickformat=",.0f"), showlegend=False,
                      xaxis=dict(tickformat={"harian": "%d/%m", "mingguan": "%d/%m/%y", "bulanan": "%m/%Y"}[frek]),
                      bargap=0.15)
    grafik(fig, 320)
    kosong = int((rk["penuh"] & ~rk["ada_stok"]).sum())
    kaki(f"Rentang {panjang} hari ditampilkan per {satuan_waktu} (harian sampai 45 hari, mingguan sampai 1 tahun, "
         f"selebihnya bulanan). Batang pudar tidak masuk rata-rata: {satuan_waktu} yang terpotong rentang, atau "
         f"{satuan_waktu} tanpa stok ({kosong} di rentang ini). Arahkan kursor ke batang untuk melihat ketiga ukuran.")

    ambil = dl.cara_pengambilan(mulai, selesai)
    total = int(ambil["transaksi"].sum())
    if total:
        st.markdown("##### Cara pengambilan")
        fig = go.Figure()
        fig.add_bar(y=ambil["cara"][::-1], x=ambil["transaksi"][::-1], orientation="h", marker_color=tp.WARNA_TERJUAL,
                    text=[f"{n} ({tp.persen(n / total, tanda=False)})" for n in ambil["transaksi"][::-1]],
                    textposition="outside", cliponaxis=False,
                    hovertemplate="%{y}: %{x} transaksi<extra></extra>")
        fig.update_layout(xaxis=dict(title="transaksi", range=[0, ambil["transaksi"].max() * 1.35]),
                          yaxis_title=None, showlegend=False)
        grafik(fig, 200)
        kaki(f"{total} transaksi selesai di rentang ini. Biaya COD dan antar tidak dicatat terpisah dari harga ikan, "
             "jadi harga antar cara tidak dibandingkan. Proporsi cara pengambilan di data contoh adalah asumsi.")


def _pantau_musim(data, ekor, kol_jual, f) -> None:
    bulanan = dl.ringkas_periode(data, "bulanan")
    bulanan["tahun"], bulanan["bulan"] = bulanan["mulai"].dt.year, bulanan["mulai"].dt.month
    rata = bulanan.groupby("bulan")[kol_jual].mean()
    ramai = [tp.NAMA_BULAN[b] for b in rata.sort_values(ascending=False).index[:3]]
    sepi = [b for b in range(1, 13) if rata.get(b, 0) == 0]
    teks_sepi = (f"; {tp.NAMA_BULAN[sepi[0]]}–{tp.NAMA_BULAN[sepi[-1]]} tidak ada penjualan"
                 if sepi and sepi == list(range(sepi[0], sepi[-1] + 1)) else "")
    st.markdown(f"#### Data contoh: paling ramai di {ramai[0]}, {ramai[1]}, dan {ramai[2]}{teks_sepi}")
    label_sumber("contoh")
    singkat = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    tahun = sorted(bulanan["tahun"].unique())
    palet = [tp.WARNA_TERJUAL_MUDA, "#0ea5e9", tp.WARNA_TERJUAL, tp.WARNA_UTAMA]
    fig = go.Figure()
    for i, th in enumerate(tahun):
        g = bulanan[bulanan["tahun"] == th]
        warna = palet[i - len(tahun) + len(palet)] if len(tahun) <= len(palet) else tp.WARNA_TERJUAL
        fig.add_scatter(
            x=g["bulan"], y=g[kol_jual], mode="lines+markers", name=str(th), line=dict(color=warna, width=2),
            legendgroup=str(th), showlegend=False,
            marker=dict(size=8, color=[warna if p else "white" for p in g["penuh"]], line=dict(color=warna, width=2)),
            customdata=[[f"{tp.NAMA_BULAN[b]} {th}", f(v), "" if p else f" (hanya {n} hari data)"]
                        for b, v, p, n in zip(g["bulan"], g[kol_jual], g["penuh"], g["n_hari"])],
            hovertemplate="%{customdata[0]}: %{customdata[1]}%{customdata[2]}<extra></extra>")
        fig.add_scatter(x=[None], y=[None], mode="lines+markers", name=str(th), legendgroup=str(th),
                        line=dict(color=warna, width=2), marker=dict(size=8, color=warna))
    fig.update_layout(xaxis=dict(tickvals=list(range(1, 13)), ticktext=singkat, range=[0.6, 12.4], zeroline=False),
                      yaxis=dict(title=f"{'ekor' if ekor else 'kg'} terjual per bulan", rangemode="tozero"),
                      legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0))
    grafik(fig, 340)
    kaki("Pola ini mengikuti aturan pembuatan data contoh (ramai saat puasa dan Idul Fitri, Idul Adha, dan menjelang "
         "Tahun Baru; Juli–November tanpa stok), bukan temuan dari data asli. Hari raya maju sekitar 11 hari tiap "
         "tahun, jadi bulan ramainya ikut bergeser. Titik kosong = bulan yang datanya tidak penuh. Grafik ini memakai "
         "semua data contoh dan tidak mengikuti pilihan rentang di atas.")


# ---------------------------------------------------------------------------
# Halaman 3: Perkiraan kebutuhan (model, data contoh)
# ---------------------------------------------------------------------------
def halaman_perkiraan() -> None:
    st.title("Perkiraan kebutuhan stok")
    label_sumber("model", "contoh")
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

    satuan = st.segmented_control("Hitung dalam", ["ekor", "kg"], default="ekor", key="satuan",
                                  bind="query-params") or "ekor"
    ekor_mode = satuan == "ekor"
    stok = stok_ekor if ekor_mode else stok_kg
    desimal = 0 if ekor_mode else 1
    rasio = stok_ekor / stok_kg if stok_kg > 0 else float(hasil["ekor"].iloc[-1] / hasil["kg"].iloc[-1])
    # Batas menipis dalam ekor memakai ukuran rata-rata di pengaturan toko, sama dengan halaman Pantau.
    batas = round(produk["batas_stok_menipis_kg"] * produk["rata_ikan_per_kg"]) if ekor_mode \
        else produk["batas_stok_menipis_kg"]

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
            if not ekor_mode:
                bagian = bagian[::-1]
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
        lain = "kg" if ekor_mode else "ekor"

        def f_lain(nilai_ekor: float, nilai_kg: float) -> str:
            return f"{tp.angka(nilai_kg, 1)} kg" if ekor_mode else f"{tp.angka(nilai_ekor)} ekor"

        jual_ekor, jual_kg = float(hasil["ekor"].iloc[-1]), float(hasil["kg"].iloc[-1])
        mae_ekor, mae_kg = float(mae.loc[n_akhir, "mae_ekor"]), float(mae.loc[n_akhir, "mae_kg"])
        kpi(b1, f"Stok per {tp.tanggal(akhir)}", f(stok), f"setara {f_lain(stok_ekor, stok_kg)}",
            "Stok terakhir di data contoh.", warna_delta="off", panah="off")
        kpi(b2, f"Perkiraan terjual {n_minggu} minggu", f(jual_ekor if ekor_mode else jual_kg),
            f"±{f(mae_ekor if ekor_mode else mae_kg)}",
            f"Dalam {lain}: {f_lain(jual_ekor, jual_kg)} ±{f_lain(mae_ekor, mae_kg)}. Penjualan yang terlayani, "
            "bukan seluruh permintaan. Angka ± adalah rata-rata meleset model pada data uji.",
            warna_delta="off", panah="off", keterangan_delta="rata-rata meleset")
        kpi(b3, "Stok habis sekitar",
            tp.tanggal_singkat(tgl_habis) if tgl_habis is not None else f"Cukup {n_minggu} minggu",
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
                      annotation_text=f"Batas menipis {'±' if ekor_mode else ''}{tp.angka(batas, desimal)} {satuan}",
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

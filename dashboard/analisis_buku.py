"""Perhitungan untuk halaman Buku penjualan 2026 (data asli), mengikuti jawaban P1–P6.

Semua angka dihitung dari data/processed dan data/raw. Definisi mengikuti notebook analisis
dan docs/pertanyaan_bisnis.md: batas IQR k = 1,5 per periode, urutan baris buku dianggap
urutan waktu, dan titik habis = transaksi terakhir Juni 2026.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

import data_loader as dl

# Ukuran ikan menurut UMKM (pertanyaan bisnis P4).
UKURAN_UMKM = (3.0, 4.0)

# Selisih subtotal tulisan pemilik dengan hitungan ulang. Angka subtotal tertulis tidak ada di
# file data, hanya di docs/catatan_gathering.md (bagian assessing), jadi ditulis di sini apa adanya.
SELISIH_SUBTOTAL = pd.DataFrame([
    {"Bagian buku": "Februari, total ekor", "Tertulis": "344 ekor", "Hitung ulang": "343 ekor", "Selisih": "−1 ekor"},
    {"Bagian buku": "Juni hal. 4, subtotal ekor", "Tertulis": "154 ekor", "Hitung ulang": "164 ekor",
     "Selisih": "+10 ekor"},
    {"Bagian buku": "Juni hal. 4, subtotal berat", "Tertulis": "39,790 kg", "Hitung ulang": "39,740 kg",
     "Selisih": "−0,05 kg"},
    {"Bagian buku": "Juni hal. 5–6, ekor kumulatif", "Tertulis": "297 ekor", "Hitung ulang": "295 ekor",
     "Selisih": "−2 ekor"},
])

# Informasi yang tidak pernah dicatat di buku (jawaban P6 notebook analisis).
TIDAK_DICATAT = ["tanggal transaksi", "harga per kg", "cara pengambilan", "ongkir", "stok masuk"]


def buku_mentah() -> pd.DataFrame:
    df = pd.read_csv(dl.DATA_DIR / "raw" / "buku_ketik_ulang.csv")
    df["id_penjualan"] = "PJ" + df["id"].astype(str).str.zfill(3)
    return df


def keterangan_awal_februari() -> str | None:
    """Tulisan waktu di judul halaman pertama buku Februari, bila ada."""
    mentah = buku_mentah()
    feb = mentah[mentah["periode_catatan"] == "2026-02"].sort_values("id")
    if feb.empty or pd.isna(feb["keterangan_waktu"].iloc[0]):
        return None
    return str(feb["keterangan_waktu"].iloc[0])


def ref_pendek(ref: str) -> str:
    """'buku hal. 4 baris 15' menjadi 'hal. 4 baris 15'."""
    return re.sub(r"^buku\s+", "", str(ref))


def batas_iqr(nilai: pd.Series, k: float = 1.5) -> tuple[float, float]:
    """Sama dengan fungsi batas_iqr di notebook analisis (np.percentile)."""
    q25, q75 = np.percentile(nilai, 25), np.percentile(nilai, 75)
    return q25 - (q75 - q25) * k, q75 + (q75 - q25) * k


def harga_transaksi(df: pd.DataFrame) -> pd.DataFrame:
    """Harga per kg tiap transaksi beserta batas IQR periodenya."""
    data = df[df["harga_per_kg_rp"].notna()].copy()
    batas = {p: batas_iqr(g["harga_per_kg_rp"]) for p, g in data.groupby("periode")}
    data["batas_bawah"] = data["periode"].map(lambda p: batas[p][0])
    data["batas_atas"] = data["periode"].map(lambda p: batas[p][1])
    data["ref"] = data["ref_sumber"].map(ref_pendek)
    return data


def ekor_per_kg_transaksi(df: pd.DataFrame) -> pd.DataFrame:
    data = df[df["berat_kg"].gt(0) & df["jumlah_ekor"].notna()].copy()
    data["ekor_per_kg"] = data["jumlah_ekor"] / data["berat_kg"]
    data["ref"] = data["ref_sumber"].map(ref_pendek)
    return data


def stok_keluar(df: pd.DataFrame) -> pd.DataFrame:
    """Stok keluar kumulatif per transaksi, sesuai urutan baris buku, per periode."""
    bagian = []
    for periode, grup in df.sort_values("id_penjualan").groupby("periode"):
        g = grup.copy()
        g["urutan"] = np.arange(1, len(g) + 1)
        g["ekor_kumulatif"] = g["jumlah_ekor"].fillna(0).cumsum()
        g["kg_kumulatif"] = g["berat_kg"].fillna(0).cumsum()
        g["ref"] = g["ref_sumber"].map(ref_pendek)
        bagian.append(g)
    return pd.concat(bagian, ignore_index=True)


def titik_habis(df: pd.DataFrame, periode: str = "2026-06") -> pd.Series:
    """Transaksi terakhir periode itu (UMKM: stok layak jual tahun itu habis)."""
    keluar = stok_keluar(df)
    return keluar[keluar["periode"] == periode].iloc[-1]


def kualitas(df: pd.DataFrame) -> pd.DataFrame:
    """Kelengkapan pencatatan per periode."""
    baris = []
    for periode, g in df.groupby("periode"):
        lengkap = g["jumlah_ekor"].notna() & g["berat_kg"].notna() & g["uang_masuk_rp"].notna()
        baris.append({
            "periode": periode,
            "transaksi": len(g),
            "lengkap": int(lengkap.sum()),
            "tidak_lengkap": int((~lengkap).sum()),
            "persen_lengkap": float(lengkap.mean()),
            "berat_kosong": int(g["berat_kg"].isna().sum()),
            "ekor_kosong": int(g["jumlah_ekor"].isna().sum()),
            "uang_kosong": int(g["uang_masuk_rp"].isna().sum()),
        })
    return pd.DataFrame(baris)


def temuan_utama(df: pd.DataFrame, pasar: pd.DataFrame) -> list[dict[str, str]]:
    """Lima temuan untuk bagian Temuan utama dan saran, semuanya dihitung dari data.

    Tiap temuan: judul, ringkas (satu kalimat), saran (tindakan pemilik sendiri), rincian (teks lengkap
    dengan angka dan rujukan halaman/baris buku), dan tab (tab halaman Buku yang memuat grafiknya).
    Dasbor hanya menampilkan judul, ringkas, dan saran; rincian dan tab tetap disimpan sebagai jejak
    angka dan rujukan buku yang diperiksa pengujian.
    """
    import tampilan as tp

    periode = sorted(df["periode"].unique())
    awal, akhir = periode[0], periode[-1]
    ind = {p: dl.hitung_indikator(df[df["periode"] == p]) for p in periode}
    a, b = ind[awal], ind[akhir]
    na, nb = tp.nama_periode(awal).split()[0], tp.nama_periode(akhir).split()[0]
    hasil = []

    naik_uang = b["total_uang_rp"] / a["total_uang_rp"] - 1
    naik_harga = b["harga_tertimbang_rp"] / a["harga_tertimbang_rp"] - 1
    hasil.append(dict(
        judul="Penjualan",
        ringkas=f"{nb}: {b['jumlah_transaksi']} transaksi dan {tp.rupiah_singkat(b['total_uang_rp'])}, "
                f"{'naik' if naik_uang >= 0 else 'turun'} {tp.angka(abs(naik_uang) * 100)}% dari {na}; belanja yang "
                f"umum {tp.rupiah(b['median_uang_per_transaksi_rp'])} per transaksi.",
        saran="Setiap bulan, bandingkan belanja yang umum per transaksi dengan bulan sebelumnya untuk melihat apakah "
              "pembeli mengambil lebih banyak atau lebih sedikit.",
        tab="Ringkasan",
        rincian=f"{nb}: {b['jumlah_transaksi']} transaksi dan {tp.rupiah_singkat(b['total_uang_rp'])}, "
        f"{'naik' if naik_uang >= 0 else 'turun'} {tp.angka(abs(naik_uang) * 100)}% dari {na}, terutama karena harga "
        f"per kg {'naik' if naik_harga >= 0 else 'turun'} {tp.angka(abs(naik_harga) * 100)}%. Belanja yang umum "
        f"{tp.rupiah(b['median_uang_per_transaksi_rp'])} per transaksi, jauh di bawah rata-ratanya "
        f"{tp.rupiah(b['rata_uang_per_transaksi_rp'])} karena ada beberapa pembelian besar.",
    ))

    harga = harga_transaksi(df)
    luar = harga[harga["harga_di_luar_iqr"].astype(bool)]
    posisi, ringkas_harga = "", ""
    if akhir in set(pasar["periode"]):
        ps = pasar.set_index("periode").loc[akhir]
        di_dalam = ps["min_rp"] <= b["harga_median_rp"] <= ps["max_rp"]
        posisi = (f" Harga tengah {nb} {tp.rupiah(b['harga_median_rp'])}/kg, "
                  f"{'masih di dalam' if di_dalam else 'di luar'} rentang harga eceran pasar Jombang "
                  f"({tp.rupiah(ps['min_rp'])}–{tp.rupiah(ps['max_rp'])}).")
        ringkas_harga = (f"Harga tengah {nb} {tp.rupiah(b['harga_median_rp'])}/kg, "
                         f"{'masih di dalam' if di_dalam else 'di luar'} rentang harga pasar Jombang")
    if len(luar):
        bulan_luar = sorted(luar["periode"].unique())
        daftar = ", ".join(luar["ref"])
        teks_luar = (f"{len(luar)} transaksi {' dan '.join(tp.nama_periode(p).split()[0] for p in bulan_luar)} "
                     f"harganya jauh di atas harga umum ({daftar}); menurut UMKM karena biaya COD/ongkir.")
        ringkas_luar = (f"{len(luar)} transaksi {' dan '.join(tp.nama_periode(p).split()[0] for p in bulan_luar)} "
                        "jauh lebih mahal, menurut UMKM karena ongkir")
    else:
        teks_luar = "Tidak ada transaksi yang harganya jauh dari harga umum."
        ringkas_luar = "tidak ada transaksi yang harganya jauh dari harga umum"
    ringkas = f"{ringkas_harga}; {ringkas_luar}." if ringkas_harga else f"{ringkas_luar[0].upper()}{ringkas_luar[1:]}."
    hasil.append(dict(
        judul="Harga", ringkas=ringkas,
        saran="Saat mencatat penjualan COD atau antar, tulis ongkirnya terpisah dari harga ikan.",
        tab="Harga", rincian=(posisi.strip() + " " + teks_luar).strip(),
    ))

    dist = dl.distribusi_berat(df)
    umum = dist.groupby("kelompok_berat", observed=False)["jumlah_transaksi"].sum()
    kelompok = umum.idxmax()
    persen_umum = umum.max() / umum.sum()
    lo, hi = UKURAN_UMKM
    ukuran = []
    for p in periode:
        nilai = ind[p]["ekor_per_kg"]
        ket = "sesuai" if lo <= nilai <= hi else ("lebih kecil dari" if nilai > hi else "lebih besar dari")
        ukuran.append(f"{tp.nama_periode(p).split()[0]} {tp.angka(nilai, 2)} ekor/kg ({ket} ukuran 3–4 ekor/kg)")
    # Spasi dan tanda pisah tidak boleh memutus "1–2 kg" di layar sempit.
    kelompok_utuh = str(kelompok).replace("–", "–\u2060").replace(" kg", "\u00a0kg")
    # Bulan yang ukuran ikannya di luar ukuran yang disebut UMKM didahulukan, karena itu temuannya.
    di_luar = [p for p in periode if not lo <= ind[p]["ekor_per_kg"] <= hi]
    sesuai = [p for p in periode if p not in di_luar]

    def ukuran_bulan(p: str) -> str:
        return f"{tp.nama_periode(p).split()[0]} ({tp.angka(ind[p]['ekor_per_kg'], 2)} ekor/kg)"

    if di_luar:
        kecil = [ukuran_bulan(p) for p in di_luar if ind[p]["ekor_per_kg"] > hi]
        besar = [ukuran_bulan(p) for p in di_luar if ind[p]["ekor_per_kg"] < lo]
        bagian = []
        if kecil:
            bagian.append(f"{' dan '.join(kecil)} lebih kecil")
        if besar:
            bagian.append(f"{' dan '.join(besar)} lebih besar")
        teks_ukuran = f"ikan {', '.join(bagian)} dari ukuran 3–4 ekor/kg yang disebut UMKM"
        if sesuai:
            teks_ukuran += f", sedangkan {' dan '.join(ukuran_bulan(p) for p in sesuai)} sesuai"
    else:
        teks_ukuran = "ukuran ikan semua bulan sesuai 3–4 ekor/kg yang disebut UMKM"
    hasil.append(dict(
        judul="Pembelian",
        ringkas=f"Pembeli paling sering mengambil {kelompok_utuh} ({tp.angka(persen_umum * 100)}% transaksi); "
                f"{teks_ukuran}.",
        saran="Saat menawarkan ikan, sebutkan ukurannya (berapa ekor per kg) sesuai stok yang sedang dijual.",
        tab="Pembelian",
        rincian=f"Pembelian paling sering {kelompok} ({tp.angka(persen_umum * 100)}% transaksi). Ukuran ikan: "
                + "; ".join(ukuran) + ".",
    ))

    keluar = stok_keluar(df)
    habis = titik_habis(df, akhir)
    ditulis = keluar[(keluar["periode"] == akhir) & keluar["tertulis_habis"].astype(bool)]
    hasil.append(dict(
        judul="Stok",
        ringkas=f"{nb} terjual {tp.angka(b['total_ekor'])} ekor ({tp.angka(b['total_kg'], 1)} kg) sampai stok habis "
                f"setelah transaksi ke-{int(habis['urutan'])}.",
        saran="Catat setiap ikan yang masuk ke kolam penjualan dan saat stok benar-benar habis.",
        tab="Stok keluar",
        rincian=f"Stok keluar {nb} {tp.angka(b['total_ekor'])} ekor ({tp.angka(b['total_kg'], 1)} kg) dan tercatat habis "
        f"setelah transaksi ke-{int(habis['urutan'])} ({habis['ref']}). Tulisan \"habis\" di "
        f"{len(ditulis)} baris lain ({', '.join(ditulis['ref'])}) belum jelas artinya karena penjualan masih berlanjut.",
    ))

    kual = kualitas(df)
    total_tidak = int(kual["tidak_lengkap"].sum())
    total = int(kual["transaksi"].sum())
    terburuk = kual.loc[kual["persen_lengkap"].idxmin()]
    hasil.append(dict(
        judul="Pencatatan",
        ringkas=f"{total_tidak} dari {total} transaksi ({tp.angka(total_tidak / total * 100, 1)}%) tidak lengkap, "
                "paling sering beratnya kosong.",
        saran="Catat setiap penjualan lewat web supaya ekor, berat, dan uang selalu lengkap, dan biarkan web yang "
              "menghitung totalnya.",
        tab="Pencatatan",
        rincian=f"{total_tidak} dari {total} transaksi ({tp.angka(total_tidak / total * 100, 1)}%) tidak lengkap, paling "
        f"banyak beratnya kosong ({int(kual['berat_kosong'].sum())} transaksi; "
        f"{tp.nama_periode(terburuk['periode']).split()[0]} {int(terburuk['tidak_lengkap'])} dari "
        f"{int(terburuk['transaksi'])}). Subtotal ekor tulisan tangan meleset sampai 10 ekor.",
    ))
    return hasil

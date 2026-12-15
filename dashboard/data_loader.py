"""Membaca data dasbor langsung dari folder repo, tanpa salinan kedua.

- Data asli buku 2026: data/processed/
- Harga pasar (data publik FishInfo Jatim): data/external/
- Data contoh (sintetis) untuk pemantauan: data/sintetis/ dan hasil ekspor notebook model di models/dashboard/

Pemeriksaan ketat ada di tests/. Di aplikasi, ketidakcocokan hanya dilaporkan sebagai catatan,
bukan menghentikan dasbor.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
MODEL_DIR = REPO_ROOT / "models"
EKSPOR_DIR = MODEL_DIR / "dashboard"

# Kolom yang tidak boleh pernah dimuat ke dasbor publik.
KOLOM_TERLARANG = {"nama_pembeli"}

KOLOM_TRANSAKSI = ["tanggal_transaksi", "status", "berat_kg", "jumlah_ekor", "total_rp"]


# ---------------------------------------------------------------------------
# Data asli: buku penjualan Februari dan Juni 2026
# ---------------------------------------------------------------------------
def muat_penjualan_asli() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "processed" / "penjualan_bersih.csv")
    df = df[~df["duplikat"].astype(bool) & ~df["nilai_tidak_valid"].astype(bool)]
    df = df[df["periode"].astype(str).str.match(r"^\d{4}-\d{2}$", na=False)].copy()
    return df.reset_index(drop=True)


def muat_indikator() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "processed" / "indikator_analisis.csv", dtype={"periode": str})


def hitung_indikator(df: pd.DataFrame) -> dict[str, float]:
    """Indikator dengan definisi yang sama seperti kamus data bagian 7."""
    lengkap = df["jumlah_ekor"].notna() & df["berat_kg"].notna() & df["uang_masuk_rp"].notna()
    ada_berat_uang = df["berat_kg"].notna() & df["uang_masuk_rp"].notna()
    ada_berat_ekor = df["berat_kg"].gt(0) & df["jumlah_ekor"].notna()
    total_kg_harga = df.loc[ada_berat_uang, "berat_kg"].sum()
    return {
        "jumlah_transaksi": int(len(df)),
        "transaksi_lengkap": int(lengkap.sum()),
        "total_ekor": float(df["jumlah_ekor"].sum()),
        "total_kg": float(df["berat_kg"].sum()),
        "total_uang_rp": float(df["uang_masuk_rp"].sum()),
        "rata_uang_per_transaksi_rp": float(df["uang_masuk_rp"].mean()),
        "median_uang_per_transaksi_rp": float(df["uang_masuk_rp"].median()),
        "harga_median_rp": float(df["harga_per_kg_rp"].median()),
        "harga_tertimbang_rp": float(df.loc[ada_berat_uang, "uang_masuk_rp"].sum() / total_kg_harga)
        if total_kg_harga > 0 else np.nan,
        "harga_min_rp": float(df["harga_per_kg_rp"].min()),
        "harga_maks_rp": float(df["harga_per_kg_rp"].max()),
        "ekor_per_kg": float((df.loc[ada_berat_ekor, "jumlah_ekor"] / df.loc[ada_berat_ekor, "berat_kg"]).median()),
    }


KELOMPOK_BERAT = [0, 1, 2, 3, 5, np.inf]
LABEL_BERAT = ["< 1 kg", "1–2 kg", "2–3 kg", "3–5 kg", "≥ 5 kg"]


def distribusi_berat(df: pd.DataFrame) -> pd.DataFrame:
    """Jumlah transaksi per kelompok berat pembelian, per periode."""
    data = df[df["berat_kg"].notna()].copy()
    data["kelompok_berat"] = pd.cut(data["berat_kg"], KELOMPOK_BERAT, right=False, labels=LABEL_BERAT)
    hasil = data.groupby(["periode", "kelompok_berat"], observed=False).size().reset_index(name="jumlah_transaksi")
    return hasil


# ---------------------------------------------------------------------------
# Data publik: harga pasar FishInfo Jatim
# ---------------------------------------------------------------------------
def muat_harga_pasar() -> pd.DataFrame:
    """Baris Gurami dari ringkasan FishInfo, sama seperti yang dipakai notebook model."""
    df = pd.read_csv(DATA_DIR / "external" / "fishinfo_harga_gurami_ringkasan.csv", dtype={"periode": str})
    for kolom in ("median_rp", "min_rp", "max_rp"):
        df[kolom] = pd.to_numeric(df[kolom], errors="coerce")
    df = df[df["ikan"].astype(str).str.fullmatch("Gurami", case=False, na=False) & df["median_rp"].notna()]
    return df.sort_values("periode").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Data contoh (sintetis): stok, penjualan, dan pendapatan harian
# ---------------------------------------------------------------------------
def muat_riwayat() -> pd.DataFrame:
    df = pd.read_csv(EKSPOR_DIR / "riwayat_harian_penjualan_stok_sintetis.csv", parse_dates=["tanggal"])
    return df.sort_values("tanggal").reset_index(drop=True)


def muat_produk_toko() -> dict[str, float]:
    df = pd.read_csv(
        DATA_DIR / "sintetis" / "produk_toko.csv",
        usecols=["harga_per_kg_rp", "rata_ikan_per_kg", "batas_stok_menipis_kg", "tanggal_update"],
    )
    baris = df.iloc[0]
    return {
        "harga_per_kg_rp": float(baris["harga_per_kg_rp"]),
        "rata_ikan_per_kg": float(baris["rata_ikan_per_kg"]),
        "batas_stok_menipis_kg": float(baris["batas_stok_menipis_kg"]),
        "tanggal_update": str(baris["tanggal_update"]),
    }


def muat_transaksi_selesai() -> pd.DataFrame:
    """Transaksi contoh yang selesai, dengan filter yang sama seperti notebook model.

    Hanya kolom yang diperlukan yang dibaca, jadi nama pembeli tidak pernah dimuat.
    """
    df = pd.read_csv(DATA_DIR / "sintetis" / "transaksi.csv", usecols=KOLOM_TRANSAKSI)
    df["tanggal"] = pd.to_datetime(df["tanggal_transaksi"], errors="coerce").dt.normalize()
    for kolom in ("berat_kg", "jumlah_ekor", "total_rp"):
        df[kolom] = pd.to_numeric(df[kolom], errors="coerce")
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    selesai = (
        df["status"].eq("selesai") & df["tanggal"].notna() & df["berat_kg"].notna()
        & df["jumlah_ekor"].notna() & df["berat_kg"].ge(0) & df["jumlah_ekor"].ge(0)
    )
    return df.loc[selesai, ["tanggal", "berat_kg", "jumlah_ekor", "total_rp"]].reset_index(drop=True)


def pendapatan_harian() -> pd.DataFrame:
    trx = muat_transaksi_selesai()
    return (
        trx.groupby("tanggal")
        .agg(kg_transaksi=("berat_kg", "sum"), n_transaksi=("berat_kg", "size"), pendapatan_rp=("total_rp", "sum"))
        .reset_index()
    )


def data_pantau() -> tuple[pd.DataFrame, list[pd.Timestamp]]:
    """Riwayat harian ditambah pendapatan, serta daftar tanggal yang angkanya tidak cocok."""
    riwayat = muat_riwayat()
    uang = pendapatan_harian()
    gabung = riwayat.merge(uang, on="tanggal", how="left")
    for kolom in ("kg_transaksi", "n_transaksi", "pendapatan_rp"):
        gabung[kolom] = gabung[kolom].fillna(0)
    beda = (
        (gabung["kg_transaksi"] - gabung["penjualan_kg"]).abs().gt(1e-6)
        | (gabung["n_transaksi"] - gabung["jumlah_transaksi"]).abs().gt(0)
    )
    # Transaksi di luar rentang riwayat juga dihitung sebagai tidak cocok.
    di_luar = sorted(set(uang["tanggal"]) - set(riwayat["tanggal"]))
    tidak_cocok = list(gabung.loc[beda, "tanggal"]) + di_luar
    return gabung.drop(columns=["kg_transaksi", "n_transaksi"]), tidak_cocok


def muat_evaluasi() -> pd.DataFrame:
    return pd.read_csv(EKSPOR_DIR / "evaluasi_model_permintaan_7_14_21_28_hari.csv")


def ringkas_mingguan(harian: pd.DataFrame) -> pd.DataFrame:
    """Ringkasan per minggu (Senin–Minggu) dari data harian dalam satu rentang.

    Kolom: tanggal (hari Minggu akhir minggu), penjualan_kg, pendapatan_rp, n_hari (hari yang
    masuk rentang), penuh (7 hari), ada_stok (setidaknya satu hari stok di atas 0).
    """
    df = harian.set_index("tanggal")
    minggu = df.resample("W-SUN").agg({
        "penjualan_kg": "sum",
        "pendapatan_rp": "sum",
        "stok_kg": lambda s: bool((s > 0).any()),
    })
    minggu["n_hari"] = df["penjualan_kg"].resample("W-SUN").count()
    minggu = minggu.rename(columns={"stok_kg": "ada_stok"}).reset_index()
    minggu["ada_stok"] = minggu["ada_stok"].astype(bool)
    minggu["penuh"] = minggu["n_hari"] == 7
    return minggu


# ---------------------------------------------------------------------------
# Neraca stok, ringkasan per periode, dan cara pengambilan (data contoh)
# ---------------------------------------------------------------------------
ZONA_WAKTU = "Asia/Jakarta"

LABEL_CARA_AMBIL = {"lokasi": "Ambil di lokasi", "cod": "COD", "antar": "Diantar"}


def muat_mutasi() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "sintetis" / "mutasi_stok.csv",
                     usecols=["waktu", "jenis", "perubahan_kg", "perubahan_ekor", "saldo_kg", "saldo_ekor"])
    df["waktu"] = pd.to_datetime(df["waktu"]).dt.tz_convert(ZONA_WAKTU).dt.tz_localize(None)
    df["tanggal"] = df["waktu"].dt.normalize()
    return df.sort_values("waktu", kind="stable").reset_index(drop=True)


def neraca_stok(mulai: pd.Timestamp, selesai: pd.Timestamp, mutasi: pd.DataFrame | None = None) -> dict:
    """Stok awal, arus masuk-keluar, dan stok akhir untuk tanggal mulai sampai selesai (inklusif).

    Terjual dihitung bersih: mutasi terjual ditambah pengembalian stok dari transaksi batal, sehingga
    sama dengan transaksi selesai.
    """
    m = muat_mutasi() if mutasi is None else mutasi
    sebelum = m[m["tanggal"] < mulai]
    dalam = m[(m["tanggal"] >= mulai) & (m["tanggal"] <= selesai)]
    awal_kg = float(sebelum["saldo_kg"].iloc[-1]) if len(sebelum) else 0.0
    awal_ekor = float(sebelum["saldo_ekor"].iloc[-1]) if len(sebelum) else 0.0

    def jumlah(*jenis: str) -> tuple[float, float]:
        bagian = dalam[dalam["jenis"].isin(jenis)]
        return round(float(bagian["perubahan_kg"].sum()), 2), float(bagian["perubahan_ekor"].sum())

    masuk = jumlah("masuk")
    terjual = jumlah("terjual", "batal_transaksi")
    mati = jumlah("kematian")
    koreksi = jumlah("koreksi")
    akhir_kg = round(awal_kg + masuk[0] + terjual[0] + mati[0] + koreksi[0], 2)
    akhir_ekor = awal_ekor + masuk[1] + terjual[1] + mati[1] + koreksi[1]
    return {
        "awal_kg": awal_kg, "awal_ekor": awal_ekor,
        "masuk_kg": masuk[0], "masuk_ekor": masuk[1],
        "terjual_kg": -terjual[0], "terjual_ekor": -terjual[1],
        "mati_kg": -mati[0], "mati_ekor": -mati[1],
        "koreksi_kg": koreksi[0], "koreksi_ekor": koreksi[1],
        "akhir_kg": akhir_kg, "akhir_ekor": akhir_ekor,
        "n_batal": int((dalam["jenis"] == "batal_transaksi").sum()),
    }


def ringkas_periode(harian: pd.DataFrame, frekuensi: str) -> pd.DataFrame:
    """Ringkasan harian, mingguan (Senin–Minggu), atau bulanan dari data harian dalam satu rentang.

    frekuensi: "harian", "mingguan", atau "bulanan". Kolom: mulai (hari pertama periode), akhir,
    penjualan_kg, penjualan_ekor, pendapatan_rp, jumlah_transaksi, n_hari (hari yang masuk rentang),
    penuh (seluruh hari periode masuk rentang), ada_stok (ada stok atau penjualan di periode itu).
    """
    df = harian.set_index("tanggal").copy()
    df["_ada"] = (df["stok_kg"] > 0) | (df["penjualan_kg"] > 0)
    aturan = {"harian": "D", "mingguan": "W-SUN", "bulanan": "MS"}[frekuensi]
    kelompok = df.resample(aturan)
    hasil = kelompok.agg({
        "penjualan_kg": "sum", "penjualan_ekor": "sum", "pendapatan_rp": "sum", "jumlah_transaksi": "sum",
        "_ada": "any",
    })
    hasil["n_hari"] = kelompok["penjualan_kg"].count()
    hasil = hasil.rename(columns={"_ada": "ada_stok"}).reset_index()
    if frekuensi == "harian":
        hasil["mulai"] = hasil["akhir"] = hasil["tanggal"]
        hasil["panjang"] = 1
    elif frekuensi == "mingguan":
        hasil["akhir"] = hasil["tanggal"]
        hasil["mulai"] = hasil["tanggal"] - pd.Timedelta(days=6)
        hasil["panjang"] = 7
    else:
        hasil["mulai"] = hasil["tanggal"]
        hasil["akhir"] = hasil["tanggal"] + pd.offsets.MonthEnd(0)
        hasil["panjang"] = hasil["tanggal"].dt.days_in_month
    hasil["ada_stok"] = hasil["ada_stok"].astype(bool)
    hasil["penuh"] = hasil["n_hari"] == hasil["panjang"]
    return hasil.drop(columns=["tanggal", "panjang"])


def frekuensi_otomatis(jumlah_hari: int) -> str:
    """Harian sampai 45 hari, mingguan sampai satu tahun, selebihnya bulanan."""
    if jumlah_hari <= 45:
        return "harian"
    if jumlah_hari <= 366:
        return "mingguan"
    return "bulanan"


def cara_pengambilan(mulai: pd.Timestamp, selesai: pd.Timestamp) -> pd.DataFrame:
    """Jumlah transaksi selesai per cara pengambilan dalam rentang tanggal."""
    df = pd.read_csv(DATA_DIR / "sintetis" / "transaksi.csv",
                     usecols=["tanggal_transaksi", "status", "metode_pengambilan"])
    df["tanggal"] = pd.to_datetime(df["tanggal_transaksi"], errors="coerce").dt.normalize()
    df = df[df["status"].astype(str).str.strip().str.lower().eq("selesai")
            & df["tanggal"].between(mulai, selesai)]
    hitung = (df["metode_pengambilan"].astype(str).str.strip().str.lower()
              .value_counts().reindex(list(LABEL_CARA_AMBIL), fill_value=0))
    return pd.DataFrame({"cara": [LABEL_CARA_AMBIL[k] for k in hitung.index], "transaksi": hitung.to_numpy()})

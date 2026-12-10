"""
Tahap Gathering – menyusun dataset asli sesuai kamus data.

Input  : data/raw/buku_ketik_ulang.csv
         (hasil ketik ulang buku penjualan UMKM yang sudah dicek dua orang)
Output : data/raw/penjualan_asli.csv
         data/raw/produk_asli.csv

Prinsip:
- File input adalah data mentah dan tidak diubah oleh skrip ini.
- Kolom yang tidak tercatat di sumber dibiarkan kosong, tidak dikarang.
- Tidak ada pembersihan atau koreksi nilai di sini; itu dikerjakan di tahap cleaning.

Cara menjalankan (dari root repo):
    python src/gathering.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

SUMBER_BUKU = "buku_ketik_ulang.csv"
OUT_PENJUALAN = "penjualan_asli.csv"
OUT_PRODUK = "produk_asli.csv"

# Periode yang ada di buku (format YYYY-MM). Konteks musim (misalnya hari raya)
# tidak dimasukkan ke dataset; ditambahkan saat analisis dari kalender resmi.
PERIODE_VALID = {"2026-02", "2026-06"}

# Data produk dari jawaban UMKM (diterima melalui PIC tim, 16 dan 27 November 2026).
# Satu baris = keadaan produk per tanggal_update (27 Nov 2026), bukan stok terkini.
# - status_ketersediaan: keadaan per 27 Nov 2026 (stok layak jual tahun ini habis).
# - tersedia_kembali: perkiraan pemilik (tahun baru 2027), bukan kepastian.
# - Kapasitas panen tidak dimasukkan ke tabel produk.
PRODUK_UMKM = {
    "ukuran_ekor_per_kg_min": 3,
    "ukuran_ekor_per_kg_max": 4,
    "harga_per_kg_rp": 38000,
    "harga_musim_ramai_min_rp": 45000,
    "harga_musim_ramai_max_rp": 50000,
    "waktu_tersedia": "menjelang hari-hari istimewa seperti Tahun Baru dan hari raya",
    "status_ketersediaan": "habis",
    "tersedia_kembali": "2027-01",
    "cara_pengambilan_tersedia": "lokasi;cod;antar",
    "catatan_harga": (
        "Harga mengikuti harga pasar gurami; COD atau diantar dikenakan biaya "
        "tambahan (besaran tidak disebutkan UMKM)"
    ),
    "tanggal_update": "2026-11-27",
    "sumber_data": "asli",
    "ref_sumber": (
        "jawaban UMKM melalui PIC tim: 16 Nov 2026 (ukuran, harga, waktu tersedia, "
        "cara pengambilan, biaya COD/antar); 27 Nov 2026 (status ketersediaan, "
        "tersedia kembali, harga mengikuti harga pasar)"
    ),
}

KOLOM_PENJUALAN = [
    "id_penjualan",
    "periode",
    "jumlah_ekor",
    "berat_kg",
    "uang_masuk_rp",
    "harga_per_kg_rp",
    "cara_pengambilan",
    "sumber_data",
    "ref_sumber",
]


def buat_penjualan(buku: pd.DataFrame) -> pd.DataFrame:
    df = pd.DataFrame()
    df["id_penjualan"] = buku["id"].map(lambda i: f"PJ{int(i):03d}")
    df["periode"] = buku["periode_catatan"]
    df["jumlah_ekor"] = buku["jumlah_ekor"].astype("Int64")
    df["berat_kg"] = buku["berat_kg"]
    df["uang_masuk_rp"] = buku["total_harga_rp"].astype("Int64")
    # Tidak dicatat di buku -> dibiarkan kosong
    df["harga_per_kg_rp"] = pd.array([pd.NA] * len(buku), dtype="Int64")
    df["cara_pengambilan"] = ""
    df["sumber_data"] = "asli"
    df["ref_sumber"] = (
        "buku hal. " + buku["halaman_pdf"].astype(str)
        + " baris " + buku["baris_di_halaman"].astype(str)
    )
    return df[KOLOM_PENJUALAN]


def buat_produk() -> pd.DataFrame:
    return pd.DataFrame([PRODUK_UMKM])


def main() -> None:
    buku = pd.read_csv(RAW / SUMBER_BUKU, dtype={"periode_catatan": str})

    penjualan = buat_penjualan(buku)
    produk = buat_produk()

    # Pemeriksaan sederhana agar tidak ada baris yang hilang atau berubah
    assert len(penjualan) == len(buku), "Jumlah baris berubah"
    assert penjualan["id_penjualan"].is_unique, "id_penjualan tidak unik"
    assert penjualan["uang_masuk_rp"].sum() == buku["total_harga_rp"].sum(), "Total uang berubah"
    assert set(penjualan["periode"]) <= PERIODE_VALID, "Ada periode di luar daftar"

    penjualan.to_csv(RAW / OUT_PENJUALAN, index=False, encoding="utf-8")
    produk.to_csv(RAW / OUT_PRODUK, index=False, encoding="utf-8")

    print(f"{OUT_PENJUALAN}: {len(penjualan)} baris")
    print(penjualan.groupby("periode")[["jumlah_ekor", "berat_kg", "uang_masuk_rp"]].sum())
    print(f"{OUT_PRODUK}: {len(produk)} baris")


if __name__ == "__main__":
    main()

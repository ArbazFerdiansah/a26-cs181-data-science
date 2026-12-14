"""Membaca CSV transaksi yang diunggah pengguna.

Angka berformat Indonesia ("2,5", "Rp 125.000", "1.250,5") diurai dengan benar, dan
sel yang tidak bisa dibaca dilaporkan, bukan diam-diam dikosongkan.
"""
from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd

BATAS_BARIS = 20_000

ALIAS_KOLOM = {
    "jumlah_ekor": ("jumlah_ekor", "ekor", "total_ekor", "jumlah_ikan"),
    "berat_kg": ("berat_kg", "berat", "total_kg"),
    "uang_masuk_rp": ("uang_masuk_rp", "total_rp", "uang_masuk", "total_penjualan", "total"),
    "harga_per_kg_rp": ("harga_per_kg_rp", "harga_kg", "harga_per_kg"),
}
KOLOM_UANG = {"uang_masuk_rp", "harga_per_kg_rp"}
KOLOM_BULAT = {"jumlah_ekor"}


def cari_kolom(frame: pd.DataFrame, alias: tuple[str, ...]) -> str | None:
    lookup = {re.sub(r"[^a-z0-9]", "", str(c).lower()): str(c) for c in frame.columns}
    for nama in alias:
        kunci = re.sub(r"[^a-z0-9]", "", nama.lower())
        if kunci in lookup:
            return lookup[kunci]
    return None


def urai_angka(series: pd.Series, uang: bool = False) -> pd.Series:
    """Ubah teks angka gaya Indonesia menjadi float. Nilai yang gagal menjadi NaN."""
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")

    def urai(nilai: Any) -> float:
        if pd.isna(nilai):
            return np.nan
        if isinstance(nilai, (int, float, np.number)):
            return float(nilai)
        teks = re.sub(r"[^0-9,.-]", "", str(nilai).strip())
        if not teks:
            return np.nan
        if "," in teks and "." in teks:
            if teks.rfind(",") > teks.rfind("."):
                teks = teks.replace(".", "").replace(",", ".")
            else:
                teks = teks.replace(",", "")
        elif "," in teks:
            if uang and re.fullmatch(r"-?\d{1,3}(,\d{3})+", teks):
                teks = teks.replace(",", "")
            else:
                teks = teks.replace(",", ".")
        elif uang and "." in teks and re.fullmatch(r"-?\d{1,3}(\.\d{3})+", teks):
            teks = teks.replace(".", "")
        return pd.to_numeric(teks, errors="coerce")

    return series.map(urai).astype(float)


def urai_tanggal(series: pd.Series) -> pd.Series:
    def satu(nilai: Any):
        if pd.isna(nilai):
            return pd.NaT
        teks = str(nilai).strip()
        iso = bool(re.match(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}", teks))
        return pd.to_datetime(teks, errors="coerce", dayfirst=not iso)

    return pd.to_datetime(series.map(satu), errors="coerce")


def baca_transaksi(file) -> tuple[pd.DataFrame, list[str]]:
    """Kembalikan (data bersih, daftar catatan). Melempar ValueError jika file tidak bisa dipakai."""
    try:
        mentah = pd.read_csv(file, dtype=str, keep_default_na=False, na_values=[""])
    except Exception as exc:  # file rusak, bukan CSV, encoding aneh
        raise ValueError("File tidak terbaca sebagai CSV. Simpan ulang dari spreadsheet sebagai CSV.") from exc
    if mentah.empty:
        raise ValueError("File CSV kosong.")
    if len(mentah) > BATAS_BARIS:
        raise ValueError(f"File berisi {len(mentah):,} baris; batasnya {BATAS_BARIS:,} baris.".replace(",", "."))

    catatan: list[str] = []
    hasil = pd.DataFrame(index=mentah.index)

    kolom_periode = cari_kolom(mentah, ("periode", "bulan"))
    kolom_tanggal = cari_kolom(mentah, ("tanggal", "tanggal_transaksi"))
    if kolom_periode:
        hasil["periode"] = mentah[kolom_periode].astype(str).str.strip().str.slice(0, 7)
    elif kolom_tanggal:
        hasil["periode"] = urai_tanggal(mentah[kolom_tanggal]).dt.strftime("%Y-%m")
    else:
        raise ValueError("CSV wajib punya kolom 'periode' (contoh 2026-06) atau 'tanggal'.")

    ditemukan = 0
    for target, alias in ALIAS_KOLOM.items():
        sumber = cari_kolom(mentah, alias)
        if sumber is None:
            hasil[target] = np.nan
            continue
        ditemukan += target != "harga_per_kg_rp"
        asli = mentah[sumber]
        nilai = urai_angka(asli, uang=target in KOLOM_UANG or target in KOLOM_BULAT)
        gagal = asli.notna() & asli.astype(str).str.strip().ne("") & nilai.isna()
        if gagal.any():
            contoh = ", ".join(f'"{v}"' for v in asli[gagal].astype(str).head(3))
            catatan.append(f"{int(gagal.sum())} sel di kolom {sumber} tidak terbaca sebagai angka (contoh: {contoh}).")
        negatif = nilai.lt(0)
        if negatif.any():
            catatan.append(f"{int(negatif.sum())} nilai negatif di kolom {sumber} diabaikan.")
            nilai = nilai.mask(negatif)
        hasil[target] = nilai

    if ditemukan == 0:
        raise ValueError("CSV tidak memuat kolom jumlah_ekor, berat_kg, maupun uang_masuk_rp.")

    valid = hasil["periode"].astype(str).str.match(r"^\d{4}-\d{2}$", na=False)
    if (~valid).any():
        catatan.append(f"{int((~valid).sum())} baris dilewati karena periode/tanggal tidak terbaca.")
    hasil = hasil[valid].copy()
    if hasil.empty:
        raise ValueError("Tidak ada baris dengan periode atau tanggal yang terbaca.")

    bisa_dihitung = hasil["harga_per_kg_rp"].isna() & hasil["berat_kg"].gt(0) & hasil["uang_masuk_rp"].notna()
    hasil.loc[bisa_dihitung, "harga_per_kg_rp"] = (
        hasil.loc[bisa_dihitung, "uang_masuk_rp"] / hasil.loc[bisa_dihitung, "berat_kg"]
    )
    return hasil.reset_index(drop=True), catatan

"""
Tahap Gathering – membuat data dummy berlabel untuk tabel panen dan stok.

UMKM tidak mencatat panen dan stok, sehingga kedua tabel ini dibuat sebagai
data dummy (sumber_data = "dummy"). Dummy disusun agar konsisten dengan
penjualan asli di buku, jawaban UMKM, dan acuan budidaya gurami.

Input  : data/raw/penjualan_asli.csv  (hasil src/gathering.py)
Output : data/dummy/panen_dummy.csv
         data/dummy/stok_dummy.csv

Cara menjalankan (dari root repo):
    python src/buat_dummy.py

STATUS PARAMETER: SEMENTARA. Beberapa nilai masih menunggu jawaban UMKM
(jumlah kolam, frekuensi panen, arti "habis", catatan bulan lain).
Setelah dijawab, ubah PARAMETER di bawah lalu jalankan ulang skrip.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DUMMY = ROOT / "data" / "dummy"

# ---------------------------------------------------------------------------
# PARAMETER (semua asumsi ada di sini)
# ---------------------------------------------------------------------------
SEED = 2026  # agar hasil acak selalu sama setiap dijalankan

# Asumsi sementara: satu kolam pembesaran, satu siklus tebar yang dijual
# habis pada periode Februari dan Juni 2026 (hanya dua periode ini yang
# tercatat di buku). [menunggu jawaban UMKM: jumlah kolam & bulan lain]
TANGGAL_TEBAR = "2025-10-15"

# Tingkat hidup satu siklus pembesaran.
# Acuan: SNI 01-7241-2006 85–95% (dikutip sekunder); DKP Jatim 80%.
SR_SIKLUS = 0.85

# Bobot benih saat tebar (kg/ekor). Acuan: benih pembesaran I SNI 7–15 g.
BOBOT_BENIH_KG = 0.011

# Pengecekan stok sekitar 2 bulan sekali (jawaban UMKM).
INTERVAL_CEK_HARI = 60

# Panen bertahap (jawaban UMKM). Rentang tanggal tiap periode:
# - Februari dimulai 19 Feb 2026 sesuai judul halaman 1 buku ("Awal puasa, 19 Februari 2026").
# - Juni tidak punya tanggal; diasumsikan sepanjang bulan.
# Jumlah tahap panen per periode adalah asumsi. [menunggu jawaban UMKM: frekuensi panen]
PERIODE_PANEN = {
    "2026-02": {"mulai": "2026-02-19", "selesai": "2026-02-28", "tahap": 3},
    "2026-06": {"mulai": "2026-06-01", "selesai": "2026-06-30", "tahap": 4},
}
# ---------------------------------------------------------------------------


def ringkas_penjualan(penjualan: pd.DataFrame) -> pd.DataFrame:
    """Total ekor, kg, dan bobot rata-rata ikan terjual per periode."""
    total = penjualan.groupby("periode")[["jumlah_ekor", "berat_kg"]].sum()
    lengkap = penjualan.dropna(subset=["jumlah_ekor", "berat_kg"])
    rasio = lengkap.groupby("periode")[["jumlah_ekor", "berat_kg"]].sum()
    total["kg_per_ekor"] = rasio["berat_kg"] / rasio["jumlah_ekor"]
    return total


def buat_panen(ringkas: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Panen bertahap: total per periode sama dengan penjualan periode itu
    (UMKM: ikan yang dipanen dijual, sisanya tidak ada)."""
    baris = []
    for periode, cfg in PERIODE_PANEN.items():
        total_ekor = int(ringkas.loc[periode, "jumlah_ekor"])
        total_kg = float(ringkas.loc[periode, "berat_kg"])
        n = cfg["tahap"]

        porsi = rng.dirichlet(np.full(n, 4.0))
        ekor = np.floor(porsi * total_ekor).astype(int)
        ekor[-1] += total_ekor - ekor.sum()
        kg = np.round(porsi * total_kg, 3)
        kg[-1] = round(total_kg - kg[:-1].sum(), 3)

        # Panen pertama pada tanggal mulai periode (ikan harus sudah dipanen
        # sebelum dijual); tahap berikutnya acak di dalam rentang periode.
        hari = pd.date_range(cfg["mulai"], cfg["selesai"], freq="D")
        lanjutan = rng.choice(hari[1:], size=n - 1, replace=False)
        tanggal = np.sort(np.concatenate([hari[:1].values, lanjutan]))

        for t, e, k in zip(tanggal, ekor, kg):
            baris.append({
                "tanggal_panen": pd.Timestamp(t),
                "periode": periode,
                "jumlah_ekor": int(e),
                "berat_kg": float(k),
                "metode_panen": "bertahap",
            })

    panen = pd.DataFrame(baris).sort_values("tanggal_panen").reset_index(drop=True)
    panen.insert(0, "id_panen", [f"PN{i:03d}" for i in range(1, len(panen) + 1)])
    panen["sumber_data"] = "dummy"
    return panen


def bobot_pada(tanggal: pd.Timestamp, ringkas: pd.DataFrame) -> float:
    """Bobot rata-rata ikan (kg/ekor), interpolasi linear antara
    benih saat tebar, bobot jual Februari, dan bobot jual Juni."""
    titik = pd.Series({
        pd.Timestamp(TANGGAL_TEBAR): BOBOT_BENIH_KG,
        pd.Timestamp(PERIODE_PANEN["2026-02"]["mulai"]): ringkas.loc["2026-02", "kg_per_ekor"],
        pd.Timestamp(PERIODE_PANEN["2026-06"]["mulai"]): ringkas.loc["2026-06", "kg_per_ekor"],
    })
    x = (titik.index - titik.index[0]).days.values
    t = (tanggal - titik.index[0]).days
    return float(np.interp(t, x, titik.values))


def buat_stok(panen: pd.DataFrame, ringkas: pd.DataFrame) -> pd.DataFrame:
    """Stok saat cek = tebar - mati (kumulatif) - panen (kumulatif)."""
    tebar = pd.Timestamp(TANGGAL_TEBAR)
    akhir = panen["tanggal_panen"].max()

    total_terjual = int(panen["jumlah_ekor"].sum())
    jumlah_tebar = round(total_terjual / SR_SIKLUS)
    total_mati = jumlah_tebar - total_terjual

    tanggal_cek = []
    t = tebar + pd.Timedelta(days=INTERVAL_CEK_HARI)
    while True:
        tanggal_cek.append(t)
        if t > akhir:
            break
        t += pd.Timedelta(days=INTERVAL_CEK_HARI)

    baris = []
    for t in tanggal_cek:
        porsi_waktu = min(1.0, (t - tebar).days / (akhir - tebar).days)
        mati = round(total_mati * porsi_waktu)
        dipanen = int(panen.loc[panen["tanggal_panen"] <= t, "jumlah_ekor"].sum())
        sisa = max(0, jumlah_tebar - mati - dipanen)
        baris.append({
            "tanggal_cek": t,
            "periode": t.strftime("%Y-%m"),
            "sisa_ekor": sisa,
            "sisa_kg": round(sisa * bobot_pada(t, ringkas), 3),
        })

    stok = pd.DataFrame(baris)
    stok.insert(0, "id_cek", [f"SK{i:03d}" for i in range(1, len(stok) + 1)])
    stok["sumber_data"] = "dummy"
    stok.attrs["jumlah_tebar"] = jumlah_tebar
    return stok


def main() -> None:
    rng = np.random.default_rng(SEED)
    penjualan = pd.read_csv(RAW / "penjualan_asli.csv", dtype={"periode": str})
    ringkas = ringkas_penjualan(penjualan)

    panen = buat_panen(ringkas, rng)
    stok = buat_stok(panen, ringkas)

    # Pemeriksaan konsistensi dengan data asli
    for periode in PERIODE_PANEN:
        p = panen[panen["periode"] == periode]
        assert p["jumlah_ekor"].sum() == ringkas.loc[periode, "jumlah_ekor"], "Ekor panen ≠ penjualan"
        assert abs(p["berat_kg"].sum() - ringkas.loc[periode, "berat_kg"]) < 1e-6, "Kg panen ≠ penjualan"
    assert (stok["sisa_ekor"] >= 0).all(), "Stok negatif"
    assert stok["sisa_ekor"].iloc[-1] == 0, "Stok terakhir seharusnya habis"

    DUMMY.mkdir(parents=True, exist_ok=True)
    panen["tanggal_panen"] = panen["tanggal_panen"].dt.strftime("%Y-%m-%d")
    stok["tanggal_cek"] = pd.to_datetime(stok["tanggal_cek"]).dt.strftime("%Y-%m-%d")
    panen.to_csv(DUMMY / "panen_dummy.csv", index=False, encoding="utf-8")
    stok.to_csv(DUMMY / "stok_dummy.csv", index=False, encoding="utf-8")

    print(f"Jumlah tebar (dummy): {stok.attrs['jumlah_tebar']} ekor, SR {SR_SIKLUS:.0%}")
    print("\npanen_dummy.csv\n", panen.to_string(index=False))
    print("\nstok_dummy.csv\n", stok.to_string(index=False))


if __name__ == "__main__":
    main()

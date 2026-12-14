"""Pemeriksaan konsistensi: angka dasbor harus sama dengan sumbernya di repo."""
import math

import pandas as pd

import data_loader as dl


def test_indikator_dasbor_sama_dengan_indikator_analisis():
    penjualan = dl.muat_penjualan_asli()
    acuan = dl.muat_indikator().set_index("periode")
    for periode, grup in penjualan.groupby("periode"):
        hasil = dl.hitung_indikator(grup)
        baris = acuan.loc[periode]
        assert hasil["jumlah_transaksi"] == baris["jumlah_transaksi"]
        assert hasil["transaksi_lengkap"] == baris["transaksi_lengkap"]
        assert hasil["total_ekor"] == baris["total_ekor"]
        assert math.isclose(hasil["total_kg"], baris["total_kg"], abs_tol=1e-3)
        assert hasil["total_uang_rp"] == baris["total_uang_rp"]
        for kolom in ("rata_uang_per_transaksi_rp", "median_uang_per_transaksi_rp", "harga_median_rp",
                      "harga_tertimbang_rp", "harga_min_rp", "harga_maks_rp"):
            assert abs(round(hasil[kolom]) - baris[kolom]) <= 1, kolom
        assert round(hasil["ekor_per_kg"], 2) == baris["ekor_per_kg"]


def test_salinan_benchmark_sama_dengan_sumber():
    sumber = dl.muat_harga_pasar()
    salinan = pd.read_csv(dl.EKSPOR_DIR / "benchmark_harga_external.csv", dtype={"periode": str})
    assert list(sumber["periode"]) == list(salinan["periode"])
    for kolom in ("median_rp", "min_rp", "max_rp"):
        assert (sumber[kolom].astype(float).values == salinan[kolom].astype(float).values).all()


def test_riwayat_sama_dengan_transaksi_selesai():
    pantau, tidak_cocok = dl.data_pantau()
    assert tidak_cocok == []
    trx = dl.muat_transaksi_selesai()
    assert math.isclose(pantau["penjualan_kg"].sum(), trx["berat_kg"].sum(), abs_tol=1e-6)
    assert pantau["jumlah_transaksi"].sum() == len(trx)
    assert pantau["pendapatan_rp"].sum() == trx["total_rp"].sum()


def test_stok_akhir_sama_dengan_saldo_mutasi():
    riwayat = dl.muat_riwayat()
    mutasi = pd.read_csv(dl.DATA_DIR / "sintetis" / "mutasi_stok.csv", usecols=["waktu", "saldo_kg"])
    assert math.isclose(riwayat["stok_kg"].iloc[-1], mutasi["saldo_kg"].iloc[-1], abs_tol=1e-6)


def test_tidak_ada_kolom_nama_di_data_dasbor():
    tabel = [
        dl.muat_penjualan_asli(), dl.muat_indikator(), dl.muat_harga_pasar(),
        dl.muat_riwayat(), dl.muat_transaksi_selesai(), dl.data_pantau()[0],
    ]
    for df in tabel:
        assert not dl.KOLOM_TERLARANG & set(df.columns)
        assert not any("nama" in str(c).lower() for c in df.columns)


def test_ringkas_mingguan_menandai_minggu_tidak_penuh():
    pantau, _ = dl.data_pantau()
    lihat = pantau[pantau["tanggal"] >= pantau["tanggal"].max() - pd.Timedelta(days=89)]
    minggu = dl.ringkas_mingguan(lihat)
    assert minggu["n_hari"].sum() == len(lihat)
    assert math.isclose(minggu["penjualan_kg"].sum(), lihat["penjualan_kg"].sum(), abs_tol=1e-6)
    # Data contoh berakhir Rabu 23 Des 2026, jadi minggu terakhir hanya berisi 3 hari.
    assert minggu["n_hari"].iloc[-1] == 3 and not minggu["penuh"].iloc[-1]
    assert minggu["penuh"].iloc[1:-1].all()

"""Angka halaman Buku (stok keluar, titik habis, kualitas pencatatan, harga di luar batas wajar)
harus sama dengan hasil notebook analisis dan kolom penanda di data bersih."""
import math

import analisis_buku as ab
import data_loader as dl


def _penjualan():
    return dl.muat_penjualan_asli()


def test_stok_keluar_per_bulan_sama_dengan_notebook():
    akhir = ab.stok_keluar(_penjualan()).groupby("periode").tail(1).set_index("periode")
    assert akhir.loc["2026-02", "ekor_kumulatif"] == 343
    assert math.isclose(akhir.loc["2026-02", "kg_kumulatif"], 73.185, abs_tol=1e-6)
    assert akhir.loc["2026-06", "ekor_kumulatif"] == 334
    assert math.isclose(akhir.loc["2026-06", "kg_kumulatif"], 76.62, abs_tol=1e-6)


def test_titik_habis_adalah_transaksi_terakhir_juni():
    titik = ab.titik_habis(_penjualan())
    assert titik["id_penjualan"] == "PJ072"
    assert titik["urutan"] == 42
    assert titik["ref"] == "hal. 6 baris 13"


def test_tulisan_habis_di_tiga_baris_juni():
    keluar = ab.stok_keluar(_penjualan())
    habis = keluar[keluar["tertulis_habis"].astype(bool)]
    assert list(habis["id_penjualan"]) == ["PJ045", "PJ056", "PJ059"]
    assert list(habis["urutan"]) == [15, 26, 29]
    assert list(habis["ref"]) == ["hal. 4 baris 15", "hal. 5 baris 9", "hal. 5 baris 12"]
    assert set(habis["periode"]) == {"2026-06"}


def test_kualitas_pencatatan_sama_dengan_notebook():
    kual = ab.kualitas(_penjualan()).set_index("periode")
    assert kual["transaksi"].sum() == 72
    assert kual["tidak_lengkap"].sum() == 10
    assert kual.loc["2026-02", "lengkap"] == 28
    assert kual.loc["2026-06", "lengkap"] == 34
    assert kual.loc["2026-06", "tidak_lengkap"] == 8
    assert kual["berat_kosong"].sum() == 10
    assert kual["ekor_kosong"].sum() == 2
    assert kual["uang_kosong"].sum() == 1


def test_batas_iqr_menghasilkan_penanda_yang_sama_dengan_data_bersih():
    harga = ab.harga_transaksi(_penjualan())
    di_luar = (harga["harga_per_kg_rp"] < harga["batas_bawah"]) | (harga["harga_per_kg_rp"] > harga["batas_atas"])
    assert (di_luar == harga["harga_di_luar_iqr"].astype(bool)).all()
    luar = harga[di_luar]
    assert list(luar["ref"]) == ["hal. 1 baris 9", "hal. 2 baris 1", "hal. 2 baris 9", "hal. 2 baris 10"]
    assert set(luar["periode"]) == {"2026-02"}


def test_catatan_angka_tertulis_berbeda_tetap_ada():
    df = _penjualan()
    catatan = df.loc[df["id_penjualan"] == "PJ018", "catatan_cleaning"].iloc[0]
    assert "323.000" in catatan


def test_temuan_utama_ringkas_saran_pemilik_dan_rincian_lengkap():
    temuan = ab.temuan_utama(_penjualan(), dl.muat_harga_pasar())
    assert [t["judul"] for t in temuan] == ["Penjualan", "Harga", "Pembelian", "Stok", "Pencatatan"]
    for t in temuan:
        # Ringkas dan saran masing-masing satu kalimat.
        for kunci in ("ringkas", "saran"):
            assert t[kunci].endswith(".") and ". " not in t[kunci], (t["judul"], kunci)
        # Saran adalah tindakan pemilik sendiri, bukan permintaan fitur ke tim aplikasi.
        assert not any(k in t["saran"] for k in ("Wajibkan", "Sediakan", "aplikasi")), t["judul"]
    rincian = {t["judul"]: t["rincian"] for t in temuan}
    assert "hal. 1 baris 9" in rincian["Harga"] and "hal. 2 baris 10" in rincian["Harga"]
    assert "hal. 6 baris 13" in rincian["Stok"] and "hal. 5 baris 12" in rincian["Stok"]
    assert "10 dari 72" in rincian["Pencatatan"]

"""Perkiraan dasbor harus sama dengan keluaran langsung model yang dievaluasi di notebook."""
import numpy as np
import pandas as pd

import data_loader as dl
import forecast_engine as fe
import perkiraan as pk


def test_keluaran_langsung_sama_dengan_predict_model():
    paket = fe.load_model_package()
    riwayat = dl.muat_riwayat()
    hasil = pk.keluaran_langsung(riwayat, paket)
    harian = fe.normalise_daily_history(riwayat)
    fitur = pd.DataFrame([fe.build_features(harian.index.max(), harian)])[paket["fitur"]]
    assert list(hasil["horizon_hari"]) == [7, 14, 21, 28]
    assert np.allclose(hasil["kg"], np.maximum(paket["model_permintaan_kg"].predict(fitur)[0], 0))
    assert np.allclose(hasil["ekor"], np.maximum(paket["model_permintaan_ekor"].predict(fitur)[0], 0))
    assert (hasil[["kg", "ekor"]] >= 0).all().all()
    assert hasil["tanggal_akhir"].iloc[0] == harian.index.max() + pd.Timedelta(days=7)


def test_mae_diambil_apa_adanya_dari_evaluasi():
    ev = dl.muat_evaluasi()
    mae = pk.mae_per_horizon(ev).set_index("horizon_hari")
    acuan = ev[(ev["model"] == "RandomForest_fitur_lengkap") & (ev["target"] == "permintaan_kg")]
    for _, baris in acuan.iterrows():
        assert mae.loc[baris["horizon_hari"], "mae_kg"] == baris["MAE"]


def test_hari_stok_habis_interpolasi_dan_cukup():
    contoh = pd.DataFrame({"horizon_hari": [7, 14, 21, 28], "kg": [10.0, 20.0, 30.0, 40.0]})
    assert pk.hari_stok_habis(contoh, 15.0, "kg") == 10.5
    assert pk.hari_stok_habis(contoh, 5.0, "kg") == 3.5
    assert pk.hari_stok_habis(contoh, 50.0, "kg") is None
    assert pk.hari_stok_habis(contoh, 0.0, "kg") == 0.0


def test_hari_stok_habis_dengan_panen_rencana():
    contoh = pd.DataFrame({"horizon_hari": [7, 14, 21, 28], "kg": [10.0, 20.0, 30.0, 40.0]})
    # Stok 15 habis hari 10,5; panen 10 di hari 7 menggeser habis ke hari 17,5.
    assert pk.hari_stok_habis(contoh, 15.0, "kg", panen=10.0, hari_panen=7) == 17.5
    # Panen yang datang setelah stok habis tidak mengubah hari habis pertama.
    assert pk.hari_stok_habis(contoh, 15.0, "kg", panen=10.0, hari_panen=14) == 10.5
    assert pk.hari_stok_habis(contoh, 15.0, "kg", panen=30.0, hari_panen=7) is None


def test_rencana_mingguan_sisa_stok():
    contoh = pd.DataFrame({"horizon_hari": [7, 14, 21, 28], "tanggal_akhir": pd.date_range("2027-01-01", periods=4,
                                                                                             freq="7D"),
                           "ekor": [38.0, 75.0, 103.0, 130.0]})
    tanpa = pk.rencana_mingguan(contoh, 86.0, "ekor")
    assert list(tanpa["terjual"]) == [38.0, 37.0, 28.0, 27.0]
    assert list(tanpa["sisa"]) == [48.0, 11.0, -17.0, -44.0]
    dengan = pk.rencana_mingguan(contoh, 86.0, "ekor", panen=50.0, minggu_panen=3)
    assert list(dengan["sisa"]) == [48.0, 11.0, 33.0, 6.0]

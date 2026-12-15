"""File hasil prediksi untuk web harus sama dengan halaman Perkiraan dan tidak basi."""
import hashlib
import json

import numpy as np

import data_loader as dl
import ekspor_prediksi_web as ew
import forecast_engine as fe
import perkiraan as pk


def _file():
    return json.loads(ew.FILE_KELUARAN.read_text(encoding="utf-8"))


def test_file_sama_dengan_hasil_buat_ulang():
    # Kalau model atau data contoh berubah, file harus dibuat ulang dengan skripnya.
    assert _file() == json.loads(json.dumps(ew.buat_prediksi_web(), ensure_ascii=False))


def test_angka_sama_dengan_fungsi_halaman_perkiraan():
    isi = _file()
    data, _ = dl.data_pantau()
    hasil = pk.keluaran_langsung(dl.muat_riwayat(), fe.load_model_package())
    stok = {"kg": float(data["stok_kg"].iloc[-1]), "ekor": float(data["stok_ekor"].iloc[-1])}

    assert isi["tanggal_acuan"] == data["tanggal"].max().date().isoformat()
    for u in ("kg", "ekor"):
        assert np.isclose(isi["stok_acuan"][u], stok[u], atol=1e-3)
        assert np.isclose(isi["terjual_28_hari"][u], hasil[u].iloc[-1], atol=1e-3)
        rencana = pk.rencana_mingguan(hasil, stok[u], u)
        assert np.allclose([m[f"terjual_{u}"] for m in isi["per_minggu"]], rencana["terjual"], atol=1e-3)
        assert np.allclose([m[f"sisa_{u}"] for m in isi["per_minggu"]], rencana["sisa"], atol=1e-3)
        assert np.isclose(isi["kekurangan_28_hari"][u], max(0.0, -rencana["sisa"].min()), atol=1e-3)

    hari = min(h for h in (pk.hari_stok_habis(hasil, stok[u], u) for u in ("kg", "ekor")) if h is not None)
    assert isi["perkiraan_habis"]["hari_setelah_acuan"] == int(hari)

    mae = pk.mae_per_horizon(dl.muat_evaluasi()).set_index("horizon_hari")
    assert np.isclose(isi["rata_meleset_28_hari"]["kg"], mae.loc[28, "mae_kg"], atol=1e-3)
    assert np.isclose(isi["rata_meleset_28_hari"]["ekor"], mae.loc[28, "mae_ekor"], atol=1e-3)


def test_status_label_dan_model():
    isi = _file()
    assert isi["sumber_data"] == "sintetis"
    assert isi["label"]["hasil"] == "Hasil model" and isi["label"]["data"].startswith("Data contoh")
    assert isi["model"]["sha256"] == hashlib.sha256(ew.FILE_MODEL.read_bytes()).hexdigest()
    for m in isi["per_minggu"]:
        terburuk = max((ew.status_sisa(m[f"sisa_{u}"], isi["batas_menipis"][u]) for u in ("kg", "ekor")),
                       key=ew.URUTAN_STATUS.index)
        assert m["status"] == terburuk
    assert [m["status"] for m in isi["per_minggu"]] == ["aman", "menipis", "kurang", "kurang"]

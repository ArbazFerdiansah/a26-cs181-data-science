import io

import pandas as pd
import pytest

from pembaca_unggahan import baca_transaksi, urai_angka


def test_angka_format_indonesia():
    berat = urai_angka(pd.Series(["2,5", "1.250,5", "3"]))
    assert berat.tolist() == [2.5, 1250.5, 3.0]
    uang = urai_angka(pd.Series(["Rp 125.000", "47.500", "1.250.000"]), uang=True)
    assert uang.tolist() == [125000.0, 47500.0, 1250000.0]


def test_unggahan_melaporkan_sel_gagal_dan_menghitung_harga():
    csv = io.StringIO(
        "periode,jumlah_ekor,berat_kg,uang_masuk_rp\n"
        "2026-06,4,\"1,5\",Rp 70.000\n"
        "2026-06,3,satu kilo,45.000\n"
        "bukan-periode,2,1,40.000\n"
    )
    data, catatan = baca_transaksi(csv)
    assert len(data) == 2
    assert data.loc[0, "berat_kg"] == 1.5
    assert data.loc[0, "uang_masuk_rp"] == 70000
    assert round(data.loc[0, "harga_per_kg_rp"]) == 46667
    assert any("tidak terbaca" in c for c in catatan)
    assert any("periode" in c for c in catatan)


def test_unggahan_tanpa_kolom_wajib_ditolak():
    with pytest.raises(ValueError):
        baca_transaksi(io.StringIO("nama,alamat\nA,B\n"))

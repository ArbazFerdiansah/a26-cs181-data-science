import pandas as pd

from api_connector import (
    extract_records,
    normalise_daily_records,
    normalise_transaction_records,
)


def test_extract_nested_records():
    result = extract_records({"ok": True, "data": {"items": [{"id": 1}, {"id": 2}]}})
    assert len(result) == 2
    assert result.iloc[0]["id"] == 1


def test_normalise_transaction_aliases_and_indonesian_amount():
    raw = pd.DataFrame([
        {"tanggal_transaksi": "2026-12-01", "jumlah_ikan": 7, "weight_kg": "2,5", "total": "Rp 125.000"}
    ])
    result = normalise_transaction_records(raw)
    assert result.loc[0, "periode"] == "2026-12"
    assert result.loc[0, "jumlah_ekor"] == 7
    assert result.loc[0, "berat_kg"] == 2.5
    assert result.loc[0, "uang_masuk_rp"] == 125000
    assert result.loc[0, "harga_per_kg_rp"] == 50000


def test_normalise_daily_api_aliases():
    raw = pd.DataFrame([
        {"date": "2026-11-01", "stock_kg": 20, "stock_count": 70, "sales_kg": 1.2},
        {"date": "2026-11-02", "stock_kg": 19, "stock_count": 66, "sales_kg": 1.0},
    ])
    result = normalise_daily_records(raw)
    assert list(result.columns) == [
        "tanggal", "stok_kg", "stok_ekor", "penjualan_kg", "penjualan_ekor",
        "jumlah_transaksi", "panen_kg", "panen_ekor",
    ]
    assert result.loc[0, "stok_kg"] == 20
    assert result.loc[0, "penjualan_kg"] == 1.2

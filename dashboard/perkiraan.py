"""Perkiraan penjualan dari keluaran langsung model untuk 7, 14, 21, dan 28 hari.

Model permintaan menghasilkan empat angka sekaligus (total terjual 7/14/21/28 hari ke depan),
dan keempat angka inilah yang dievaluasi di notebook. Modul ini memanggil model yang sama
dengan fitur yang sama (forecast_engine.build_features), tanpa mengubah model maupun mesin
proyeksi.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

import forecast_engine as fe

HORIZON = list(fe.HORIZON_HARI)  # [7, 14, 21, 28]


def keluaran_langsung(riwayat: pd.DataFrame, paket: dict[str, Any]) -> pd.DataFrame:
    """Total terjual (kg dan ekor) 7/14/21/28 hari setelah tanggal terakhir riwayat.

    Hasil berupa satu baris per horizon dengan kolom horizon_hari, tanggal_akhir, kg, ekor.
    """
    harian = fe.normalise_daily_history(riwayat)
    acuan = harian.index.max()
    fitur = pd.DataFrame([fe.build_features(acuan, harian)])[paket["fitur"]]
    kg = np.maximum(np.asarray(paket["model_permintaan_kg"].predict(fitur), dtype=float).reshape(-1), 0)
    ekor = np.maximum(np.asarray(paket["model_permintaan_ekor"].predict(fitur), dtype=float).reshape(-1), 0)
    if len(kg) != len(HORIZON) or len(ekor) != len(HORIZON):
        raise ValueError("Model tidak menghasilkan empat horizon 7/14/21/28 hari seperti di notebook.")
    return pd.DataFrame({
        "horizon_hari": HORIZON,
        "tanggal_akhir": [acuan + pd.Timedelta(days=h) for h in HORIZON],
        "kg": kg,
        "ekor": ekor,
    })


def mae_per_horizon(evaluasi: pd.DataFrame, model: str = "RandomForest_fitur_lengkap") -> pd.DataFrame:
    """MAE data uji per horizon untuk kg dan ekor, langsung dari ekspor evaluasi notebook."""
    ev = evaluasi[evaluasi["model"] == model]
    tabel = ev.pivot_table(index="horizon_hari", columns="target", values="MAE")
    return tabel.rename(columns={"permintaan_kg": "mae_kg", "permintaan_ekor": "mae_ekor"}).reset_index()


def hari_stok_habis(perkiraan: pd.DataFrame, stok: float, kolom: str) -> float | None:
    """Hari ke berapa perkiraan kumulatif melewati stok sekarang.

    Antara dua horizon dipakai garis lurus, karena model hanya memberi empat titik.
    Mengembalikan None bila stok masih cukup sampai hari ke-28.
    """
    hari = np.array([0.0] + [float(h) for h in perkiraan["horizon_hari"]])
    nilai = np.array([0.0] + [float(v) for v in perkiraan[kolom]])
    if stok <= 0:
        return 0.0
    for i in range(1, len(hari)):
        if nilai[i] >= stok:
            if nilai[i] == nilai[i - 1]:
                return float(hari[i])
            return float(hari[i - 1] + (stok - nilai[i - 1]) / (nilai[i] - nilai[i - 1]) * (hari[i] - hari[i - 1]))
    return None

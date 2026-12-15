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


def _titik(perkiraan: pd.DataFrame, kolom: str) -> tuple[np.ndarray, np.ndarray]:
    hari = np.array([0.0] + [float(h) for h in perkiraan["horizon_hari"]])
    nilai = np.array([0.0] + [float(v) for v in perkiraan[kolom]])
    return hari, nilai


def _lewat(hari: np.ndarray, nilai: np.ndarray, batas: float, dari: float, sampai: float) -> float | None:
    """Hari pertama di [dari, sampai] saat garis kumulatif mencapai batas."""
    titik = sorted(set([dari, sampai] + [h for h in hari if dari < h < sampai]))
    for t0, t1 in zip(titik[:-1], titik[1:]):
        v0, v1 = np.interp(t0, hari, nilai), np.interp(t1, hari, nilai)
        if v0 >= batas:
            return float(t0)
        if v1 >= batas:
            return float(t0 + (batas - v0) / (v1 - v0) * (t1 - t0))
    return None


def hari_stok_habis(perkiraan: pd.DataFrame, stok: float, kolom: str,
                    panen: float = 0.0, hari_panen: float | None = None) -> float | None:
    """Hari ke berapa perkiraan terjual kumulatif melewati stok yang tersedia.

    Antara dua horizon dipakai garis lurus, karena model hanya memberi empat titik.
    Panen rencana (opsional) menambah stok mulai hari_panen. Mengembalikan None bila
    stok masih cukup sampai horizon terakhir.
    """
    hari, nilai = _titik(perkiraan, kolom)
    akhir = float(hari[-1])
    if stok <= 0 and not (panen > 0 and hari_panen == 0):
        return 0.0
    if panen <= 0 or hari_panen is None or hari_panen > akhir:
        return _lewat(hari, nilai, stok, 0.0, akhir)
    sebelum = _lewat(hari, nilai, stok, 0.0, float(hari_panen)) if hari_panen > 0 else None
    if sebelum is not None and sebelum < hari_panen:
        return sebelum
    return _lewat(hari, nilai, stok + panen, float(hari_panen), akhir)


def rencana_mingguan(perkiraan: pd.DataFrame, stok: float, kolom: str,
                     panen: float = 0.0, minggu_panen: int | None = None) -> pd.DataFrame:
    """Perkiraan terjual per minggu dan sisa stok di akhir tiap minggu.

    Terjual per minggu adalah selisih dua keluaran model yang berurutan (7, 14, 21, 28 hari).
    Panen rencana dianggap masuk di awal minggu_panen (1 = minggu pertama).
    Sisa negatif berarti kekurangan.
    """
    kumulatif = perkiraan[kolom].to_numpy(dtype=float)
    terjual = np.diff(np.concatenate([[0.0], kumulatif]))
    minggu = np.arange(1, len(kumulatif) + 1)
    masuk = np.where((minggu_panen is not None) & (minggu >= (minggu_panen or 0)), panen, 0.0)
    return pd.DataFrame({
        "minggu": minggu,
        "tanggal_akhir": perkiraan["tanggal_akhir"].to_numpy(),
        "terjual": terjual,
        "kumulatif": kumulatif,
        "panen": np.where(minggu == (minggu_panen or 0), panen, 0.0),
        "sisa": stok + masuk - kumulatif,
    })

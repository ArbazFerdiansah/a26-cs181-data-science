"""Mesin proyeksi yang mengikuti rekayasa fitur dan prediksi rekursif di notebook model permintaan."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

# Path dihitung dari lokasi file ini, sehingga sama saat dijalankan lokal maupun di Streamlit Cloud.
REPO_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = REPO_ROOT / "models" / "model_permintaan_ikan.joblib"
DASHBOARD_DATA = REPO_ROOT / "models" / "dashboard"

HORIZON_HARI = [7, 14, 21, 28]
TANGGAL_IDUL_FITRI = [
    pd.Timestamp("2024-04-10"),
    pd.Timestamp("2025-03-31"),
    pd.Timestamp("2026-03-21"),
]
HARI_SEBELUM_IDUL_FITRI = 14
HARI_SESUDAH_IDUL_FITRI = 7


def load_model_package(path: str | Path = MODEL_PATH) -> dict[str, Any]:
    """Load the trained model bundle produced by the notebook."""
    package = joblib.load(path)
    required = {"model_permintaan_kg", "model_permintaan_ekor", "fitur"}
    if not isinstance(package, dict) or not required.issubset(package):
        raise ValueError("Paket model tidak memiliki struktur yang diharapkan notebook.")
    return package


def normalise_daily_history(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalise one-row-per-day stock, sales and harvest history."""
    required = {
        "tanggal", "stok_kg", "stok_ekor", "penjualan_kg", "penjualan_ekor",
        "jumlah_transaksi", "panen_kg", "panen_ekor",
    }
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError("Kolom riwayat harian belum lengkap: " + ", ".join(missing))

    ordered_columns = [
        "tanggal", "stok_kg", "stok_ekor", "penjualan_kg", "penjualan_ekor",
        "jumlah_transaksi", "panen_kg", "panen_ekor",
    ]
    df = frame[ordered_columns].copy()
    df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")
    df = df.dropna(subset=["tanggal"]).copy()
    if df.empty:
        raise ValueError("Tidak ada tanggal valid pada riwayat harian.")

    numeric = [
        "stok_kg", "stok_ekor", "penjualan_kg", "penjualan_ekor",
        "jumlah_transaksi", "panen_kg", "panen_ekor",
    ]
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].replace([np.inf, -np.inf], np.nan)

    # Stock balances are required to seed the simulation. Missing flow values
    # are treated as zero, but missing stock values are forward-filled below.
    # When multiple updates exist on one date, take the last stock balance and
    # sum daily flows. This preserves stock snapshots and avoids dropping sales.
    df = df.sort_values("tanggal")
    grouped = df.groupby(df["tanggal"].dt.normalize(), sort=True)
    daily = grouped.agg({
        "stok_kg": "last", "stok_ekor": "last",
        "penjualan_kg": "sum", "penjualan_ekor": "sum",
        "jumlah_transaksi": "sum", "panen_kg": "sum", "panen_ekor": "sum",
    })
    daily.index = pd.DatetimeIndex(daily.index, name="tanggal")

    calendar = pd.date_range(daily.index.min(), daily.index.max(), freq="D", name="tanggal")
    daily = daily.reindex(calendar)
    daily[["stok_kg", "stok_ekor"]] = daily[["stok_kg", "stok_ekor"]].ffill()
    flow_cols = ["penjualan_kg", "penjualan_ekor", "jumlah_transaksi", "panen_kg", "panen_ekor"]
    daily[flow_cols] = daily[flow_cols].fillna(0.0)
    daily = daily.dropna(subset=["stok_kg", "stok_ekor"])

    for col in numeric:
        if not np.isfinite(daily[col].dropna().to_numpy(dtype=float)).all():
            raise ValueError(f"Kolom {col} mengandung angka tidak valid.")
        if (daily[col].dropna() < 0).any():
            raise ValueError(f"Kolom {col} tidak boleh berisi angka negatif.")
    if len(daily) < 28:
        raise ValueError("Model membutuhkan setidaknya 28 hari riwayat harian yang memiliki saldo stok.")
    return daily.astype({"jumlah_transaksi": float})


def dalam_jendela_tahun_baru(tanggal: pd.Timestamp) -> bool:
    tanggal = pd.Timestamp(tanggal)
    return (tanggal.month == 12 and tanggal.day >= 15) or (tanggal.month == 1 and tanggal.day <= 7)


def hitung_hari_idul_fitri(mulai: pd.Timestamp, selesai: pd.Timestamp) -> int:
    days = pd.date_range(pd.Timestamp(mulai), pd.Timestamp(selesai), freq="D")
    return sum(
        any(
            (tanggal - pd.Timedelta(days=HARI_SEBELUM_IDUL_FITRI)) <= day
            <= tanggal + pd.Timedelta(days=HARI_SESUDAH_IDUL_FITRI)
            for tanggal in TANGGAL_IDUL_FITRI
        )
        for day in days
    )


def hitung_hari_tahun_baru(mulai: pd.Timestamp, selesai: pd.Timestamp) -> int:
    days = pd.date_range(pd.Timestamp(mulai), pd.Timestamp(selesai), freq="D")
    return sum(dalam_jendela_tahun_baru(day) for day in days)


def build_features(tanggal: pd.Timestamp, daily_history: pd.DataFrame) -> dict[str, float]:
    """Create the same 28 model features used by the submitted notebook."""
    tanggal = pd.Timestamp(tanggal)
    history = daily_history.loc[:tanggal].tail(28)
    if len(history) < 28:
        raise ValueError("Dibutuhkan minimal 28 hari riwayat sebelum membuat fitur.")

    features: dict[str, float] = {
        "stok_kg_saat_ini": float(daily_history.loc[tanggal, "stok_kg"]),
        "stok_ekor_saat_ini": float(daily_history.loc[tanggal, "stok_ekor"]),
        "penjualan_kg_7hari": float(history["penjualan_kg"].tail(7).sum()),
        "penjualan_kg_14hari": float(history["penjualan_kg"].tail(14).sum()),
        "penjualan_kg_28hari": float(history["penjualan_kg"].sum()),
        "penjualan_ekor_7hari": float(history["penjualan_ekor"].tail(7).sum()),
        "penjualan_ekor_14hari": float(history["penjualan_ekor"].tail(14).sum()),
        "penjualan_ekor_28hari": float(history["penjualan_ekor"].sum()),
        "rata_penjualan_kg_harian_7hari": float(history["penjualan_kg"].tail(7).mean()),
        "rata_penjualan_kg_harian_28hari": float(history["penjualan_kg"].mean()),
        "rata_penjualan_ekor_harian_7hari": float(history["penjualan_ekor"].tail(7).mean()),
        "rata_penjualan_ekor_harian_28hari": float(history["penjualan_ekor"].mean()),
        "panen_kg_28hari": float(history["panen_kg"].sum()),
        "panen_ekor_28hari": float(history["panen_ekor"].sum()),
        "bulan_sin": float(np.sin(2 * np.pi * tanggal.month / 12)),
        "bulan_cos": float(np.cos(2 * np.pi * tanggal.month / 12)),
        "hari_tahun_sin": float(np.sin(2 * np.pi * tanggal.dayofyear / 365.25)),
        "hari_tahun_cos": float(np.cos(2 * np.pi * tanggal.dayofyear / 365.25)),
        "tahun_baru_hari_ini": int(dalam_jendela_tahun_baru(tanggal)),
        "idul_fitri_hari_ini": int(hitung_hari_idul_fitri(tanggal, tanggal) > 0),
    }
    for horizon in HORIZON_HARI:
        start = tanggal + pd.Timedelta(days=1)
        end = tanggal + pd.Timedelta(days=horizon)
        features[f"hari_tahun_baru_7_{horizon}"] = hitung_hari_tahun_baru(start, end)
        features[f"hari_idul_fitri_7_{horizon}"] = hitung_hari_idul_fitri(start, end)
    return features


def convert_duration_to_days(quantity: int, unit: str, anchor_date: pd.Timestamp) -> int:
    if int(quantity) < 1:
        raise ValueError("Durasi minimal 1.")
    anchor_date = pd.Timestamp(anchor_date)
    if unit == "hari":
        end_date = anchor_date + pd.Timedelta(days=int(quantity))
    elif unit == "bulan":
        end_date = anchor_date + pd.DateOffset(months=int(quantity))
    elif unit == "tahun":
        end_date = anchor_date + pd.DateOffset(years=int(quantity))
    else:
        raise ValueError("Satuan durasi harus hari, bulan, atau tahun.")
    days = int((end_date - anchor_date).days)
    if days > 3650:
        raise ValueError("Durasi dibatasi maksimal 10 tahun.")
    return days


def make_projection(
    history: pd.DataFrame,
    model_package: dict[str, Any],
    quantity: int = 30,
    unit: str = "hari",
    interval: str = "mingguan",
    harvest_plan: dict[str, dict[str, float]] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run recursive daily predictions and aggregate them to the requested interval."""
    if interval not in {"harian", "mingguan", "bulanan"}:
        raise ValueError("Interval harus harian, mingguan, atau bulanan.")
    daily_history = normalise_daily_history(history.reset_index() if history.index.name == "tanggal" else history)
    anchor_date = daily_history.index.max()
    total_days = convert_duration_to_days(quantity, unit, anchor_date)
    harvest_plan = harvest_plan or {}
    if not isinstance(harvest_plan, dict):
        raise ValueError("Rencana panen harus berupa dictionary berdasarkan tanggal.")
    kg_model = model_package["model_permintaan_kg"]
    fish_model = model_package["model_permintaan_ekor"]
    features_order = model_package["fitur"]
    if not isinstance(features_order, (list, tuple)) or not features_order:
        raise ValueError("Daftar fitur pada paket model kosong atau tidak valid.")

    missing_features = [name for name in features_order if name not in build_features(anchor_date, daily_history)]
    if missing_features:
        raise ValueError("Fitur model tidak tersedia pada proses forecast: " + ", ".join(missing_features))

    def prediction_scalar(model: Any, feature_frame: pd.DataFrame, target_name: str) -> float:
        prediction = np.asarray(model.predict(feature_frame), dtype=float)
        if prediction.size == 0:
            raise ValueError(f"Model {target_name} tidak menghasilkan prediksi.")
        value = float(prediction.reshape(-1)[0])
        if not np.isfinite(value):
            raise ValueError(f"Prediksi {target_name} menghasilkan nilai tidak valid.")
        return max(0.0, value)

    simulation = daily_history.copy()
    stock_kg = float(simulation.loc[anchor_date, "stok_kg"])
    stock_fish = float(simulation.loc[anchor_date, "stok_ekor"])
    daily_rows: list[dict[str, Any]] = []

    for step in range(1, total_days + 1):
        feature_date = simulation.index.max()
        feature_row = pd.DataFrame([build_features(feature_date, simulation)])[features_order]
        predicted_kg_7d = prediction_scalar(kg_model, feature_row, "permintaan kg")
        predicted_fish_7d = prediction_scalar(fish_model, feature_row, "permintaan ekor")
        demand_kg = predicted_kg_7d / 7.0
        demand_fish = predicted_fish_7d / 7.0

        target_date = anchor_date + pd.Timedelta(days=step)
        harvest = harvest_plan.get(target_date.date().isoformat(), {})
        harvest_kg = max(0.0, float(harvest.get("kg", 0.0) or 0.0))
        harvest_fish = max(0.0, float(harvest.get("ekor", 0.0) or 0.0))
        available_kg = stock_kg + harvest_kg
        available_fish = stock_fish + harvest_fish
        shortage_kg = max(0.0, demand_kg - available_kg)
        shortage_fish = max(0.0, demand_fish - available_fish)
        stock_kg = max(0.0, available_kg - demand_kg)
        stock_fish = max(0.0, available_fish - demand_fish)

        daily_rows.append({
            "tanggal": target_date,
            "permintaan_prediksi_kg": demand_kg,
            "permintaan_prediksi_ekor": demand_fish,
            "panen_kg": harvest_kg,
            "panen_ekor": harvest_fish,
            "proyeksi_stok_akhir_kg": stock_kg,
            "proyeksi_stok_akhir_ekor": stock_fish,
            "indikasi_kekurangan_kg": shortage_kg,
            "indikasi_kekurangan_ekor": shortage_fish,
        })
        simulation.loc[target_date, [
            "stok_kg", "stok_ekor", "penjualan_kg", "penjualan_ekor",
            "jumlah_transaksi", "panen_kg", "panen_ekor",
        ]] = [stock_kg, stock_fish, demand_kg, demand_fish, 0, harvest_kg, harvest_fish]

    daily_forecast = pd.DataFrame(daily_rows)
    frequency = {"harian": "D", "mingguan": "W-SUN", "bulanan": "M"}[interval]
    daily_forecast["periode"] = daily_forecast["tanggal"].dt.to_period(frequency)
    summary = daily_forecast.groupby("periode", sort=True).agg(
        tanggal_mulai=("tanggal", "min"),
        tanggal_target=("tanggal", "max"),
        permintaan_prediksi_kg=("permintaan_prediksi_kg", "sum"),
        permintaan_prediksi_ekor=("permintaan_prediksi_ekor", "sum"),
        panen_kg=("panen_kg", "sum"),
        panen_ekor=("panen_ekor", "sum"),
        proyeksi_stok_akhir_kg=("proyeksi_stok_akhir_kg", "last"),
        proyeksi_stok_akhir_ekor=("proyeksi_stok_akhir_ekor", "last"),
        indikasi_kekurangan_kg=("indikasi_kekurangan_kg", "sum"),
        indikasi_kekurangan_ekor=("indikasi_kekurangan_ekor", "sum"),
    ).reset_index(drop=True)
    summary["horizon_hari"] = (summary["tanggal_target"] - anchor_date).dt.days
    summary["tanggal_acuan"] = anchor_date.date().isoformat()
    summary["rata_berat_per_ikan_kg"] = (
        summary["permintaan_prediksi_kg"] / summary["permintaan_prediksi_ekor"].replace(0, np.nan)
    )
    summary["status_stok"] = np.where(
        (summary["indikasi_kekurangan_kg"] > 0) | (summary["indikasi_kekurangan_ekor"] > 0),
        "RISIKO STOK KURANG/HABIS", "Stok cukup menurut simulasi",
    )
    summary["label_data"] = "SIMULASI MODEL — PERLU VALIDASI OPERASIONAL"
    return summary, daily_forecast.drop(columns=["periode"])


def add_price_scenarios(summary: pd.DataFrame, normal_price: float = 38000.0,
                        peak_min: float = 45000.0, peak_max: float = 50000.0) -> pd.DataFrame:
    """Attach static notebook price scenarios; this is not a second ML model."""
    result = summary.copy()
    rows = []
    for _, row in result.iterrows():
        start = pd.Timestamp(row["tanggal_mulai"])
        end = pd.Timestamp(row["tanggal_target"])
        is_peak = hitung_hari_idul_fitri(start, end) > 0 or hitung_hari_tahun_baru(start, end) > 0
        low, high = (peak_min, peak_max) if is_peak else (normal_price, normal_price)
        mid = (low + high) / 2
        demand = float(row["permintaan_prediksi_kg"])
        stock = float(row["proyeksi_stok_akhir_kg"])
        rows.append({
            "skenario_harga": "Musim ramai (asumsi UMKM)" if is_peak else "Harga normal (acuan UMKM)",
            "harga_skenario_min_rp_per_kg": low,
            "harga_skenario_tengah_rp_per_kg": mid,
            "harga_skenario_max_rp_per_kg": high,
            "estimasi_omzet_min_rp": round(demand * low),
            "estimasi_omzet_tengah_rp": round(demand * mid),
            "estimasi_omzet_max_rp": round(demand * high),
            "estimasi_nilai_stok_tengah_rp": round(stock * mid),
            "catatan_harga": "Skenario statis, bukan prediksi ML; omzet kotor, bukan laba.",
        })
    return pd.concat([result.reset_index(drop=True), pd.DataFrame(rows)], axis=1)


def json_records(frame: pd.DataFrame) -> list[dict[str, Any]]:
    """Convert a DataFrame to JSON-safe records."""
    clean = frame.copy()
    for column in clean.columns:
        if pd.api.types.is_datetime64_any_dtype(clean[column]):
            clean[column] = clean[column].dt.strftime("%Y-%m-%d")
    clean = clean.replace({np.nan: None})
    return clean.to_dict(orient="records")

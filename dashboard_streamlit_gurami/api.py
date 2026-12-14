"""Optional FastAPI service for the Full-stack team to request forecasts."""
from __future__ import annotations

import os
import secrets
from datetime import date
from typing import Literal

import pandas as pd
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from forecast_engine import (
    add_price_scenarios,
    json_records,
    load_model_package,
    make_projection,
    normalise_daily_history,
)

app = FastAPI(
    title="Gurami Demand Forecast API",
    version="1.0.0",
    description="API prediksi permintaan gurami dan proyeksi stok. Output model berstatus estimasi/simulasi.",
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "https://admin.kanvaz.web.id,http://localhost:3000",
    ).split(",")
    if origin.strip()
]
FORECAST_API_KEY = os.getenv("KANVAZ_FORECAST_API_KEY", "").strip()
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class DailyRecord(BaseModel):
    tanggal: date
    stok_kg: float = Field(ge=0)
    stok_ekor: float = Field(ge=0)
    penjualan_kg: float = Field(default=0, ge=0)
    penjualan_ekor: float = Field(default=0, ge=0)
    jumlah_transaksi: float = Field(default=0, ge=0)
    panen_kg: float = Field(default=0, ge=0)
    panen_ekor: float = Field(default=0, ge=0)


class HarvestRecord(BaseModel):
    tanggal: date
    kg: float = Field(default=0, ge=0)
    ekor: float = Field(default=0, ge=0)


class ForecastRequest(BaseModel):
    history: list[DailyRecord] = Field(min_length=28)
    durasi: int = Field(default=30, ge=1, le=3650)
    satuan: Literal["hari", "bulan", "tahun"] = "hari"
    interval: Literal["harian", "mingguan", "bulanan"] = "mingguan"
    rencana_panen: list[HarvestRecord] = Field(default_factory=list)


@app.get("/health")
def health():
    return {"status": "ok", "service": "gurami-demand-forecast", "version": "1.0.0"}


@app.post("/api/v1/forecast")
def forecast(
    request: ForecastRequest,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
):
    # Configure KANVAZ_FORECAST_API_KEY for any non-local deployment.
    if FORECAST_API_KEY and not secrets.compare_digest(x_api_key or "", FORECAST_API_KEY):
        raise HTTPException(status_code=401, detail="API key tidak valid atau belum dikirim.")
    try:
        history = normalise_daily_history(pd.DataFrame([row.model_dump() for row in request.history]))
        harvest_plan = {
            row.tanggal.isoformat(): {"kg": row.kg, "ekor": row.ekor}
            for row in request.rencana_panen
        }
        model = load_model_package()
        summary, daily = make_projection(
            history.reset_index(), model, request.durasi, request.satuan,
            request.interval, harvest_plan,
        )
        summary = add_price_scenarios(summary)
        return {
            "status": "success",
            "label_data": "SIMULASI MODEL — PERLU VALIDASI OPERASIONAL",
            "anchor_date": history.index.max().date().isoformat(),
            "model": "RandomForestRegressor",
            "target": ["permintaan_kg", "permintaan_ekor"],
            "harga": "Skenario statis; bukan prediksi ML",
            "summary": json_records(summary),
            "daily": json_records(daily),
            "warning": "Model dilatih pada data sintetis. Hasil belum tervalidasi untuk operasi UMKM.",
        }
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

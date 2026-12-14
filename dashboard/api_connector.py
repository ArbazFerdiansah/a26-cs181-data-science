"""Small, configurable HTTP connector for the Kanvaz backend APIs.

The connector deliberately accepts full endpoint URLs because API route names can
vary between deployments. Credentials are passed at runtime and are never stored
in the source files.
"""
from __future__ import annotations

import json
import re
from typing import Any

import numpy as np
import pandas as pd
import requests


DEFAULT_TIMEOUT_SECONDS = 25


def request_json(
    url: str,
    method: str = "GET",
    token: str = "",
    auth_mode: str = "Bearer token",
    body_text: str = "",
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> Any:
    """Call a JSON endpoint and return its decoded JSON payload."""
    endpoint = (url or "").strip()
    if not endpoint:
        raise ValueError("URL endpoint belum diisi.")
    if not endpoint.startswith(("https://", "http://")):
        raise ValueError("URL harus diawali http:// atau https://.")

    headers = {"Accept": "application/json"}
    if token:
        if auth_mode == "Bearer token":
            headers["Authorization"] = f"Bearer {token.strip()}"
        elif auth_mode == "X-API-Key":
            headers["X-API-Key"] = token.strip()

    method = method.upper().strip()
    if method not in {"GET", "POST"}:
        raise ValueError("Metode yang didukung adalah GET atau POST.")

    kwargs: dict[str, Any] = {"headers": headers, "timeout": timeout}
    if method == "POST":
        if body_text.strip():
            try:
                body = json.loads(body_text)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Body JSON tidak valid: {exc.msg} (baris {exc.lineno}).") from exc
            if not isinstance(body, (dict, list)):
                raise ValueError("Body request harus berupa objek atau array JSON.")
        else:
            body = {}
        headers["Content-Type"] = "application/json"
        kwargs["json"] = body

    try:
        response = requests.request(method, endpoint, **kwargs)
        response.raise_for_status()
    except requests.HTTPError as exc:
        detail = ""
        try:
            detail = response.text[:700]
        except Exception:
            pass
        raise RuntimeError(
            f"API mengembalikan HTTP {response.status_code}. {detail or str(exc)}"
        ) from exc
    except requests.RequestException as exc:
        raise RuntimeError(f"Tidak dapat menghubungi API: {exc}") from exc

    try:
        return response.json()
    except ValueError as exc:
        raise ValueError("Respons API bukan JSON yang valid.") from exc


def _get_path(payload: Any, path: str) -> Any:
    current = payload
    for part in [p for p in path.strip().split(".") if p]:
        if isinstance(current, dict) and part in current:
            current = current[part]
        elif isinstance(current, list) and part.isdigit() and int(part) < len(current):
            current = current[int(part)]
        else:
            raise ValueError(f"Path respons '{path}' tidak ditemukan pada JSON API.")
    return current


def extract_records(payload: Any, records_path: str = "") -> pd.DataFrame:
    """Extract a record array from common REST response envelopes."""
    candidate = _get_path(payload, records_path) if records_path.strip() else payload
    if isinstance(candidate, list):
        rows = candidate
    elif isinstance(candidate, dict):
        rows = None
        common_keys = (
            "data", "items", "results", "records", "rows", "transactions",
            "penjualan", "history", "daily", "stok", "inventories",
        )
        for key in common_keys:
            if key in candidate:
                value = candidate[key]
                try:
                    return extract_records(value)
                except ValueError:
                    continue
        # Accept a single record object as a one-row response.
        if candidate and not any(isinstance(v, (dict, list)) for v in candidate.values()):
            rows = [candidate]
        else:
            raise ValueError(
                "Tidak menemukan array record pada respons API. Isi 'Path data pada JSON' "
                "dengan lokasi array, misalnya data.items atau result.records."
            )
    else:
        raise ValueError("Respons API harus berupa array atau objek JSON berisi array data.")

    if not rows:
        raise ValueError("API berhasil dipanggil, tetapi array data kosong.")
    if not all(isinstance(row, dict) for row in rows):
        raise ValueError("Setiap elemen data API harus berupa objek JSON.")
    return pd.json_normalize(rows)


def _find_column(frame: pd.DataFrame, aliases: tuple[str, ...]) -> str | None:
    lookup = {re.sub(r"[^a-z0-9]", "", str(col).lower()): str(col) for col in frame.columns}
    for alias in aliases:
        key = re.sub(r"[^a-z0-9]", "", alias.lower())
        if key in lookup:
            return lookup[key]
    return None


def _numeric(series: pd.Series, currency: bool = False) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    # Support values such as "Rp 125.000" and "1.250,5" from localized APIs.
    def parse(value: Any) -> float:
        if pd.isna(value):
            return np.nan
        if isinstance(value, (int, float, np.number)):
            return float(value)
        text = re.sub(r"[^0-9,.-]", "", str(value).strip())
        if not text:
            return np.nan
        if "," in text and "." in text:
            if text.rfind(",") > text.rfind("."):
                text = text.replace(".", "").replace(",", ".")
            else:
                text = text.replace(",", "")
        elif "," in text:
            # Currency values commonly use comma as a thousands separator;
            # weights usually use comma as a decimal separator.
            if currency and re.fullmatch(r"-?\d{1,3}(,\d{3})+", text):
                text = text.replace(",", "")
            else:
                text = text.replace(",", ".")
        elif currency and "." in text and re.fullmatch(r"-?\d{1,3}(\.\d{3})+", text):
            text = text.replace(".", "")
        return pd.to_numeric(text, errors="coerce")
    return series.map(parse)



def _parse_dates(series: pd.Series) -> pd.Series:
    def parse_one(value: Any):
        if pd.isna(value):
            return pd.NaT
        raw = str(value).strip()
        # ISO dates must remain year-month-day; local display dates use day-first.
        return pd.to_datetime(raw, errors="coerce", dayfirst=not bool(re.match(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}", raw)))
    return series.map(parse_one)

def normalise_transaction_records(records: pd.DataFrame) -> pd.DataFrame:
    """Map common transaction API field names to the dashboard schema."""
    df = records.copy()
    date_col = _find_column(df, (
        "tanggal", "tanggal_transaksi", "date", "transaction_date", "created_at",
        "createdAt", "datetime", "waktu_transaksi",
    ))
    period_col = _find_column(df, ("periode", "bulan", "month", "year_month", "period"))
    mapping = {
        "jumlah_ekor": ("jumlah_ekor", "ekor", "total_ekor", "fish_count", "quantity_fish", "qty_fish", "jumlah_ikan"),
        "berat_kg": ("berat_kg", "weight_kg", "total_weight_kg", "berat", "weight", "total_kg"),
        "uang_masuk_rp": ("uang_masuk_rp", "total_penjualan", "total_sales", "revenue", "amount", "total_amount", "grand_total", "total"),
        "harga_per_kg_rp": ("harga_per_kg_rp", "price_per_kg", "harga_kg", "unit_price", "harga_satuan"),
        "id_penjualan": ("id_penjualan", "id_transaksi", "transaction_id", "id", "kode_transaksi"),
    }
    out = pd.DataFrame(index=df.index)
    if period_col:
        out["periode"] = df[period_col].astype(str).str.slice(0, 7)
    elif date_col:
        date = _parse_dates(df[date_col])
        out["periode"] = date.dt.strftime("%Y-%m")
        out["tanggal"] = date
    else:
        raise ValueError(
            "Data API transaksi perlu kolom tanggal/created_at atau periode/bulan. "
            f"Kolom yang diterima: {', '.join(map(str, df.columns))}"
        )

    for target, aliases in mapping.items():
        source = _find_column(df, aliases)
        if source:
            out[target] = (
                df[source] if target == "id_penjualan"
                else _numeric(df[source], currency=target in {"jumlah_ekor", "uang_masuk_rp", "harga_per_kg_rp"})
            )
        elif target == "id_penjualan":
            out[target] = [f"API-{i + 1:05d}" for i in range(len(df))]
        elif target == "harga_per_kg_rp":
            out[target] = np.nan
        else:
            out[target] = np.nan

    out = out[out["periode"].astype(str).str.match(r"^\d{4}-\d{2}$", na=False)].copy()
    if out.empty:
        raise ValueError("Tidak ada transaksi API dengan periode/tanggal yang valid.")
    for col in ("jumlah_ekor", "berat_kg", "uang_masuk_rp", "harga_per_kg_rp"):
        out[col] = pd.to_numeric(out[col], errors="coerce")
    can_derive = out["harga_per_kg_rp"].isna() & out["berat_kg"].gt(0) & out["uang_masuk_rp"].notna()
    out.loc[can_derive, "harga_per_kg_rp"] = out.loc[can_derive, "uang_masuk_rp"] / out.loc[can_derive, "berat_kg"]
    if out[["jumlah_ekor", "berat_kg", "uang_masuk_rp"]].notna().sum().sum() == 0:
        raise ValueError("Data API tidak memuat jumlah ekor, berat, maupun uang masuk yang dikenali.")
    return out.reset_index(drop=True)


def normalise_daily_records(records: pd.DataFrame) -> pd.DataFrame:
    """Map common operational API fields to the daily stock-history schema."""
    df = records.copy()
    aliases = {
        "tanggal": ("tanggal", "date", "created_at", "snapshot_date", "record_date", "waktu"),
        "stok_kg": ("stok_kg", "stock_kg", "saldo_stok_kg", "inventory_kg", "berat_stok", "stok_berat_kg"),
        "stok_ekor": ("stok_ekor", "stock_fish", "stock_count", "jumlah_stok", "saldo_ekor", "inventory_count"),
        "penjualan_kg": ("penjualan_kg", "sales_kg", "terjual_kg", "berat_terjual_kg"),
        "penjualan_ekor": ("penjualan_ekor", "sales_fish", "sold_count", "ekor_terjual", "jumlah_ikan_terjual"),
        "jumlah_transaksi": ("jumlah_transaksi", "transactions", "transaction_count", "total_transaksi"),
        "panen_kg": ("panen_kg", "harvest_kg", "hasil_panen_kg"),
        "panen_ekor": ("panen_ekor", "harvest_fish", "harvest_count", "hasil_panen_ekor"),
    }
    out = pd.DataFrame(index=df.index)
    for target, names in aliases.items():
        source = _find_column(df, names)
        if source:
            out[target] = df[source] if target == "tanggal" else _numeric(df[source], currency=target == "stok_ekor")
        elif target in {"penjualan_kg", "penjualan_ekor", "jumlah_transaksi", "panen_kg", "panen_ekor"}:
            out[target] = 0.0
        else:
            raise ValueError(
                f"Kolom wajib '{target}' tidak ditemukan pada API. "
                f"Kolom yang diterima: {', '.join(map(str, df.columns))}"
            )
    out["tanggal"] = _parse_dates(out["tanggal"])
    for col in [c for c in out.columns if c != "tanggal"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    out = out.dropna(subset=["tanggal", "stok_kg", "stok_ekor"])
    if out.empty:
        raise ValueError("Data API tidak memiliki tanggal dan saldo stok kg/ekor yang valid.")
    return out.reset_index(drop=True)

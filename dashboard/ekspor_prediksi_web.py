"""Ekspor hasil prediksi stok ke satu file JSON untuk ditampilkan web admin tim Full-stack.

File ini dibuat dari model, data contoh, dan fungsi yang sama dengan halaman Perkiraan dasbor,
sehingga angkanya sama dengan yang tampil di dasbor (dijaga oleh tests/test_ekspor_prediksi_web.py).
Web tidak menjalankan model; web cukup membaca file ini.

Semua angka berasal dari data contoh (sintetis) sampai tanggal acuan, bukan data asli UMKM.
Data contoh sudah final, jadi file cukup dibuat sekali. Jalankan dari root repositori:

    python dashboard/ekspor_prediksi_web.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd

import data_loader as dl
import forecast_engine as fe
import perkiraan as pk

VERSI_FORMAT = "1.0"
FILE_MODEL = dl.REPO_ROOT / "models" / "model_permintaan_ikan.joblib"
FILE_KELUARAN = dl.REPO_ROOT / "models" / "prediksi_stok_web.json"
TAUTAN_RINCIAN = "https://dasbor-gurami-mang-ujang.streamlit.app/perkiraan"
URUTAN_STATUS = ["aman", "menipis", "kurang"]
NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _r(nilai: float) -> float:
    return round(float(nilai), 3)


def status_sisa(sisa: float, batas: float) -> str:
    """Aturan yang sama dengan tabel di halaman Perkiraan."""
    if sisa < 0:
        return "kurang"
    return "menipis" if sisa < batas else "aman"


def buat_prediksi_web() -> dict[str, Any]:
    data, _ = dl.data_pantau()
    produk = dl.muat_produk_toko()
    hasil = pk.keluaran_langsung(dl.muat_riwayat(), fe.load_model_package(FILE_MODEL))
    mae = pk.mae_per_horizon(dl.muat_evaluasi()).set_index("horizon_hari")

    acuan = data["tanggal"].max()
    stok = {"kg": float(data["stok_kg"].iloc[-1]), "ekor": float(data["stok_ekor"].iloc[-1])}
    batas = {
        "kg": float(produk["batas_stok_menipis_kg"]),
        "ekor": float(round(produk["batas_stok_menipis_kg"] * produk["rata_ikan_per_kg"])),
    }
    rencana = {u: pk.rencana_mingguan(hasil, stok[u], u) for u in ("kg", "ekor")}

    # Tanggal habis = paling awal dari hitungan kg dan ekor, sama dengan halaman Perkiraan.
    hari_u = [h for h in (pk.hari_stok_habis(hasil, stok[u], u) for u in ("kg", "ekor")) if h is not None]
    hari = int(min(hari_u)) if hari_u else None

    n_akhir = int(hasil["horizon_hari"].iloc[-1])
    per_minggu = []
    for i in range(len(hasil)):
        mulai = acuan + pd.Timedelta(days=7 * i + 1)
        selesai = mulai + pd.Timedelta(days=6)
        sisa = {u: float(rencana[u]["sisa"].iloc[i]) for u in ("kg", "ekor")}
        # Status minggu = yang paling buruk dari hitungan kg dan ekor.
        status = max((status_sisa(sisa[u], batas[u]) for u in ("kg", "ekor")), key=URUTAN_STATUS.index)
        per_minggu.append({
            "minggu": i + 1,
            "mulai": mulai.date().isoformat(),
            "selesai": selesai.date().isoformat(),
            "terjual_kg": _r(rencana["kg"]["terjual"].iloc[i]),
            "terjual_ekor": _r(rencana["ekor"]["terjual"].iloc[i]),
            "sisa_kg": _r(sisa["kg"]),
            "sisa_ekor": _r(sisa["ekor"]),
            "status": status,
        })

    return {
        "versi_format": VERSI_FORMAT,
        "sumber_data": "sintetis",
        "label": {
            "hasil": "Hasil model",
            "data": f"Data contoh s.d. {acuan.day} {NAMA_BULAN[acuan.month - 1]} {acuan.year}",
        },
        "keterangan": (
            "Perkiraan penjualan yang terlayani dari model Random Forest yang dilatih pada data contoh (sintetis), "
            "bukan data asli UMKM. Berlaku untuk data contoh sampai tanggal acuan; tidak mengikuti transaksi yang "
            "dicatat setelahnya dan tidak mengikuti filter periode di web."
        ),
        "model": {
            "nama": "Random Forest permintaan 7/14/21/28 hari (kg dan ekor)",
            "file": "models/model_permintaan_ikan.joblib",
            "sha256": _sha256(FILE_MODEL),
        },
        "tanggal_acuan": acuan.date().isoformat(),
        "stok_acuan": {"kg": _r(stok["kg"]), "ekor": _r(stok["ekor"])},
        "batas_menipis": {"kg": _r(batas["kg"]), "ekor": _r(batas["ekor"])},
        "perkiraan_habis": None if hari is None else {
            "tanggal": (acuan + pd.Timedelta(days=hari)).date().isoformat(),
            "hari_setelah_acuan": hari,
        },
        "terjual_28_hari": {"kg": _r(hasil["kg"].iloc[-1]), "ekor": _r(hasil["ekor"].iloc[-1])},
        "rata_meleset_28_hari": {
            "kg": _r(mae.loc[n_akhir, "mae_kg"]),
            "ekor": _r(mae.loc[n_akhir, "mae_ekor"]),
            "keterangan": "MAE model pada data uji (rata-rata meleset), bukan rentang keyakinan",
        },
        "kekurangan_28_hari": {
            u: _r(max(0.0, -float(rencana[u]["sisa"].min()))) for u in ("kg", "ekor")
        },
        "per_minggu": per_minggu,
        "pembulatan": (
            "Angka disimpan dengan 3 desimal. Untuk tampilan, bulatkan nilai mutlaknya: ekor tanpa desimal, "
            "kg 1 desimal; sisa negatif ditampilkan sebagai 'Kurang ...'. Terjual per minggu yang sudah "
            "dibulatkan bisa selisih 1 dari total 28 hari."
        ),
        "tautan_rincian": TAUTAN_RINCIAN,
    }


def tulis(path: Path = FILE_KELUARAN) -> dict[str, Any]:
    isi = buat_prediksi_web()
    path.write_text(json.dumps(isi, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return isi


if __name__ == "__main__":
    hasil = tulis()
    print(f"Ditulis: {FILE_KELUARAN.relative_to(dl.REPO_ROOT)} (tanggal acuan {hasil['tanggal_acuan']})")
    print(f"SHA256 file: {_sha256(FILE_KELUARAN)}")

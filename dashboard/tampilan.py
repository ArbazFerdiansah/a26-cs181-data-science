"""Format angka Indonesia, palet warna, dan template grafik yang dipakai semua halaman."""
from __future__ import annotations

import math

import plotly.graph_objects as go
import plotly.io as pio

# Warna mengikuti web toko (tim FS). Pasangan biru dan oranye tetap terbedakan bagi
# pembaca buta warna merah-hijau; setiap seri juga diberi label teks langsung.
WARNA_UTAMA = "#134e41"      # hijau tua, warna utama web
WARNA_TERJUAL = "#075985"    # biru, dipakai web untuk "terjual"
WARNA_TERJUAL_MUDA = "#7dd3fc"
WARNA_PASAR = "#b45309"      # oranye tua, pembanding harga pasar
WARNA_PERINGATAN = "#92400e" # kuning tua, dipakai web untuk "koreksi"
WARNA_ABU = "#78716c"
FONT = "'Plus Jakarta Sans', sans-serif"

NAMA_BULAN = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April", 5: "Mei", 6: "Juni",
    7: "Juli", 8: "Agustus", 9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}


def _ribuan(teks: str) -> str:
    """Tukar pemisah gaya Inggris (1,234.5) menjadi gaya Indonesia (1.234,5)."""
    return teks.replace(",", "_").replace(".", ",").replace("_", ".")


def angka(nilai: float | int | None, desimal: int = 0) -> str:
    if nilai is None or (isinstance(nilai, float) and math.isnan(nilai)):
        return "–"
    return _ribuan(f"{nilai:,.{desimal}f}")


def rupiah(nilai: float | int | None) -> str:
    if nilai is None or (isinstance(nilai, float) and math.isnan(nilai)):
        return "–"
    return "Rp" + angka(round(nilai), 0)


def rupiah_singkat(nilai: float | int | None) -> str:
    """Rupiah ringkas untuk kartu KPI, misalnya Rp7,0 jt."""
    if nilai is None or (isinstance(nilai, float) and math.isnan(nilai)):
        return "–"
    if abs(nilai) >= 1_000_000:
        return f"Rp{angka(nilai / 1_000_000, 1)} jt"
    if abs(nilai) >= 10_000:
        return f"Rp{angka(nilai / 1_000, 0)} rb"
    return rupiah(nilai)


def persen(nilai: float | None, desimal: int = 0, tanda: bool = True) -> str:
    if nilai is None or (isinstance(nilai, float) and math.isnan(nilai)):
        return "–"
    teks = angka(abs(nilai) * 100, desimal) + "%"
    if not tanda:
        return teks
    return ("+" if nilai >= 0 else "−") + teks


def nama_periode(periode: str) -> str:
    """'2026-02' menjadi 'Februari 2026'."""
    tahun, bulan = periode.split("-")
    return f"{NAMA_BULAN[int(bulan)]} {tahun}"


def tanggal(ts) -> str:
    return f"{ts.day} {NAMA_BULAN[ts.month]} {ts.year}"


def tanggal_singkat(ts) -> str:
    """Tanggal ringkas untuk kartu KPI, misalnya 8 Jan 2027."""
    return f"{ts.day} {NAMA_BULAN[ts.month][:3]} {ts.year}"


def pasang_template() -> None:
    """Satu template Plotly untuk semua grafik: font, pemisah angka Indonesia, dan warna."""
    template = go.layout.Template()
    template.layout = go.Layout(
        font=dict(family=FONT, size=13, color="#1c1917"),
        separators=",.",
        colorway=[WARNA_TERJUAL, WARNA_PASAR, WARNA_UTAMA, WARNA_TERJUAL_MUDA, WARNA_ABU],
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=8, t=40, b=8),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        xaxis=dict(showgrid=False, linecolor="#d6d3d1"),
        yaxis=dict(gridcolor="#e7e5e4", zerolinecolor="#d6d3d1", rangemode="tozero"),
        hoverlabel=dict(font_family=FONT),
    )
    pio.templates["gurami"] = template
    pio.templates.default = "plotly_white+gurami"

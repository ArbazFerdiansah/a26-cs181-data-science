"""
Membuat data demo web sintetis untuk web tim Full Stack.

Format, aturan, dan parameter mengikuti docs/kamus_data.md bagian 4:
- 4.1-4.4: empat tabel (produk_toko, panen, transaksi, mutasi_stok)
- 4.6: aturan antar tabel (semuanya dicek sebelum CSV ditulis)
- 4.7: parameter generator dan jangkar harga per bulan
- 4.8: tabel kalender_musim

Semua baris berlabel sumber_data = "sintetis". Skrip ini tidak membaca data
penjualan asli. Yang dibaca hanya median harga FishInfo Kab. Jombang per bulan
(data/external/fishinfo_jombang_bulanan_ringkasan.csv) untuk jangkar harga.

Output (folder --keluaran, bawaan data/sintetis/):
    produk_toko.csv, panen.csv, transaksi.csv, mutasi_stok.csv, metadata.json

Cara menjalankan (dari root repo):
    python src/buat_sintetis.py --tanggal-akhir 2026-12-23 --seed 2026

tanggal_akhir = 1 hari sebelum data dimuat atau dipakai demo. Seed yang sama
dan tanggal_akhir yang sama selalu menghasilkan file yang sama.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FISHINFO_RINGKASAN = ROOT / "data" / "external" / "fishinfo_jombang_bulanan_ringkasan.csv"
KELUARAN_BAWAAN = ROOT / "data" / "sintetis"

# ---------------------------------------------------------------------------
# Rentang tanggal_akhir yang valid
# ---------------------------------------------------------------------------
# - Paling awal 15 Des 2026: Kolam Budidaya 4-5 dipanen awal Desember (1-5 Des),
#   lalu perlu beberapa hari penjualan menjelang Tahun Baru supaya stok turun
#   ke saldo akhir ±20-30 kg tanpa melewati batas kepadatan 30 hari.
# - Paling akhir 31 Des 2026: Januari 2027 belum punya jangkar harga (FishInfo
#   baru sampai Nov 2026, perkiraan UMKM hanya untuk Tahun Baru) dan kalender
#   hari raya 2027 belum ada di tabel kalender_musim.
TANGGAL_AKHIR_MIN = date(2026, 12, 15)
TANGGAL_AKHIR_MAKS = date(2026, 12, 31)

# ---------------------------------------------------------------------------
# Parameter dari kamus data bagian 4.7
# ---------------------------------------------------------------------------
SUMBER_DATA = "sintetis"
ADMIN = "Pemilik"
ZONA = "+07:00"

JUMLAH_KOLAM = 5
EKOR_PER_KOLAM = 200                 # jawaban UMKM 27 Nov no. 3
TINGKAT_HIDUP = (0.80, 0.95)         # SNI 01-7241-2006 (sekunder); Aditya & Latuconsina 2023
KAPASITAS_EKOR_PER_TAHUN = 1000      # jawaban UMKM 27 Nov no. 3
JARAK_MIN_PANEN_HARI = 330           # asumsi (keputusan 5 Des)
BARIS_PANEN_PER_SIKLUS = (1, 3)
LAMA_SIKLUS_MAKS_HARI = 7            # baris panen satu siklus berjarak paling lama 7 hari (asumsi)

MAKS_TRANSAKSI_30_HARI = 42          # kepadatan bulan ramai di buku
MAKS_EKOR_30_HARI = 345

SALDO_AKHIR_KG = (20, 30)            # di atas batas stok menipis 10 kg
SALDO_AKHIR_EKOR_ACUAN = (80, 115)   # hanya acuan, tidak dipaksakan

BERAT_KG = (0.31, 8.0)               # berat per transaksi di buku, median ±2 kg
BERAT_MEDIAN_KG = 2.0
UKURAN_EKOR_PER_KG = (2.5, 6.7)      # ukuran per transaksi di buku, median ±4
HARGA_DEVIASI = (-0.05, 0.25)        # harga transaksi terhadap jangkar bulan itu

JANGKAR_BUKU = {"2026-02": 40000, "2026-06": 45464}   # median buku (Jun 45.463,5 dibulatkan)
JANGKAR_TAHUN_BARU = {"2026-12": 47500}               # jawaban UMKM 16 Nov: 45.000-50.000

# Contoh berlabel asumsi (tidak dicatat di buku)
PROPORSI_METODE = {"lokasi": 0.60, "cod": 0.25, "antar": 0.15}
PELUANG_BATAL = 0.03
PELUANG_HARI_TANPA_PENJUALAN = 0.35
BOBOT_MUSIM = {                      # pengali peluang penjualan harian (asumsi, efeknya dibuat kecil)
    "ramadan": 1.3,
    "menjelang_idul_fitri": 1.6,
    "menjelang_idul_adha": 1.6,
    "menjelang_tahun_baru": 1.8,
}
JUMLAH_NAMA_PEMBELI = 60
PELUANG_NAMA_KOSONG = 0.2
ALASAN_BATAL = ["Salah memasukkan berat", "Pembeli batal mengambil", "Salah memasukkan harga"]
CATATAN_TRANSAKSI = ["Gurame dibersihkan", "Minta ikan ukuran sedang", "Diambil sore"]

PRODUK_TOKO = {
    "nama_produk": "Ikan Gurame Segar",
    "deskripsi": "Gurame konsumsi dari kolam sendiri",
    "harga_per_kg_rp": "47500",
    "rata_ikan_per_kg": "3.9",
    "minimal_pemesanan_kg": "1.00",
    "batas_stok_menipis_kg": "10.00",
    "nomor_whatsapp": "6281234567890",
    "alamat": "Kabupaten Jombang, Jawa Timur",
    "jam_operasional": "Senin–Minggu, 07.00–17.00 WIB",
}
REF_PRODUK = (
    "harga_per_kg_rp: di dalam perkiraan harga Tahun Baru 45.000-50.000 (jawaban UMKM 16 Nov 2026); "
    "rata_ikan_per_kg: ukuran agregat Juni di buku 3,9 ekor/kg; "
    "alamat: informasi PIC tim tanpa alamat lengkap; "
    "deskripsi, minimal_pemesanan_kg, batas_stok_menipis_kg, nomor_whatsapp, jam_operasional: contoh, "
    "bukan data UMKM (nomor WhatsApp bukan nomor PIC)"
)

# ---------------------------------------------------------------------------
# kalender_musim (kamus data bagian 4.8)
# ---------------------------------------------------------------------------
KOLOM_KALENDER = ["nama_periode", "tanggal_mulai", "tanggal_selesai", "sumber_kalender", "disebut_oleh", "kode", "tahun"]
_W = "wawancara 23 Okt 2026"
_J16 = "jawaban UMKM 16 Nov"
KALENDER_MUSIM = [
    ("Menjelang Tahun Baru 2024 (awal rentang, kosong)", "2023-12-11", "2023-12-31", "kalender Masehi, 21 hari (asumsi)", f"{_W}, {_J16}", "menjelang_tahun_baru", 2023),
    ("Ramadan 1445 H", "2024-03-12", "2024-04-09", "penetapan pemerintah (sidang isbat)", f"{_W} (\"buat sahur atau buka\")", "ramadan", 2024),
    ("Menjelang Idul Fitri", "2024-03-20", "2024-04-09", "21 hari sebelum Idul Fitri (asumsi)", _J16, "menjelang_idul_fitri", 2024),
    ("Idul Fitri 1445 H", "2024-04-10", "2024-04-10", "penetapan pemerintah", _J16, "idul_fitri", 2024),
    ("Menjelang Idul Adha", "2024-05-27", "2024-06-16", "21 hari sebelum Idul Adha (asumsi)", _J16, "menjelang_idul_adha", 2024),
    ("Idul Adha 1445 H", "2024-06-17", "2024-06-17", "penetapan pemerintah", _J16, "idul_adha", 2024),
    ("Menjelang Tahun Baru 2025", "2024-12-11", "2024-12-31", "kalender Masehi, 21 hari (asumsi)", f"{_W}, {_J16}", "menjelang_tahun_baru", 2024),
    ("Ramadan 1446 H", "2025-03-01", "2025-03-30", "penetapan pemerintah (sidang isbat)", f"{_W} (\"buat sahur atau buka\")", "ramadan", 2025),
    ("Menjelang Idul Fitri", "2025-03-10", "2025-03-30", "21 hari sebelum Idul Fitri (asumsi)", _J16, "menjelang_idul_fitri", 2025),
    ("Idul Fitri 1446 H", "2025-03-31", "2025-03-31", "penetapan pemerintah", _J16, "idul_fitri", 2025),
    ("Menjelang Idul Adha", "2025-05-16", "2025-06-05", "21 hari sebelum Idul Adha (asumsi)", _J16, "menjelang_idul_adha", 2025),
    ("Idul Adha 1446 H", "2025-06-06", "2025-06-06", "penetapan pemerintah", _J16, "idul_adha", 2025),
    ("Menjelang Tahun Baru 2026", "2025-12-11", "2025-12-31", "kalender Masehi, 21 hari (asumsi)", f"{_W}, {_J16}", "menjelang_tahun_baru", 2025),
    ("Ramadan 1447 H", "2026-02-19", "2026-03-20", "penetapan pemerintah (sidang isbat)", f"{_W} (\"buat sahur atau buka\")", "ramadan", 2026),
    ("Menjelang Idul Fitri", "2026-02-28", "2026-03-20", "21 hari sebelum Idul Fitri (asumsi)", _J16, "menjelang_idul_fitri", 2026),
    ("Idul Fitri 1447 H", "2026-03-21", "2026-03-21", "penetapan pemerintah", _J16, "idul_fitri", 2026),
    ("Menjelang Idul Adha", "2026-05-06", "2026-05-26", "21 hari sebelum Idul Adha (asumsi)", _J16, "menjelang_idul_adha", 2026),
    ("Idul Adha 1447 H", "2026-05-27", "2026-05-27", "penetapan pemerintah", _J16, "idul_adha", 2026),
    ("Menjelang Tahun Baru 2027", "2026-12-11", "2026-12-31", "kalender Masehi, 21 hari (asumsi)", f"{_W}, {_J16} dan 27 Nov", "menjelang_tahun_baru", 2026),
]


class AturanDilanggar(Exception):
    """Dipakai saat data tidak memenuhi aturan kamus data bagian 4."""


# ---------------------------------------------------------------------------
# Fungsi bantu: berat disimpan sebagai bilangan bulat per 0,01 kg supaya tidak ada galat desimal
# ---------------------------------------------------------------------------
def kg_ke_teks(sen_kg: int) -> str:
    tanda = "-" if sen_kg < 0 else ""
    bulat, sisa = divmod(abs(sen_kg), 100)
    return f"{tanda}{bulat}.{sisa:02d}"


def teks_ke_sen_kg(teks: str) -> int:
    nilai = Decimal(teks)
    if nilai != nilai.quantize(Decimal("0.01")):
        raise ValueError(f"berat {teks} lebih dari 2 angka desimal")
    return int(nilai * 100)


def bulatkan(nilai: Decimal) -> int:
    return int(nilai.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def waktu_ke_teks(w: datetime) -> str:
    return w.strftime("%Y-%m-%dT%H:%M:%S") + ZONA


def teks_ke_waktu(teks: str) -> datetime:
    if not teks.endswith(ZONA):
        raise ValueError(f"waktu {teks} tidak memakai zona {ZONA}")
    return datetime.strptime(teks[: -len(ZONA)], "%Y-%m-%dT%H:%M:%S")


NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def tanggal_ke_teks(hari: date) -> str:
    return f"{hari.day} {NAMA_BULAN[hari.month - 1]} {hari.year}"


def rentang_tanggal(mulai: date, selesai: date):
    hari = mulai
    while hari <= selesai:
        yield hari
        hari += timedelta(days=1)


def tanggal_awal_rentang(tanggal_akhir: date) -> date:
    return tanggal_akhir.replace(year=tanggal_akhir.year - 3) + timedelta(days=1)


def baca_kalender() -> dict:
    """Kalender per tahun: {tahun: {kode: (mulai, selesai)}}."""
    hasil: dict = defaultdict(dict)
    for _, mulai, selesai, _, _, kode, tahun in KALENDER_MUSIM:
        hasil[tahun][kode] = (date.fromisoformat(mulai), date.fromisoformat(selesai))
    return hasil


def baca_jangkar_harga() -> dict:
    """Jangkar harga per bulan (kamus 4.7): median buku, lalu FishInfo, lalu perkiraan Tahun Baru."""
    if not FISHINFO_RINGKASAN.exists():
        raise AturanDilanggar(f"File jangkar harga tidak ditemukan: {FISHINFO_RINGKASAN}")
    jangkar = {}
    with open(FISHINFO_RINGKASAN, encoding="utf-8", newline="") as f:
        for baris in csv.DictReader(f):
            if baris["ikan_id"] == "616" and baris["tingkatan_dipakai"] == "1_jombang":
                jangkar[baris["periode"]] = int(baris["median_rp"])
    jangkar.update(JANGKAR_BUKU)          # aturan (1) menang atas FishInfo
    jangkar.update(JANGKAR_TAHUN_BARU)    # aturan (3)
    return jangkar


# ---------------------------------------------------------------------------
# Pembuat data
# ---------------------------------------------------------------------------
class PembuatData:
    def __init__(self, tanggal_akhir: date, seed: int):
        self.rng = np.random.default_rng(seed)
        self.akhir = tanggal_akhir
        self.awal = tanggal_awal_rentang(tanggal_akhir)
        self.kalender = baca_kalender()
        self.jangkar = baca_jangkar_harga()
        self.panen: list[dict] = []
        self.transaksi: list[dict] = []
        self.mutasi: list[dict] = []      # sebelum diberi id dan saldo
        self.terakhir: datetime | None = None   # waktu kejadian terakhir; semua waktu dibuat berurutan
        self.saldo_kg = 0
        self.saldo_ekor = 0
        self.nama_pembeli = [f"Pembeli {i:02d}" for i in range(1, JUMLAH_NAMA_PEMBELI + 1)]

    # --- bantu acak ---
    def acak_int(self, a: int, b: int) -> int:
        """Bilangan bulat acak a..b (termasuk b)."""
        return int(self.rng.integers(a, b + 1))

    def waktu_berikut(self, hari: date, jam_mulai: int, jeda_menit: tuple = (5, 120)) -> datetime:
        """Waktu kejadian berikutnya pada hari itu, selalu setelah kejadian sebelumnya (urutan saldo terjaga)."""
        dasar = datetime.combine(hari, time(jam_mulai))
        if self.terakhir is not None and self.terakhir >= dasar:
            w = self.terakhir + timedelta(minutes=self.acak_int(*jeda_menit))
        else:
            w = dasar + timedelta(minutes=self.acak_int(0, 59 if jam_mulai < 7 else 120))
        if w.date() != hari:
            w = datetime.combine(hari, time(23, 59))
            if self.terakhir is not None and w <= self.terakhir:
                raise AturanDilanggar(f"Terlalu banyak kejadian pada {hari}; waktu tidak cukup dalam satu hari.")
        self.terakhir = w
        return w

    def tambah_mutasi(self, waktu: datetime, jenis: str, d_kg: int, d_ekor: int, ref: str = "", ket: str = ""):
        self.saldo_kg += d_kg
        self.saldo_ekor += d_ekor
        if self.saldo_kg < 0 or self.saldo_ekor < 0:
            raise AturanDilanggar(f"Saldo negatif setelah mutasi {jenis} pada {waktu} (aturan 4.6 no. 4)")
        self.mutasi.append({"waktu": waktu, "jenis": jenis, "d_kg": d_kg, "d_ekor": d_ekor, "ref": ref, "ket": ket})

    # --- panen ---
    def buat_siklus_panen(self, kolam: int, mulai: date) -> list[dict]:
        """Satu siklus panen satu kolam budidaya: 1-3 baris, total ±200 ekor x tingkat hidup."""
        tingkat_hidup = float(self.rng.uniform(*TINGKAT_HIDUP))
        total_ekor = round(EKOR_PER_KOLAM * tingkat_hidup)
        ukuran = float(self.rng.uniform(3.4, 4.6))  # ekor/kg hasil panen (sekitar median buku ±4)
        n = self.acak_int(*BARIS_PANEN_PER_SIKLUS)
        porsi = self.rng.dirichlet(np.full(n, 4.0))
        ekor_baris = [max(1, int(round(total_ekor * p))) for p in porsi[:-1]]
        ekor_baris.append(total_ekor - sum(ekor_baris))
        if ekor_baris[-1] < 1:  # jaga-jaga pembulatan
            ekor_baris = [total_ekor]
        baris, hari = [], mulai
        for i, ekor in enumerate(ekor_baris):
            if i > 0:
                hari += timedelta(days=self.acak_int(1, 3))
            baris.append({"tanggal": hari, "kolam": kolam, "ekor": ekor,
                          "kg": max(1, round(ekor / ukuran * 100))})
        return baris

    def catat_panen(self, siklus: list[dict]):
        for b in siklus:
            id_panen = f"PN{len(self.panen) + 1:03d}"
            kembali = 0
            if self.rng.random() < 0.25 and b["ekor"] >= 20:
                kembali = max(1, round(b["ekor"] * float(self.rng.uniform(0.05, 0.12))))
            catatan = f"{b['ekor'] - kembali} ekor layak jual, {kembali} dikembalikan ke kolam budidaya" if kembali else ""
            self.panen.append({**b, "id": id_panen, "catatan": catatan})
            masuk_ekor = b["ekor"] - kembali
            masuk_kg = round(b["kg"] * masuk_ekor / b["ekor"])
            b["masuk"] = {"waktu": None, "kg": masuk_kg, "ekor": masuk_ekor, "id": id_panen,
                          "tanggal": b["tanggal"], "kolam": b["kolam"]}

    # --- harga ---
    def jangkar_bulan(self, hari: date) -> int:
        kunci = hari.strftime("%Y-%m")
        if kunci not in self.jangkar:
            raise AturanDilanggar(
                f"Bulan {kunci} tidak punya jangkar harga (kamus 4.7: median buku, FishInfo Kab. Jombang, "
                f"atau perkiraan Tahun Baru Des 2026). Generator berhenti.")
        return self.jangkar[kunci]

    def harga_transaksi(self, hari: date, metode: str) -> int:
        jangkar = self.jangkar_bulan(hari)
        peluang_beda = 0.7 if metode in ("cod", "antar") else 0.15
        if self.rng.random() < peluang_beda:
            batas_bawah = 1.05 if metode in ("cod", "antar") else 1 + HARGA_DEVIASI[0]
            faktor = float(self.rng.uniform(batas_bawah, 1 + HARGA_DEVIASI[1]))
            harga = int(round(jangkar * faktor / 500) * 500)
        else:
            harga = jangkar
        bawah = int(np.ceil(jangkar * (1 + HARGA_DEVIASI[0])))
        atas = int(np.floor(jangkar * (1 + HARGA_DEVIASI[1])))
        return min(max(harga, bawah), atas)

    # --- penjualan ---
    def bobot_hari(self, hari: date) -> float:
        kal = self.kalender.get(hari.year, {})
        for kode in ("idul_fitri", "idul_adha"):
            if kode in kal and kal[kode][0] <= hari <= kal[kode][1]:
                return 0.0   # hari raya: tidak berjualan (asumsi)
        bobot = 1.0
        for kode, pengali in BOBOT_MUSIM.items():
            if kode in kal and kal[kode][0] <= hari <= kal[kode][1]:
                bobot = max(bobot, pengali)
        return bobot

    def acak_berat(self) -> int:
        berat = float(self.rng.lognormal(np.log(BERAT_MEDIAN_KG), 0.55))
        berat = min(max(berat, BERAT_KG[0]), BERAT_KG[1])
        return int(round(berat * 100))

    def ekor_untuk_berat(self, berat: int) -> int:
        rasio = self.saldo_ekor / self.saldo_kg * 100 if self.saldo_kg else 4.0
        rasio *= float(self.rng.uniform(0.9, 1.1))
        rasio = min(max(rasio, UKURAN_EKOR_PER_KG[0] + 0.05), UKURAN_EKOR_PER_KG[1] - 0.05)
        ekor = max(1, round(berat / 100 * rasio))
        return min(ekor, self.saldo_ekor)

    def sesuaikan_ukuran(self, berat: int, ekor: int | None = None):
        """Menyesuaikan pasangan berat dan ekor agar ukuran 2,5-6,7 ekor/kg dan tidak melebihi saldo."""
        lo, hi = UKURAN_EKOR_PER_KG
        berat = min(berat, self.saldo_kg)
        if ekor is None:
            ekor = self.ekor_untuk_berat(berat)
        ekor = min(ekor, self.saldo_ekor)
        if ekor < 1 or berat < 1:
            return None
        while ekor * 100 < lo * berat and ekor < self.saldo_ekor:
            ekor += 1
        while ekor * 100 > hi * berat and ekor > 1:
            ekor -= 1
        if ekor * 100 < lo * berat:            # ekor kurang: berat dikecilkan
            berat = int(ekor * 100 / lo)
        if ekor * 100 > hi * berat:            # ekor terlalu banyak untuk beratnya: berat dinaikkan
            berat = int(np.ceil(ekor * 100 / hi))
        if berat < int(BERAT_KG[0] * 100) or berat > min(self.saldo_kg, int(BERAT_KG[1] * 100)):
            return None
        return berat, ekor

    def kepadatan_30_hari(self, hari: date) -> tuple[int, int]:
        """Jumlah transaksi dan ekor terjual dalam 30 hari sampai hari ini (aturan 4.6 no. 6)."""
        dari = hari - timedelta(days=29)
        dalam = [t for t in self.transaksi if dari <= t["tanggal"] <= hari]
        return len(dalam), sum(t["ekor"] for t in dalam if t["status"] == "selesai")

    def catat_transaksi(self, hari: date, berat: int, ekor: int, batal: bool = False):
        metode = str(self.rng.choice(list(PROPORSI_METODE), p=list(PROPORSI_METODE.values())))
        harga = self.harga_transaksi(hari, metode)
        waktu = self.waktu_berikut(hari, 7)
        id_trx = f"TRX{len(self.transaksi) + 1:04d}"
        nama = "" if self.rng.random() < PELUANG_NAMA_KOSONG else str(self.rng.choice(self.nama_pembeli))
        catatan = str(self.rng.choice(CATATAN_TRANSAKSI)) if self.rng.random() < 0.08 else ""
        trx = {"id": id_trx, "tanggal": hari, "waktu": waktu, "nama": nama, "kg": berat, "ekor": ekor,
               "harga": harga, "total": bulatkan(Decimal(berat) / 100 * harga), "metode": metode,
               "status": "selesai", "alasan": "", "waktu_batal": None, "catatan": catatan}
        self.tambah_mutasi(waktu, "terjual", -berat, -ekor, id_trx)
        if batal:
            waktu_batal = self.waktu_berikut(hari, 7, (5, 90))
            trx.update(status="dibatalkan", alasan=str(self.rng.choice(ALASAN_BATAL)), waktu_batal=waktu_batal)
            self.tambah_mutasi(waktu_batal, "batal_transaksi", berat, ekor, id_trx)
        self.transaksi.append(trx)

    def masukkan_stok_hari(self, hari: date, antrean: list[dict]):
        for m in antrean:
            if m["tanggal"] == hari and m["waktu"] is None:
                m["waktu"] = self.waktu_berikut(hari, 6, (1, 10))
                self.tambah_mutasi(m["waktu"], "masuk", m["kg"], m["ekor"], m["id"],
                                   f"Hasil sortir panen Kolam Budidaya {m['kolam']} — {tanggal_ke_teks(m['tanggal'])}")

    def jual_periode(self, mulai: date, selesai: date, antrean: list[dict], sisa_akhir_kg: int,
                     peristiwa: list[str]):
        """Penjualan harian dari mulai sampai selesai. Stok di akhir periode = sisa_akhir_kg."""
        hari_list = list(rentang_tanggal(mulai, selesai))
        bobot = []
        for hari in hari_list:
            b = self.bobot_hari(hari)
            if b > 0 and self.rng.random() < PELUANG_HARI_TANPA_PENJUALAN:
                b = 0.0
            bobot.append(b)
        # hari terakhir yang berjualan harus ada supaya target tercapai
        terakhir = max((i for i, b in enumerate(bobot) if b > 0), default=None)
        if terakhir is None:
            bobot[-1] = 1.0
            terakhir = len(bobot) - 1
        masuk_nanti = sum(m["kg"] for m in antrean if m["waktu"] is None and mulai <= m["tanggal"] <= selesai)
        sisa_target = self.saldo_kg + masuk_nanti - sisa_akhir_kg
        hari_kematian = {self.acak_int(0, max(0, terakhir - 1))} if "kematian" in peristiwa else set()
        hari_koreksi = {self.acak_int(0, max(0, terakhir - 1))} if "koreksi" in peristiwa else set()

        for i, hari in enumerate(hari_list):
            self.masukkan_stok_hari(hari, antrean)
            if i in hari_kematian and self.saldo_ekor > 10:
                ekor = self.acak_int(1, 3)
                kg = max(1, round(ekor * self.saldo_kg / self.saldo_ekor))
                self.tambah_mutasi(self.waktu_berikut(hari, 6, (1, 10)), "kematian", -kg, -ekor, "",
                                   "Ikan mati di kolam penjualan (contoh, asumsi)")
                sisa_target -= kg
            if i in hari_koreksi and self.saldo_ekor > 10:
                tanda = 1 if self.rng.random() < 0.5 else -1
                ekor = tanda * self.acak_int(1, 2)
                kg = tanda * self.acak_int(10, 30)
                self.tambah_mutasi(self.waktu_berikut(hari, 6, (1, 10)), "koreksi", kg, ekor, "",
                                   "Hitung ulang saat bersih kolam (contoh, asumsi)")
                sisa_target += kg
            if bobot[i] == 0 or sisa_target <= 0:
                continue
            if i == terakhir:
                self.habiskan_target(hari, sisa_target)
                sisa_target = 0
                continue
            bobot_sisa = sum(bobot[i:terakhir + 1])
            target_hari = sisa_target * bobot[i] / bobot_sisa
            n = int(self.rng.poisson(target_hari / 230))
            if n == 0 and self.rng.random() < target_hari / 230:
                n = 1
            for _ in range(n):
                tersedia = min(sisa_target, self.saldo_kg)
                if tersedia < int(BERAT_KG[0] * 100):
                    break
                berat = min(self.acak_berat(), tersedia)
                if 0 < tersedia - berat < int(BERAT_KG[0] * 100):
                    berat = tersedia if tersedia <= int(BERAT_KG[1] * 100) else berat - int(BERAT_KG[0] * 100)
                pasangan = self.sesuaikan_ukuran(berat)
                if pasangan is None:
                    break
                berat, ekor = pasangan
                n_30, ekor_30 = self.kepadatan_30_hari(hari)
                if n_30 >= MAKS_TRANSAKSI_30_HARI - 3 or ekor_30 + ekor > MAKS_EKOR_30_HARI - 15:
                    break   # sisa ruang 30 hari disimpan untuk hari terakhir periode
                batal = self.rng.random() < PELUANG_BATAL
                self.catat_transaksi(hari, berat, ekor, batal)
                if not batal:
                    sisa_target -= berat
        # stok habis: selisih timbang atau hitung yang tersisa dirapikan dengan koreksi
        if sisa_akhir_kg == 0 and (self.saldo_kg > 0 or self.saldo_ekor > 0):
            self.tambah_mutasi(self.waktu_berikut(selesai, 17, (10, 30)), "koreksi", -self.saldo_kg,
                               -self.saldo_ekor, "", "Selisih timbang atau hitung saat stok habis (contoh, asumsi)")

    def habiskan_target(self, hari: date, sisa_target: int):
        """Hari terakhir periode: jual sisa target dalam beberapa transaksi (masing-masing ≤ 8 kg)."""
        while sisa_target > 0 and self.saldo_kg > 0:
            berat = min(sisa_target, self.saldo_kg)
            if berat > int(BERAT_KG[1] * 100):
                berat = min(berat - int(BERAT_KG[0] * 100), int(float(self.rng.uniform(1.5, 4.0)) * 100))
            pasangan = self.sesuaikan_ukuran(berat, self.saldo_ekor if berat == self.saldo_kg else None)
            if pasangan is None:
                return   # sisa kecil dirapikan dengan koreksi di akhir periode
            berat, ekor = pasangan
            self.catat_transaksi(hari, berat, ekor)
            sisa_target -= berat

    # --- susunan per tahun ---
    def buat(self):
        tahun_list = [t for t in sorted(self.kalender) if "ramadan" in self.kalender[t]
                      and self.awal <= self.kalender[t]["ramadan"][0] <= self.akhir]
        for t in range(self.awal.year, self.akhir.year + 1):
            if t not in self.kalender or not self.kalender[t]:
                raise AturanDilanggar(f"Tahun {t} belum punya tanggal di kalender_musim (kamus 4.8). Generator berhenti.")
        for tahun in tahun_list:
            kal = self.kalender[tahun]
            # Kolam Budidaya 1-2: ±1 minggu sebelum Ramadan
            mulai_puasa = kal["ramadan"][0] - timedelta(days=self.acak_int(6, 9))
            puasa = self.buat_siklus_panen(1, mulai_puasa) + \
                self.buat_siklus_panen(2, mulai_puasa + timedelta(days=self.acak_int(0, 2)))
            # Kolam Budidaya 3: sebelum masa menjelang Idul Adha
            mulai_adha = kal["menjelang_idul_adha"][0] - timedelta(days=self.acak_int(1, 3))
            adha = self.buat_siklus_panen(3, mulai_adha)
            # Kolam Budidaya 4-5: awal Desember, untuk menjelang Tahun Baru dan Januari
            mulai_des = date(tahun, 12, self.acak_int(1, 3))
            desember = self.buat_siklus_panen(4, mulai_des) + \
                self.buat_siklus_panen(5, mulai_des + timedelta(days=self.acak_int(0, 2)))
            if max(b["tanggal"] for b in desember) >= self.akhir:
                raise AturanDilanggar("Panen Desember terakhir tidak muat sebelum tanggal_akhir.")
            for siklus in (puasa, adha, desember):
                siklus.sort(key=lambda b: b["tanggal"])
                self.catat_panen(siklus)

            # Penjualan puasa sampai sebelum panen Kolam 3 (sisa kecil terbawa)
            antrean = [b["masuk"] for b in puasa + adha]
            stok_puasa = sum(b["masuk"]["kg"] for b in puasa)
            self.masukkan_stok_hari(puasa[0]["tanggal"], antrean)
            self.jual_periode(puasa[0]["tanggal"], adha[0]["tanggal"] - timedelta(days=1),
                              [m for m in antrean if m["tanggal"] < adha[0]["tanggal"]],
                              sisa_akhir_kg=round(stok_puasa * float(self.rng.uniform(0.0, 0.10))),
                              peristiwa=["kematian"])
            # Penjualan Kolam 3 + sisa puasa sampai stok habis di akhir Juni
            habis_juni = date(tahun, 6, self.acak_int(20, 30))
            self.jual_periode(adha[0]["tanggal"], habis_juni, antrean, 0, ["koreksi"])
            # Juli-November tanpa stok; Desember sampai Januari (atau tanggal_akhir)
            antrean = [b["masuk"] for b in desember]
            if tahun == self.akhir.year:
                sisa = self.acak_int(SALDO_AKHIR_KG[0] * 100 + 50, SALDO_AKHIR_KG[1] * 100 - 50)
                self.jual_periode(desember[0]["tanggal"], self.akhir, antrean, sisa, ["kematian"])
            else:
                habis_jan = date(tahun + 1, 1, self.acak_int(20, 31))
                self.jual_periode(desember[0]["tanggal"], habis_jan, antrean, 0, ["kematian"])

    # --- susun tabel akhir ---
    def tabel(self) -> dict[str, list[dict]]:
        produk = [{**PRODUK_TOKO, "tanggal_update": self.akhir.isoformat(), "sumber_data": SUMBER_DATA,
                   "ref_sumber": REF_PRODUK}]
        panen = [{"id_panen": p["id"], "tanggal_panen": p["tanggal"].isoformat(),
                  "kolam": f"Kolam Budidaya {p['kolam']}", "jumlah_ekor": str(p["ekor"]),
                  "berat_kg": kg_ke_teks(p["kg"]), "catatan": p["catatan"], "sumber_data": SUMBER_DATA}
                 for p in self.panen]
        transaksi = [{"id_transaksi": t["id"], "tanggal_transaksi": t["tanggal"].isoformat(),
                      "waktu_dicatat": waktu_ke_teks(t["waktu"]), "nama_pembeli": t["nama"],
                      "berat_kg": kg_ke_teks(t["kg"]), "jumlah_ekor": str(t["ekor"]),
                      "harga_per_kg_rp": str(t["harga"]), "total_rp": str(t["total"]),
                      "metode_pengambilan": t["metode"], "status": t["status"],
                      "alasan_pembatalan": t["alasan"],
                      "waktu_dibatalkan": waktu_ke_teks(t["waktu_batal"]) if t["waktu_batal"] else "",
                      "catatan": t["catatan"], "sumber_data": SUMBER_DATA}
                     for t in sorted(self.transaksi, key=lambda t: t["waktu"])]
        # id transaksi diurutkan ulang menurut waktu
        peta_id = {t["id_transaksi"]: f"TRX{i:04d}" for i, t in enumerate(transaksi, 1)}
        for t in transaksi:
            t["id_transaksi"] = peta_id[t["id_transaksi"]]
        mutasi, saldo_kg, saldo_ekor = [], 0, 0
        for i, m in enumerate(sorted(self.mutasi, key=lambda m: m["waktu"]), 1):
            saldo_kg += m["d_kg"]
            saldo_ekor += m["d_ekor"]
            ref = peta_id.get(m["ref"], m["ref"])
            mutasi.append({"id_mutasi": f"MS{i:04d}", "waktu": waktu_ke_teks(m["waktu"]), "jenis": m["jenis"],
                           "perubahan_kg": kg_ke_teks(m["d_kg"]), "perubahan_ekor": str(m["d_ekor"]),
                           "saldo_kg": kg_ke_teks(saldo_kg), "saldo_ekor": str(saldo_ekor),
                           "id_referensi": ref, "keterangan": m["ket"], "admin": ADMIN,
                           "sumber_data": SUMBER_DATA})
        return {"produk_toko": produk, "panen": panen, "transaksi": transaksi, "mutasi_stok": mutasi}


# ---------------------------------------------------------------------------
# Pemeriksaan aturan (dijalankan pada nilai teks yang akan ditulis ke CSV)
# ---------------------------------------------------------------------------
KOLOM = {
    "produk_toko": ["nama_produk", "deskripsi", "harga_per_kg_rp", "rata_ikan_per_kg", "minimal_pemesanan_kg",
                    "batas_stok_menipis_kg", "nomor_whatsapp", "alamat", "jam_operasional", "tanggal_update",
                    "sumber_data", "ref_sumber"],
    "panen": ["id_panen", "tanggal_panen", "kolam", "jumlah_ekor", "berat_kg", "catatan", "sumber_data"],
    "transaksi": ["id_transaksi", "tanggal_transaksi", "waktu_dicatat", "nama_pembeli", "berat_kg", "jumlah_ekor",
                  "harga_per_kg_rp", "total_rp", "metode_pengambilan", "status", "alasan_pembatalan",
                  "waktu_dibatalkan", "catatan", "sumber_data"],
    "mutasi_stok": ["id_mutasi", "waktu", "jenis", "perubahan_kg", "perubahan_ekor", "saldo_kg", "saldo_ekor",
                    "id_referensi", "keterangan", "admin", "sumber_data"],
}


def periksa_aturan(tabel: dict, tanggal_akhir: date, jangkar: dict) -> list[str]:
    """Mengembalikan daftar pelanggaran aturan kamus data bagian 4 (kosong = lolos)."""
    salah: list[str] = []
    awal = tanggal_awal_rentang(tanggal_akhir)

    def cek(kondisi: bool, pesan: str):
        if not kondisi:
            salah.append(pesan)

    # Format umum dan label
    for nama, baris in tabel.items():
        for b in baris:
            cek(list(b) == KOLOM[nama], f"{nama}: urutan kolom tidak sesuai kamus")
            cek(b["sumber_data"] == SUMBER_DATA, f"{nama}: sumber_data bukan '{SUMBER_DATA}'")
    produk = tabel["produk_toko"]
    cek(len(produk) == 1, "produk_toko harus 1 baris")
    cek(produk[0]["tanggal_update"] == tanggal_akhir.isoformat(), "produk_toko: tanggal_update ≠ tanggal_akhir")
    cek(produk[0]["nomor_whatsapp"].startswith("62"), "produk_toko: nomor WhatsApp harus berawalan 62")

    panen, transaksi, mutasi = tabel["panen"], tabel["transaksi"], tabel["mutasi_stok"]
    for nama, kolom_id in (("panen", "id_panen"), ("transaksi", "id_transaksi"), ("mutasi_stok", "id_mutasi")):
        ids = [b[kolom_id] for b in tabel[nama]]
        cek(len(ids) == len(set(ids)), f"{nama}: id ganda")

    # Panen: format dan aturan 5
    panen_per_id = {}
    for p in panen:
        tgl = date.fromisoformat(p["tanggal_panen"])
        ekor, kg = int(p["jumlah_ekor"]), teks_ke_sen_kg(p["berat_kg"])
        cek(ekor >= 1 and kg >= 1, f"{p['id_panen']}: ekor ≥ 1 dan berat ≥ 0.01")
        cek(p["kolam"] in {f"Kolam Budidaya {k}" for k in range(1, JUMLAH_KOLAM + 1)}, f"{p['id_panen']}: nama kolam")
        panen_per_id[p["id_panen"]] = (tgl, ekor, kg)
    siklus = defaultdict(list)
    for p in panen:
        tgl = date.fromisoformat(p["tanggal_panen"])
        siklus[(p["kolam"], tgl.year)].append((tgl, int(p["jumlah_ekor"])))
    for (kolam, tahun), baris in siklus.items():
        tgl_list = sorted(t for t, _ in baris)
        cek(BARIS_PANEN_PER_SIKLUS[0] <= len(baris) <= BARIS_PANEN_PER_SIKLUS[1],
            f"Aturan 5: {kolam} {tahun} punya {len(baris)} baris panen (1-3)")
        cek((tgl_list[-1] - tgl_list[0]).days <= LAMA_SIKLUS_MAKS_HARI,
            f"Aturan 5: {kolam} {tahun} dipanen lebih dari satu siklus")
        cek(sum(e for _, e in baris) <= EKOR_PER_KOLAM, f"Aturan 5: {kolam} {tahun} lebih dari {EKOR_PER_KOLAM} ekor")
    for kolam in {k for k, _ in siklus}:
        mulai = sorted(min(t for t, _ in b) for (k, _), b in siklus.items() if k == kolam)
        for a, b in zip(mulai, mulai[1:]):
            cek((b - a).days >= JARAK_MIN_PANEN_HARI, f"Aturan 5: {kolam} jarak panen {a}→{b} < {JARAK_MIN_PANEN_HARI} hari")
    per_tahun = defaultdict(int)
    for p in panen:
        per_tahun[p["tanggal_panen"][:4]] += int(p["jumlah_ekor"])
    for tahun, total in per_tahun.items():
        cek(total <= KAPASITAS_EKOR_PER_TAHUN, f"Aturan 5: panen {tahun} = {total} ekor > {KAPASITAS_EKOR_PER_TAHUN}")

    # Transaksi: format, harga, berat, ukuran
    trx_per_id = {}
    for t in transaksi:
        kg, ekor, harga = teks_ke_sen_kg(t["berat_kg"]), int(t["jumlah_ekor"]), int(t["harga_per_kg_rp"])
        w = teks_ke_waktu(t["waktu_dicatat"])
        tgl = date.fromisoformat(t["tanggal_transaksi"])
        cek(w.date() == tgl, f"{t['id_transaksi']}: tanggal ≠ waktu_dicatat")
        cek(int(BERAT_KG[0] * 100) <= kg <= int(BERAT_KG[1] * 100), f"{t['id_transaksi']}: berat di luar 0,31-8 kg")
        cek(ekor >= 1, f"{t['id_transaksi']}: ekor < 1")
        rasio = ekor / kg * 100
        cek(UKURAN_EKOR_PER_KG[0] <= rasio <= UKURAN_EKOR_PER_KG[1],
            f"{t['id_transaksi']}: ukuran {rasio:.2f} ekor/kg di luar 2,5-6,7")
        cek(int(t["total_rp"]) == bulatkan(Decimal(kg) / 100 * harga), f"{t['id_transaksi']}: total_rp ≠ berat × harga")
        kunci = t["tanggal_transaksi"][:7]
        if kunci not in jangkar:
            salah.append(f"{t['id_transaksi']}: bulan {kunci} tidak punya jangkar harga")
        else:
            j = jangkar[kunci]
            cek(j * (1 + HARGA_DEVIASI[0]) <= harga <= j * (1 + HARGA_DEVIASI[1]),
                f"{t['id_transaksi']}: harga {harga} di luar −5%..+25% dari jangkar {j}")
        cek(t["metode_pengambilan"] in PROPORSI_METODE, f"{t['id_transaksi']}: metode tidak dikenal")
        cek(t["status"] in ("selesai", "dibatalkan"), f"{t['id_transaksi']}: status tidak dikenal")
        batal = t["status"] == "dibatalkan"
        cek(bool(t["alasan_pembatalan"]) == batal and bool(t["waktu_dibatalkan"]) == batal,
            f"{t['id_transaksi']}: alasan/waktu pembatalan tidak sesuai status")
        cek(t["nama_pembeli"] == "" or t["nama_pembeli"].startswith("Pembeli "), f"{t['id_transaksi']}: nama bukan fiktif")
        trx_per_id[t["id_transaksi"]] = (w, kg, ekor, batal, t["waktu_dibatalkan"])

    # Mutasi: tanda per jenis, aturan 1-4
    terjual, dibatalkan, masuk_per_panen = defaultdict(list), defaultdict(list), defaultdict(lambda: [0, 0])
    saldo_kg = saldo_ekor = 0
    waktu_sebelum = None
    for m in mutasi:
        w = teks_ke_waktu(m["waktu"])
        d_kg, d_ekor = teks_ke_sen_kg(m["perubahan_kg"]), int(m["perubahan_ekor"])
        cek(waktu_sebelum is None or w > waktu_sebelum, f"{m['id_mutasi']}: mutasi tidak urut waktu")
        waktu_sebelum = w
        saldo_kg += d_kg
        saldo_ekor += d_ekor
        cek(teks_ke_sen_kg(m["saldo_kg"]) == saldo_kg and int(m["saldo_ekor"]) == saldo_ekor,
            f"Aturan 4: {m['id_mutasi']} saldo ≠ saldo sebelumnya + perubahan")
        cek(saldo_kg >= 0 and saldo_ekor >= 0, f"Aturan 4: {m['id_mutasi']} saldo di bawah nol")
        cek(m["admin"] == ADMIN, f"{m['id_mutasi']}: admin bukan {ADMIN}")
        jenis = m["jenis"]
        if jenis == "masuk":
            cek(d_kg > 0 and d_ekor > 0, f"{m['id_mutasi']}: masuk harus positif")
            ref = m["id_referensi"]
            cek(ref in panen_per_id, f"Aturan 3: {m['id_mutasi']} tidak merujuk id_panen")
            if ref in panen_per_id:
                cek(w.date() >= panen_per_id[ref][0], f"Aturan 3: {m['id_mutasi']} sebelum tanggal panen")
                masuk_per_panen[ref][0] += d_ekor
                masuk_per_panen[ref][1] += d_kg
        elif jenis == "terjual":
            cek(d_kg < 0 and d_ekor < 0, f"{m['id_mutasi']}: terjual harus negatif")
            terjual[m["id_referensi"]].append((w, -d_kg, -d_ekor))
        elif jenis == "batal_transaksi":
            cek(d_kg > 0 and d_ekor > 0, f"{m['id_mutasi']}: batal_transaksi harus positif")
            dibatalkan[m["id_referensi"]].append((w, d_kg, d_ekor))
        elif jenis == "kematian":
            cek(d_ekor <= -1 and d_kg <= -1, f"{m['id_mutasi']}: kematian minimal 1 ekor dan 0,01 kg")
        elif jenis == "koreksi":
            cek(d_kg != 0 or d_ekor != 0, f"{m['id_mutasi']}: koreksi tidak boleh keduanya 0")
            cek(bool(m["keterangan"]), f"{m['id_mutasi']}: koreksi wajib berketerangan")
        else:
            salah.append(f"{m['id_mutasi']}: jenis mutasi tidak dikenal")
    for ref, (ekor, kg) in masuk_per_panen.items():
        cek(ekor <= panen_per_id[ref][1] and kg <= panen_per_id[ref][2], f"Aturan 3: masuk {ref} melebihi hasil panen")
    for id_trx, (w, kg, ekor, batal, w_batal) in trx_per_id.items():
        cek(terjual.get(id_trx) == [(w, kg, ekor)], f"Aturan 1: {id_trx} tidak punya tepat satu mutasi terjual yang sama")
        if batal:
            cek(dibatalkan.get(id_trx) == [(teks_ke_waktu(w_batal), kg, ekor)],
                f"Aturan 2: {id_trx} tidak punya tepat satu batal_transaksi yang sama")
        else:
            cek(id_trx not in dibatalkan, f"Aturan 2: {id_trx} selesai tetapi punya batal_transaksi")
    cek(not set(terjual) - set(trx_per_id), "Aturan 1: ada mutasi terjual tanpa transaksi")

    # Aturan 6: panen sebelum penjualan, kepadatan 30 hari bergulir
    if panen and transaksi:
        cek(min(p["tanggal_panen"] for p in panen) <= min(t["tanggal_transaksi"] for t in transaksi),
            "Aturan 6: ada penjualan sebelum panen pertama")
    tgl_trx = sorted(date.fromisoformat(t["tanggal_transaksi"]) for t in transaksi)
    ekor_harian = defaultdict(int)
    for t in transaksi:
        if t["status"] == "selesai":
            ekor_harian[date.fromisoformat(t["tanggal_transaksi"])] += int(t["jumlah_ekor"])
    for hari in rentang_tanggal(awal, tanggal_akhir):
        dari = hari - timedelta(days=29)
        n = bisect_right(tgl_trx, hari) - bisect_left(tgl_trx, dari)
        ekor = sum(ekor_harian.get(dari + timedelta(days=k), 0) for k in range(30))
        if n > MAKS_TRANSAKSI_30_HARI or ekor > MAKS_EKOR_30_HARI:
            salah.append(f"Aturan 6: 30 hari sampai {hari}: {n} transaksi, {ekor} ekor "
                         f"(batas {MAKS_TRANSAKSI_30_HARI} dan {MAKS_EKOR_30_HARI})")
            break

    # Aturan 8: semua tanggal di dalam rentang
    semua_tanggal = [date.fromisoformat(p["tanggal_panen"]) for p in panen]
    semua_tanggal += [teks_ke_waktu(m["waktu"]).date() for m in mutasi]
    semua_tanggal += [teks_ke_waktu(t["waktu_dibatalkan"]).date() for t in transaksi if t["waktu_dibatalkan"]]
    cek(all(awal <= d <= tanggal_akhir for d in semua_tanggal), f"Aturan 8: ada tanggal di luar {awal}..{tanggal_akhir}")

    # Parameter 4.7: Juli-November tanpa stok, saldo akhir
    saldo_harian, s = {}, (0, 0)
    per_hari = defaultdict(list)
    for m in mutasi:
        per_hari[teks_ke_waktu(m["waktu"]).date()].append((teks_ke_sen_kg(m["saldo_kg"]), int(m["saldo_ekor"])))
    for hari in rentang_tanggal(awal, tanggal_akhir):
        if hari in per_hari:
            s = per_hari[hari][-1]
        if 7 <= hari.month <= 11:
            cek(s == (0, 0) and not per_hari.get(hari), f"Parameter 4.7: ada stok atau mutasi pada {hari} (Juli-November)")
        saldo_harian[hari] = s
    akhir_kg, akhir_ekor = saldo_harian[tanggal_akhir]
    cek(SALDO_AKHIR_KG[0] * 100 <= akhir_kg <= SALDO_AKHIR_KG[1] * 100,
        f"Parameter 4.7: saldo akhir {kg_ke_teks(akhir_kg)} kg di luar {SALDO_AKHIR_KG[0]}-{SALDO_AKHIR_KG[1]} kg")
    return sorted(set(salah), key=salah.index)


# ---------------------------------------------------------------------------
# Tulis file
# ---------------------------------------------------------------------------
def tulis(tabel: dict, folder: Path, metadata: dict):
    folder.mkdir(parents=True, exist_ok=True)
    for nama, baris in tabel.items():
        with open(folder / f"{nama}.csv", "w", encoding="utf-8", newline="") as f:
            penulis = csv.DictWriter(f, fieldnames=KOLOM[nama], lineterminator="\n")
            penulis.writeheader()
            penulis.writerows(baris)
    with open(folder / "metadata.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
        f.write("\n")


def baca_argumen(argv=None):
    parser = argparse.ArgumentParser(description="Membuat data demo web sintetis (kamus data bagian 4).")
    parser.add_argument("--tanggal-akhir", required=True,
                        help=f"YYYY-MM-DD, 1 hari sebelum data dimuat atau dipakai demo "
                             f"({TANGGAL_AKHIR_MIN} sampai {TANGGAL_AKHIR_MAKS})")
    parser.add_argument("--seed", type=int, required=True, help="bilangan bulat; seed sama = file sama")
    parser.add_argument("--keluaran", default=str(KELUARAN_BAWAAN), help="folder output (bawaan data/sintetis/)")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    arg = baca_argumen(argv)
    try:
        tanggal_akhir = date.fromisoformat(arg.tanggal_akhir)
    except ValueError:
        print(f"GAGAL: --tanggal-akhir '{arg.tanggal_akhir}' bukan tanggal YYYY-MM-DD.", file=sys.stderr)
        return 2
    if not TANGGAL_AKHIR_MIN <= tanggal_akhir <= TANGGAL_AKHIR_MAKS:
        print(f"GAGAL: tanggal_akhir {tanggal_akhir} di luar rentang yang valid "
              f"{TANGGAL_AKHIR_MIN} sampai {TANGGAL_AKHIR_MAKS}.\n"
              f"- Sebelum {TANGGAL_AKHIR_MIN}: panen Kolam Budidaya 4-5 (awal Desember) belum sempat terjual "
              f"sampai saldo akhir ±{SALDO_AKHIR_KG[0]}-{SALDO_AKHIR_KG[1]} kg, dan Juli-November tanpa stok.\n"
              f"- Setelah {TANGGAL_AKHIR_MAKS}: Januari 2027 belum punya jangkar harga dan kalender hari raya 2027 "
              f"belum ada (kamus data 4.7 dan 4.8).", file=sys.stderr)
        return 2
    if arg.seed < 0:
        print("GAGAL: --seed harus bilangan bulat ≥ 0.", file=sys.stderr)
        return 2
    try:
        pembuat = PembuatData(tanggal_akhir, arg.seed)
        pembuat.buat()
        tabel = pembuat.tabel()
        salah = periksa_aturan(tabel, tanggal_akhir, pembuat.jangkar)
    except AturanDilanggar as e:
        print(f"GAGAL: {e}", file=sys.stderr)
        return 1
    if salah:
        print("GAGAL: data tidak memenuhi aturan kamus data bagian 4, CSV tidak ditulis:", file=sys.stderr)
        for s in salah[:20]:
            print(f"- {s}", file=sys.stderr)
        if len(salah) > 20:
            print(f"- ... dan {len(salah) - 20} pelanggaran lain", file=sys.stderr)
        return 1

    metadata = {
        "keterangan": "Data demo web sintetis (data contoh, bukan data asli UMKM). Format: docs/kamus_data.md bagian 4.",
        "sumber_data": SUMBER_DATA,
        "tanggal_akhir": tanggal_akhir.isoformat(),
        "tanggal_awal": pembuat.awal.isoformat(),
        "seed": arg.seed,
        "perintah": f"python src/buat_sintetis.py --tanggal-akhir {tanggal_akhir.isoformat()} --seed {arg.seed}",
        "jangkar_harga": "median buku (Feb 2026, Jun 2026), median FishInfo Kab. Jombang per bulan "
                         "(data/external/fishinfo_jombang_bulanan_ringkasan.csv), Des 2026 = 47500",
        "jumlah_baris": {nama: len(baris) for nama, baris in tabel.items()},
        "pemeriksaan": "semua aturan kamus data bagian 4.6 dan parameter 4.7 lolos sebelum file ditulis",
    }
    folder = Path(arg.keluaran)
    tulis(tabel, folder, metadata)
    print(f"Selesai: {folder} (rentang {pembuat.awal} sampai {tanggal_akhir}, seed {arg.seed})")
    for nama, n in metadata["jumlah_baris"].items():
        print(f"  {nama}.csv: {n} baris")
    return 0


if __name__ == "__main__":
    sys.exit(main())

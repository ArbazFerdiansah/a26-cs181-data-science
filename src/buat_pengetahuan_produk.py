"""
Membuat data pengetahuan produk untuk sistem RAG chatbot tim AI Engineer.

Satu baris = satu fakta. Kolom: id_info, topik, teks, nilai, satuan, jenis,
sumber_data, ref_sumber, tanggal_update.

Sumber (keputusan 5 Des 2026, chatbot harus sama dengan web demo):
- Nilai pengaturan web demo dari data/sintetis/produk_toko.csv dan saldo stok
  terakhir data/sintetis/mutasi_stok.csv -> sumber_data = "sintetis".
- Fakta dari jawaban UMKM (16 Nov, 27 Nov, dan 5 Des 2026) dan wawancara/use
  case -> sumber_data = "asli". Kolom cara pengambilan dan catatan harga
  dibaca dari data/processed/produk_bersih.csv.
- Status "habis" dan perkiraan tersedia kembali "2027-01" di produk_asli.csv
  TIDAK dimasukkan, karena bertentangan dengan stok data demo.
- Tidak ada angka ongkir maupun biaya membersihkan ikan, karena UMKM tidak
  menyebutkan besarannya.

jenis:
- "tetap"   = fakta usaha yang tidak berubah selama demo.
- "berubah" = nilai pengaturan atau saldo di web (harga, stok, dan pengaturan
              Produk & Toko). Saat demo, chatbot mengambil nilai terbaru dari
              API tim Full Stack; nilai di file ini hanya potret untuk
              pengembangan dan pengujian.

Cara menjalankan (dari root repo), setiap kali data demo dibuat ulang:
    python src/buat_pengetahuan_produk.py
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KOLOM = ["id_info", "topik", "teks", "nilai", "satuan", "jenis", "sumber_data", "ref_sumber", "tanggal_update"]

REF_16NOV = "jawaban UMKM melalui PIC tim, 16 Nov 2026"
REF_27NOV = "jawaban UMKM melalui PIC tim, 27 Nov 2026"
REF_5DES = "jawaban UMKM melalui PIC tim, 5 Des 2026"
REF_UC = "Interview dan Use Case UMKM (wawancara 23 Okt 2026)"
CARA = {"lokasi": "ambil langsung di lokasi", "cod": "COD (bayar di tempat)", "antar": "diantar ke rumah"}


def baca_satu(path: Path) -> dict:
    with path.open(encoding="utf-8", newline="") as f:
        baris = list(csv.DictReader(f))
    if len(baris) != 1:
        raise SystemExit(f"GAGAL: {path} harus berisi tepat 1 baris, ditemukan {len(baris)}.")
    return baris[0]


def rupiah(n: int) -> str:
    return f"Rp{n:,}".replace(",", ".")


def angka(x: float, desimal: int) -> str:
    return f"{x:.{desimal}f}".replace(".", ",")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Membuat pengetahuan_produk.csv untuk RAG chatbot tim AI Engineer.")
    ap.add_argument("--sintetis", default=str(ROOT / "data" / "sintetis"), help="folder data demo web")
    ap.add_argument("--produk-asli", default=str(ROOT / "data" / "processed" / "produk_bersih.csv"))
    ap.add_argument("--keluaran", default=str(ROOT / "data" / "sintetis" / "chatbot" / "pengetahuan_produk.csv"))
    args = ap.parse_args(argv)

    folder = Path(args.sintetis)
    toko = baca_satu(folder / "produk_toko.csv")
    asli = baca_satu(Path(args.produk_asli))
    with (folder / "mutasi_stok.csv").open(encoding="utf-8", newline="") as f:
        mutasi = list(csv.DictReader(f))
    if not mutasi:
        raise SystemExit("GAGAL: mutasi_stok.csv kosong.")
    if toko["sumber_data"] != "sintetis" or any(m["sumber_data"] != "sintetis" for m in mutasi):
        raise SystemExit("GAGAL: data demo harus berlabel sumber_data = sintetis.")
    if asli["sumber_data"] != "asli":
        raise SystemExit("GAGAL: produk_bersih.csv harus berlabel sumber_data = asli.")

    akhir = max(mutasi, key=lambda m: m["waktu"])
    tgl_stok = akhir["waktu"][:10]
    tgl_toko = toko["tanggal_update"]
    saldo_kg, saldo_ekor = float(akhir["saldo_kg"]), int(akhir["saldo_ekor"])
    harga = int(toko["harga_per_kg_rp"])
    rata = float(toko["rata_ikan_per_kg"])
    minimal = float(toko["minimal_pemesanan_kg"])
    cara = [c for c in asli["cara_pengambilan_tersedia"].split(";") if c]
    if any(c not in CARA for c in cara):
        raise SystemExit(f"GAGAL: nilai cara pengambilan tidak dikenal: {cara}")
    ref_demo = "data demo web (data/sintetis/produk_toko.csv), contoh, bukan data UMKM"

    fakta = [
        # --- fakta UMKM (asli) ---
        ("produk_dijual", "Mang Ujang hanya menjual ikan gurami konsumsi, dijual per kilogram.",
         "gurami konsumsi", "", "tetap", "asli", f"{REF_UC}; {REF_5DES}", "2026-12-05"),
        ("produk_tidak_dijual", "Mang Ujang tidak menjual bibit atau benih gurami.",
         "tidak menjual bibit", "", "tetap", "asli", REF_5DES, "2026-12-05"),
        ("produk_tidak_dijual", "Mang Ujang tidak menjual gurami olahan; yang dijual hanya ikan gurami konsumsi.",
         "tidak ada olahan", "", "tetap", "asli", REF_5DES, "2026-12-05"),
        ("pembersihan", "Ikan bisa dibersihkan. Biaya membersihkan tidak disebutkan; "
                        "tanyakan langsung ke pemilik lewat WhatsApp.",
         "bisa dibersihkan", "", "tetap", "asli", REF_5DES, "2026-12-05"),
        ("ukuran", f"Ukuran ikan yang biasa dijual sekitar {asli['ukuran_ekor_per_kg_min']}–"
                   f"{asli['ukuran_ekor_per_kg_max']} ekor per kilogram.",
         f"{asli['ukuran_ekor_per_kg_min']}-{asli['ukuran_ekor_per_kg_max']}", "ekor/kg", "tetap", "asli",
         REF_16NOV, "2026-11-16"),
        ("cara_pengambilan", "Pembeli bisa memilih " + ", ".join(CARA[c] for c in cara[:-1]) +
                             f", atau {CARA[cara[-1]]}.",
         ";".join(cara), "", "tetap", "asli", REF_16NOV, "2026-11-16"),
        ("biaya_cod_antar", "Pembelian dengan COD atau diantar ke rumah dikenakan biaya tambahan (ongkir). "
                            "Besarannya tidak disebutkan; dikonfirmasi pemilik lewat WhatsApp.",
         "ada biaya tambahan", "", "tetap", "asli", REF_16NOV, "2026-11-16"),
        ("harga_pasar", "Harga per kilogram mengikuti harga pasar gurami, jadi bisa berubah.",
         "mengikuti harga pasar", "", "tetap", "asli", REF_27NOV, "2026-11-27"),
        ("tawar_harga", "Harga bisa ditawar langsung dengan pemilik lewat WhatsApp.",
         "bisa ditawar", "", "tetap", "asli",
         f"{REF_UC}; transkrip wawancara 23 Okt 2026 menit 22:17, dikonfirmasi UMKM", "2026-10-23"),
        ("waktu_tersedia", "Ikan biasanya tersedia menjelang hari-hari istimewa seperti Tahun Baru dan hari raya.",
         asli["waktu_tersedia"], "", "tetap", "asli", REF_16NOV, "2026-11-16"),
        ("cara_pemesanan", "Pemesanan dan pertanyaan lebih lanjut dilayani pemilik lewat WhatsApp.",
         "WhatsApp", "", "tetap", "asli", REF_UC, "2026-10-23"),
        # --- nilai web demo (sintetis) ---
        ("nama_produk", f"Produk yang ditampilkan di web: {toko['nama_produk']} ({toko['deskripsi'].lower()}).",
         toko["nama_produk"], "", "berubah", "sintetis", ref_demo, tgl_toko),
        ("harga", f"Harga saat ini {rupiah(harga)} per kilogram.",
         str(harga), "Rp/kg", "berubah", "sintetis", ref_demo, tgl_toko),
        ("rata_ikan_per_kg", f"Rata-rata ikan yang sedang dijual sekitar {angka(rata, 1)} ekor per kilogram.",
         f"{rata:.1f}", "ekor/kg", "berubah", "sintetis", ref_demo, tgl_toko),
        ("stok", f"Stok siap jual saat ini {angka(saldo_kg, 2)} kg (sekitar {saldo_ekor} ekor)."
         if saldo_kg > 0 else "Stok siap jual saat ini habis; tanyakan jadwal stok berikutnya lewat WhatsApp.",
         f"{saldo_kg:.2f}", "kg", "berubah", "sintetis",
         "saldo terakhir data demo web (data/sintetis/mutasi_stok.csv), contoh, bukan data UMKM", tgl_stok),
        ("stok", f"Jumlah ikan di stok siap jual saat ini sekitar {saldo_ekor} ekor.",
         str(saldo_ekor), "ekor", "berubah", "sintetis",
         "saldo terakhir data demo web (data/sintetis/mutasi_stok.csv), contoh, bukan data UMKM", tgl_stok),
        ("minimal_pemesanan", f"Pemesanan minimal {angka(minimal, 2)} kg.",
         f"{minimal:.2f}", "kg", "berubah", "sintetis", ref_demo, tgl_toko),
        ("lokasi", f"Lokasi usaha: {toko['alamat']}.",
         toko["alamat"], "", "berubah", "sintetis", ref_demo + "; nilai sesuai informasi PIC tim", tgl_toko),
        ("kontak", f"Nomor WhatsApp: {toko['nomor_whatsapp']}.",
         toko["nomor_whatsapp"], "", "berubah", "sintetis", ref_demo + "; nomor contoh, bukan nomor PIC", tgl_toko),
        ("jam_operasional", f"Jam operasional: {toko['jam_operasional']}.",
         toko["jam_operasional"], "", "berubah", "sintetis", ref_demo + "; contoh, tidak pernah disebut UMKM", tgl_toko),
    ]

    keluaran = Path(args.keluaran)
    keluaran.parent.mkdir(parents=True, exist_ok=True)
    with keluaran.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(KOLOM)
        for i, b in enumerate(fakta, start=1):
            w.writerow([f"PI{i:03d}", *b])
    n_asli = sum(b[5] == "asli" for b in fakta)
    print(f"Selesai: {keluaran} ({len(fakta)} baris: {n_asli} asli, {len(fakta) - n_asli} sintetis). "
          f"Saldo stok per {tgl_stok}: {saldo_kg:.2f} kg, {saldo_ekor} ekor.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

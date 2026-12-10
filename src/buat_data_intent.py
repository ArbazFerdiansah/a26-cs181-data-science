"""
Membuat dataset teks intent (data sintetis) untuk model klasifikasi intent
chatbot tim AI Engineer.

Format disetujui tim AI Engineer (5 Des 2026); panduan label di
docs/panduan_label_intent.md.
- 4 intent: tanya_produk, pemesanan, keluhan, lain_lain
- Kolom: id_teks, teks, intent, id_kelompok, cara_buat, sumber_data, catatan
- 200 kalimat per intent: 160 latih, 40 uji (80/20)
- Pembagian per kelompok (kerangka kalimat): kerangka latih dan kerangka uji
  ditulis terpisah, jadi satu kerangka beserta semua variasinya hanya ada di
  satu bagian. Data uji = kalimat tulis manual (kalimat_uji_manual.csv,
  cara_buat = tulis_manual = ditulis sendiri oleh Arbaz) ditambah kalimat dari
  kerangka uji sampai 40 per intent.
- Teks diserahkan mentah (huruf kecil, singkatan, dan typo dibiarkan).
  Preprocessing teks dikerjakan tim AI Engineer.

Keterbatasan: UMKM tidak bisa memberikan contoh chat WhatsApp pelanggan karena
privasi pelanggan (jawaban UMKM 5 Des 2026). Topik pertanyaan mengikuti
jawaban UMKM dan wawancara, tetapi gaya bahasa pelanggan, isi keluhan, dan
jumlah yang sama per intent adalah asumsi. Semua baris berlabel
sumber_data = "sintetis" dan bukan chat asli pelanggan.

Pemeriksaan sebelum file ditulis (skrip berhenti dengan pesan jika gagal):
- isi kalimat_uji_manual.csv (kolom, label, cara_buat, sumber_data, ID unik)
- tidak ada teks uji yang sama dengan teks latih (setelah normalisasi ringan)
- tidak ada teks uji yang sangat mirip dengan teks latih
  (kemiripan trigram karakter >= AMBANG_MIRIP)
- tidak ada id_kelompok yang muncul di latih dan uji
- jumlah per intent: 160 latih, 40 uji

Cara menjalankan (dari root repo):
    python src/buat_data_intent.py --seed 2026

Seed yang sama dan kalimat_uji_manual.csv yang sama selalu menghasilkan file
yang sama.
"""
from __future__ import annotations

import argparse
import csv
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "data" / "sintetis" / "chatbot"

LABEL = ["tanya_produk", "pemesanan", "keluhan", "lain_lain"]
KODE = {"tanya_produk": "TP", "pemesanan": "PM", "keluhan": "KL", "lain_lain": "LL"}
KOLOM = ["id_teks", "teks", "intent", "id_kelompok", "cara_buat", "sumber_data", "catatan"]
N_LATIH = 160
N_UJI = 40
# Kemiripan trigram karakter (Jaccard, setelah normalisasi ringan) yang dianggap
# "sangat mirip". Dipilih dari sebaran pada seed 2026: variasi dari satu kerangka
# yang sama bermedian 0,61, sedangkan kalimat uji dari kerangka lain paling tinggi
# 0,48 terhadap kalimat latih mana pun.
AMBANG_MIRIP = 0.50
# Di dalam satu kerangka, variasi yang hanya beda huruf besar, tanda baca, atau
# satu typo (kemiripan >= AMBANG_KEMBAR) tidak dipakai, supaya tidak ada kalimat
# yang nyaris kembar di bagian yang sama.
AMBANG_KEMBAR = 0.85
# Satu isian kerangka yang sama (sebelum variasi gaya) paling banyak muncul
# MAKS_GAYA kali dalam satu bagian.
MAKS_GAYA = 2

# ---------------------------------------------------------------------------
# Isian kerangka kalimat. Nilai angka mengikuti pola buku (berat per transaksi
# paling sering 1 sampai < 2 kg, rentang 0,31-8 kg). Nama kecamatan di
# Kabupaten Jombang hanya contoh tempat COD/antar, bukan data pelanggan.
# ---------------------------------------------------------------------------
ISIAN = {
    "sp": ["mas", "kak", "pak", "bu", "min", "gan", "bos", "mas e", "lur", "", "", ""],
    "berat": ["1 kg", "1 kilo", "sekilo", "1,5 kg", "satu setengah kilo", "2 kg", "2 kilo",
              "2kg", "2,5 kg", "3 kg", "3 kilo", "4 kg", "5 kg", "5 kilo", "setengah kilo"],
    "ekor": ["4 ekor", "5 ekor", "6 ekor", "8 ekor", "10 ekor", "12 ekor", "15 ekor", "20 ekor"],
    "waktu": ["besok pagi", "besok", "nanti sore", "hari sabtu", "hari minggu", "lusa",
              "jumat siang", "pagi ini", "sore ini", "malam ini"],
    "waktu_lalu": ["kemarin", "tadi pagi", "kemarin sore", "minggu lalu", "tadi siang", "semalam"],
    "acara": ["bakar-bakaran", "acara keluarga", "syukuran", "arisan", "buka puasa bersama",
              "malam tahun baru", "lebaran", "tamu dari luar kota", "warung makan", "kenduri"],
    "tempat": ["Diwek", "Peterongan", "Jogoroto", "Mojoagung", "Sumobito", "Tembelang", "Ploso",
               "Mojowarno", "Gudo", "Perak", "Kesamben", "Jombang kota", "Bandar Kedungmulyo"],
    "ikan_lain": ["lele", "nila", "ikan mas", "bawal", "patin", "mujair"],
    "tak_jual": ["benih gurame", "gurame goreng", "gurame yang sudah dimasak", "pepes gurame",
                 "gurame bakar jadi", "bibit ikan"],
    "ukuran": ["yang besar", "yang sedang", "yang agak kecil", "yang 3 ekor sekilo",
               "yang 4 ekor sekilo", "ukuran jumbo"],
    # nama panggilan fiktif yang umum (bukan nama pelanggan asli)
    "nama": ["saya", "saya", "Budi", "Sari", "Rina", "Andi", "Dewi", "Joko", "Yuli", "Agus"],
    # isian untuk pesan di luar usaha (lain_lain)
    "barang": ["sepatu", "laptop bekas", "helm", "kipas angin", "beras", "pupuk", "motor bekas"],
    "acara_luar": ["ulang tahun", "pernikahan", "wisuda", "perpisahan sekolah"],
    "kota": ["Jakarta", "Surabaya", "Malang", "Kediri", "Mojokerto"],
}

# ---------------------------------------------------------------------------
# Kerangka kalimat: (teks, catatan). Kerangka LATIH dan UJI ditulis terpisah
# dengan susunan kata yang berbeda.
# ---------------------------------------------------------------------------
KERANGKA = {
    "tanya_produk": {
        "latih": [
            ("{sp} gurame nya masih ada?", ""),
            ("harga gurame sekilo berapa {sp}?", ""),
            ("sekilo isi berapa ekor {sp}?", ""),
            ("ukurannya kira-kira berapa ekor per kilo?", ""),
            ("stoknya sekarang tinggal berapa kilo {sp}?", ""),
            ("bisa COD ke {tempat} nggak {sp}?", "pertanyaan layanan, belum ada pesanan"),
            ("ongkir ke {tempat} berapa ya {sp}?", ""),
            ("bisa diantar sampai rumah? saya di {tempat}", "pertanyaan layanan, belum ada pesanan"),
            ("lokasinya di mana {sp}? mau ambil langsung", ""),
            ("minimal beli berapa kilo {sp}?", ""),
            ("kalau beli {berat} kira-kira dapat berapa ekor?", ""),
            ("{sp} ada {tak_jual} juga?", "produk tidak dijual tetap tanya_produk"),
            ("jual {ikan_lain} juga {sp}?", "produk tidak dijual tetap tanya_produk"),
            ("ikannya masih hidup {sp}?", ""),
            ("kapan ada gurame lagi {sp}? buat {acara}", ""),
            ("menjelang tahun baru ready gurame?", ""),
            ("buat {acara} ada gurame {ukuran}?", ""),
            ("bisa minta ikannya dibersihkan? ada biaya tambahan {sp}?",
             "pertanyaan layanan pembersihan; biaya tidak disebut UMKM"),
            ("harga per kilo sekarang naik ya {sp}?", ""),
            ("jam berapa bisa datang ke tempatnya?", ""),
            ("{sp} buka hari minggu?", ""),
            ("{sp} ini guramenya hasil kolam sendiri?", ""),
            ("nomor wa yang bisa dihubungi berapa {sp}?", ""),
            ("kalau COD bayarnya pas ikan sampai ya {sp}?", "pertanyaan layanan, belum ada pesanan"),
            ("ambil sendiri ke lokasi lebih murah daripada diantar?", ""),
            ("pas bulan puasa nanti ada stok gurame {sp}?", ""),
            ("harganya bisa ditawar nggak {sp}?", "kebijakan tawar tanpa jumlah = tanya_produk"),
            ("boleh nawar harga di sini {sp}?", "kebijakan tawar tanpa jumlah = tanya_produk"),
        ],
        "uji": [
            ("permisi, gurami konsumsi masih tersedia hari ini?", ""),
            ("{sp} kalau {berat} totalnya jadi berapa rupiah?", "hanya menghitung harga, belum memesan"),
            ("pengiriman ke daerah {tempat} dikenai biaya tambahan tidak?", ""),
            ("rata-rata berat satu ekornya berapa gram {sp}?", ""),
            ("selain gurami, tersedia {ikan_lain}?", "produk tidak dijual tetap tanya_produk"),
            ("infonya stok kosong ya {sp}? kira-kira kapan isi lagi", ""),
            ("boleh tahu alamat lengkap kolamnya?", ""),
            ("apa di sana menyediakan {tak_jual}?", "produk tidak dijual tetap tanya_produk"),
            ("{sp} ikan yang dijual itu masih segar dari kolam atau sudah dibekukan?", ""),
            ("apakah harga per kilonya masih bisa ditawar?", "kebijakan tawar tanpa jumlah = tanya_produk"),
            ("{sp} harga yang tertera itu sudah harga pas atau masih bisa kurang?", "kebijakan tawar tanpa jumlah = tanya_produk"),
        ],
    },
    "pemesanan": {
        "latih": [
            ("{sp} pesan {berat} ya, ambil {waktu}", ""),
            ("saya mau order gurame {berat} buat {acara}", ""),
            ("pesen {ekor} {sp}, diantar ke {tempat}", ""),
            ("jadi ambil {berat} ya, nanti COD di {tempat}", ""),
            ("tolong siapkan {berat}, {waktu} saya ambil ke lokasi", ""),
            ("mau beli {berat} sekalian dibersihkan ya {sp}", "pesanan dengan permintaan pembersihan"),
            ("cara pesannya gimana {sp}?", "menanyakan cara memesan = pemesanan"),
            ("kalau mau pesan lewat mana {sp}?", "menanyakan cara memesan = pemesanan"),
            ("aku booking {berat} buat {acara} ya, jangan dijual ke orang lain", ""),
            ("{sp} pesanan saya ganti jadi {berat} aja", "mengubah pesanan"),
            ("maaf {sp}, pesanan yang {waktu} dibatalkan dulu ya", "membatalkan pesanan"),
            ("pesanan atas nama {nama} sudah dicatat belum?", "nama panggilan fiktif"),
            ("kirim {berat} ke {tempat} {waktu} bisa? bayar di tempat", "ada rincian pesanan"),
            ("aku ambil {ekor} {ukuran} ya", ""),
            ("kalau ambil {berat} bisa dikurangi harganya {sp}?", "tawar harga untuk pembelian"),
            ("{sp} nego sedikit ya, saya ambil {berat} buat {acara}", "tawar harga untuk pembelian"),
            ("oke deal {berat}, kapan bisa dikirim?", ""),
            ("tambah {berat} lagi ya dari pesanan tadi", "mengubah pesanan"),
            ("{waktu} saya ke kolam ambil gurame {berat}", ""),
            ("pesan gurame dong {sp}, {berat} aja", ""),
            ("buat {acara} saya butuh {berat}, minta disiapkan", ""),
            ("aku mau beli, totalnya {berat} diantar ya", ""),
            ("bisa pesan sekarang buat diambil {waktu}?", ""),
            ("{sp} saya pesan lagi kayak kemarin ya, {berat}", ""),
            ("pesanan saya sudah dikirim belum {sp}?", "status pesanan dengan nada netral = pemesanan"),
            ("alamat kirimnya di {tempat}, nanti saya bayar pas sampai", ""),
        ],
        "uji": [
            ("assalamualaikum, saya mau memesan gurami {berat} untuk {acara}", ""),
            ("{sp} tolong dicatat ya, {ekor} untuk diambil {waktu}", ""),
            ("bagaimana prosedurnya kalau mau beli lewat chat ini?", "menanyakan cara memesan = pemesanan"),
            ("sudah fix ya {sp}, {berat} dikirim pakai COD", ""),
            ("boleh saya order {berat} untuk {waktu}? nanti saya jemput sendiri", ""),
            ("batalin aja ya {sp}, nggak jadi beli", "membatalkan pesanan"),
            ("harga {berat} bisa dipaskan sedikit nggak {sp}?", "tawar harga untuk pembelian"),
            ("titip pesanan gurami {berat}, antar ke rumah saya di {tempat}", ""),
            ("{sp} pesanan tadi apakah sudah diproses?", "status pesanan dengan nada netral = pemesanan"),
        ],
    },
    "keluhan": {
        "latih": [
            ("{sp} ikannya kok kecil-kecil, katanya sekilo 3 ekor", ""),
            ("gurame yang {waktu_lalu} datang sudah mati {sp}", ""),
            ("beratnya kurang {sp}, pesan {berat} pas ditimbang ulang nggak segitu", ""),
            ("kurirnya telat banget, sudah nunggu dari pagi", ""),
            ("ongkirnya kok beda sama yang dibilang tadi {sp}", ""),
            ("pesan saya dari {waktu_lalu} belum direspon {sp}", ""),
            ("ikannya bau {sp}, nggak segar", ""),
            ("pesanan saya salah, minta {berat} yang datang cuma setengahnya", ""),
            ("kok harganya beda sama yang di web {sp}?", "ketidaksesuaian harga yang sudah terjadi"),
            ("kecewa {sp}, ikannya loyo semua pas sampai", ""),
            ("sudah bayar tapi ikannya belum dikirim sampai sekarang", ""),
            ("{waktu_lalu} pesan {ekor} yang datang kurang 2", ""),
            ("ikannya pas dimasak dagingnya lembek {sp}", ""),
            ("sisiknya masih banyak padahal minta dibersihkan", ""),
            ("{sp} {waktu_lalu} ikannya kecil, tapi sekarang mau pesan lagi {berat}",
             "dua maksud: keluhan diutamakan"),
            ("katanya ready, pas saya datang ke lokasi ternyata habis", ""),
            ("ditunggu di titik COD nggak datang-datang {sp}", ""),
            ("ikan yang diantar {waktu_lalu} ada yang luka-luka", ""),
            ("kok dimahalin {sp}, teman saya beli lebih murah", ""),
            ("pelayanannya lambat banget, tolong diperbaiki", ""),
            ("saya komplain {sp}, ukuran ikannya nggak sesuai pesanan", ""),
            ("uang kembaliannya kurang {sp}", ""),
            ("pesanan {waktu_lalu} belum sampai juga, gimana ini", "status pesanan dengan nada kesal = keluhan"),
            ("ikannya pada mati di jalan {sp}, rugi saya", ""),
            ("timbangannya nggak pas, saya timbang di rumah selisih banyak", ""),
            ("masa nanya dari {waktu_lalu} nggak ada respon {sp}", ""),
        ],
        "uji": [
            ("mohon maaf {sp}, gurami yang saya terima tadi sudah tidak bergerak", ""),
            ("barang yang sampai tidak sesuai, saya pesan {ukuran} dikirim yang kecil", ""),
            ("kenapa pengantarannya molor lebih dari dua jam?", ""),
            ("{sp} saya merasa dirugikan, berat di nota beda dengan timbangan saya", ""),
            ("biaya antarnya ternyata lebih mahal dari kesepakatan awal", ""),
            ("sangat tidak puas, order dari {waktu_lalu} tidak ada kabar sama sekali", ""),
            ("insangnya sudah pucat {sp}, kayaknya ikan lama", ""),
            ("tolong ditanggapi, jumlah ikan pesanan saya tidak lengkap", ""),
            ("{sp} kurang profesional, janjinya diantar {waktu_lalu} tapi tidak datang", ""),
        ],
    },
    "lain_lain": {
        "latih": [
            ("makasih {sp}", ""),
            ("assalamualaikum {sp}", ""),
            ("halo {sp}", ""),
            ("oke {sp}, siap", ""),
            ("ikannya mantap {sp}, anak-anak suka", "pujian, tidak ada pertanyaan atau pesanan"),
            ("cara bikin bumbu bakar ikan yang enak gimana ya", "di luar usaha"),
            ("{sp} tahu tempat servis AC yang buka minggu?", "di luar usaha"),
            ("cuaca di jombang hari ini hujan nggak?", "di luar usaha"),
            ("cara budidaya gurame biar cepat besar gimana {sp}?", "topik gurami tetapi bukan tentang produk"),
            ("bisa bantu kerjain tugas matematika?", "di luar usaha"),
            ("{sp} ada lowongan kerja?", "di luar usaha"),
            ("sip, nanti saya kabari lagi", ""),
            ("asdfghjkl", "teks acak"),
            ("123456", "angka saja"),
            ("wkwkwk", ""),
            ("selamat malam {sp}", ""),
            ("hp bagus harga 2 jutaan apa ya", "di luar usaha"),
            ("jadwal kereta ke surabaya jam berapa?", "di luar usaha"),
            ("minta rekomendasi tempat makan di jombang", "di luar usaha"),
            ("ini yang balas bot ya {sp}?", ""),
            ("semoga laris terus {sp}", ""),
            ("nanti dulu deh, saya tanya istri dulu", "menunda, tidak ada pertanyaan atau pesanan"),
            ("cara masak pindang bandeng gimana?", "di luar usaha"),
            ("skor bola semalam berapa?", "di luar usaha"),
            ("ok 👍", ""),
            ("maaf salah kirim {sp}", ""),
        ],
        "uji": [
            ("terima kasih banyak atas infonya", ""),
            ("permisi, mau tanya rute ke alun-alun lewat mana ya?", "di luar usaha"),
            ("kalau ganti oli motor biasanya tiap berapa kilometer?", "di luar usaha"),
            ("resep ayam goreng kremes dong", "di luar usaha"),
            ("qwerty zxcv", "teks acak"),
            ("selamat siang semuanya", ""),
            ("gurame paling enak diolah jadi apa sih?", "topik gurami tetapi bukan tentang usaha"),
            ("kamu manusia atau robot?", ""),
            ("{sp} sehat selalu ya, sukses usahanya", ""),
            ("{sp} boleh minta tolong carikan {barang} yang murah?", "di luar usaha"),
            ("kamu bisa bikinin pantun buat {acara_luar}?", "di luar usaha"),
            ("perjalanan dari sini ke {kota} kira-kira berapa jam {sp}?", "di luar usaha"),
            ("info toko {barang} yang bagus di {kota} dong", "di luar usaha"),
        ],
    },
}

# ---------------------------------------------------------------------------
# Variasi gaya chat (asumsi): huruf kecil, singkatan, partikel, tanda baca,
# dan typo ringan. Variasi diterapkan di dalam satu kerangka, jadi tidak
# memindahkan kalimat ke kelompok lain.
# ---------------------------------------------------------------------------
SINGKATAN = {
    "yang": ["yg"], "berapa": ["brp", "brapa"], "gimana": ["gmn", "gmana"], "nggak": ["gak", "ga", "gk", "ngga"],
    "tidak": ["gak", "tdk"], "saya": ["sy", "aku"], "sudah": ["udah", "udh", "dah"], "bisa": ["bs", "isa"],
    "kalau": ["kalo", "klo"], "belum": ["blm"], "sekarang": ["skrg"], "banget": ["bgt"], "tolong": ["tlg"],
    "terima kasih": ["trims", "makasih"], "makasih": ["mksh", "makasi"], "dong": ["donk"], "aja": ["ae"],
    "ya": ["yaa"], "mau": ["mo"], "pesan": ["pesen"], "kirim": ["krm"],
}
# Partikel di akhir kalimat dipilih menurut intent dan jenis kalimat, supaya
# tidak terdengar ditempel: "sih" hanya untuk pertanyaan tentang produk dan
# keluhan bernada tanya ("kok ... sih?"), dan hanya jika ada kata tanya; "nggih" (sopan, Jawa) untuk
# pertanyaan dan pesanan; "nih" untuk keluhan berupa pernyataan; lain_lain
# (salam, terima kasih, di luar usaha, teks acak) tanpa partikel tambahan.
PARTIKEL = {
    ("tanya_produk", True): ["", "", "", " ya", " nggih", " sih"],
    ("tanya_produk", False): ["", "", "", " ya", " nggih"],
    ("pemesanan", True): ["", "", "", " ya", " nggih"],
    ("pemesanan", False): ["", "", "", " ya", " nggih"],
    ("keluhan", True): ["", "", "", " sih"],
    ("keluhan", False): ["", "", "", " nih"],
    ("lain_lain", True): [""],
    ("lain_lain", False): [""],
}
# "sih" hanya dipakai jika kalimat memuat kata tanya atau nada heran.
KATA_TANYA_SIH = {"berapa", "brp", "brapa", "gimana", "gmn", "gmana", "bagaimana", "kapan",
                  "mana", "kenapa", "kok", "masa", "kira"}
KATA_PARTIKEL = {"ya", "yaa", "e", "dong", "donk", "sih", "nggih", "nih", "aja", "ae"}


def isi_kerangka(teks: str, rng: random.Random) -> str:
    def ganti(m: re.Match) -> str:
        return rng.choice(ISIAN[m.group(1)])
    hasil = re.sub(r"\{(\w+)\}", ganti, teks)
    hasil = re.sub(r"\s+", " ", hasil).strip()
    hasil = re.sub(r"\s+([?,.!])", r"\1", hasil)
    hasil = re.sub(r"^[,\s]+", "", hasil)
    return hasil


def typo(kata: str, rng: random.Random) -> str:
    if len(kata) < 5 or not kata.isalpha():
        return kata
    i = rng.randrange(1, len(kata) - 2)
    return kata[:i] + kata[i + 1] + kata[i] + kata[i + 2:]


def beri_gaya(teks: str, intent: str, rng: random.Random) -> str:
    s = teks
    # singkatan
    if rng.random() < 0.5:
        for asli, pilihan in SINGKATAN.items():
            if rng.random() < 0.5:
                s = re.sub(rf"\b{re.escape(asli)}\b", lambda m: rng.choice(pilihan), s)
    # partikel di akhir (sebelum tanda tanya)
    nada_tanya = s.endswith("?") or (intent == "keluhan" and re.search(r"\b(kok|masa)\b", s.lower()) is not None)
    p = rng.choice(PARTIKEL[(intent, nada_tanya)])
    kata = set(re.findall(r"[a-z]+", s.lower()))
    if p == " sih" and not (kata & KATA_TANYA_SIH):
        p = ""
    kata_akhir = re.sub(r"[?.!]+$", "", s).split(" ")[-1].lower()
    if (p and len(s.split(" ")) >= 3 and kata_akhir not in ISIAN["sp"]
            and not (kata & KATA_PARTIKEL)):
        if s.endswith("?"):
            s = s[:-1].rstrip() + p + "?"
        else:
            s = s + p
    # tanda baca
    r = rng.random()
    if r < 0.25:
        s = s.rstrip("?.!")
    elif r < 0.35 and s.endswith("?"):
        s = s + "?"
    # typo ringan pada satu kata
    if rng.random() < 0.2:
        kata = s.split(" ")
        j = rng.randrange(len(kata))
        kata[j] = typo(kata[j], rng)
        s = " ".join(kata)
    # huruf
    r = rng.random()
    if r < 0.55:
        s = s.lower()
    elif r < 0.9:
        s = s[:1].upper() + s[1:]
    return s


def normalisasi(teks: str) -> str:
    """Normalisasi ringan HANYA untuk pengecekan duplikat/kemiripan."""
    s = teks.lower()
    s = re.sub(r"[^0-9a-z]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def trigram(teks: str) -> set[str]:
    s = f" {normalisasi(teks)} "
    return {s[i:i + 3] for i in range(len(s) - 2)} if len(s) >= 3 else {s}


def kemiripan(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def buat_bagian(intent: str, bagian: str, target: int, rng: random.Random, terpakai: set[str]) -> list[dict]:
    kerangka = KERANGKA[intent][bagian]
    huruf = "L" if bagian == "latih" else "U"
    baris, habis = [], set()
    tri_kelompok: dict[int, list[set[str]]] = {}
    hitung_isian: dict[str, int] = {}
    k = 0
    while len(baris) < target:
        if len(habis) == len(kerangka):
            raise SystemExit(f"GAGAL: kerangka {bagian} untuk {intent} tidak cukup untuk {target} kalimat unik.")
        idx = k % len(kerangka)
        k += 1
        if idx in habis:
            continue
        teks_kerangka, catatan = kerangka[idx]
        for _ in range(60):
            isian = isi_kerangka(teks_kerangka, rng)
            if hitung_isian.get(isian, 0) >= MAKS_GAYA:
                continue
            teks = beri_gaya(isian, intent, rng)
            kunci = normalisasi(teks)
            tri = trigram(teks)
            kembar = any(kemiripan(tri, t) >= AMBANG_KEMBAR for t in tri_kelompok.get(idx, []))
            if kunci and kunci not in terpakai and not kembar:
                tri_kelompok.setdefault(idx, []).append(tri)
                hitung_isian[isian] = hitung_isian.get(isian, 0) + 1
                terpakai.add(kunci)
                baris.append({"teks": teks, "intent": intent,
                              "id_kelompok": f"{KODE[intent]}-{huruf}{idx + 1:02d}",
                              "cara_buat": "templat", "sumber_data": "sintetis", "catatan": catatan})
                break
        else:
            habis.add(idx)
    return baris


def baca_manual(path: Path) -> list[dict]:
    if not path.exists():
        raise SystemExit(f"GAGAL: {path} tidak ditemukan.")
    with path.open(encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        if r.fieldnames != KOLOM:
            raise SystemExit(f"GAGAL: kolom {path.name} harus {KOLOM}, ditemukan {r.fieldnames}.")
        baris = [{k: (v or "").strip() for k, v in row.items()} for row in r]
    galat, ids = [], set()
    for i, b in enumerate(baris, start=2):
        if not b["id_teks"]:
            galat.append(f"baris {i}: id_teks kosong")
        elif b["id_teks"] in ids:
            galat.append(f"baris {i}: id_teks {b['id_teks']} dobel")
        ids.add(b["id_teks"])
        if not b["teks"]:
            galat.append(f"baris {i}: teks kosong")
        if b["intent"] not in LABEL:
            galat.append(f"baris {i}: intent '{b['intent']}' bukan salah satu dari {LABEL}")
        if b["cara_buat"] != "tulis_manual":
            galat.append(f"baris {i}: cara_buat harus tulis_manual")
        if b["sumber_data"] != "sintetis":
            galat.append(f"baris {i}: sumber_data harus sintetis")
        if not b["id_kelompok"]:
            b["id_kelompok"] = b["id_teks"]
    for intent in LABEL:
        n = sum(b["intent"] == intent for b in baris)
        if n > N_UJI:
            galat.append(f"{intent}: {n} kalimat manual, maksimal {N_UJI}")
    if galat:
        raise SystemExit("GAGAL: kalimat_uji_manual.csv tidak valid:\n- " + "\n- ".join(galat))
    return baris


def cek_kebocoran(uji: list[dict], latih: list[dict]) -> list[str]:
    tri_latih = [(b, trigram(b["teks"])) for b in latih]
    norm_latih = {normalisasi(b["teks"]): b for b in latih}
    galat = []
    for u in uji:
        n = normalisasi(u["teks"])
        if n in norm_latih:
            galat.append(f"[{u.get('id_asal', u['id_kelompok'])}] SAMA dengan teks latih: \"{u['teks']}\"")
            continue
        tu = trigram(u["teks"])
        skor, terdekat = max(((kemiripan(tu, t), b) for b, t in tri_latih), key=lambda x: x[0])
        if skor >= AMBANG_MIRIP:
            galat.append(f"[{u.get('id_asal', u['id_kelompok'])}] SANGAT MIRIP ({skor:.2f}) dengan teks latih "
                         f"\"{terdekat['teks']}\": \"{u['teks']}\"")
    return galat


def tulis(path: Path, baris: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=KOLOM)
        w.writeheader()
        for b in baris:
            w.writerow({k: b[k] for k in KOLOM})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Membuat dataset intent sintetis untuk tim AI Engineer.")
    ap.add_argument("--seed", type=int, required=True, help="bilangan bulat; seed sama = file sama")
    ap.add_argument("--folder", default=str(FOLDER), help="folder input/output (bawaan data/sintetis/chatbot/)")
    args = ap.parse_args(argv)
    folder = Path(args.folder)
    rng = random.Random(args.seed)

    manual = baca_manual(folder / "kalimat_uji_manual.csv")
    for b in manual:
        b["id_asal"] = b["id_teks"]

    # 1. data latih dari kerangka latih
    terpakai: set[str] = set()
    latih = []
    for intent in LABEL:
        latih += buat_bagian(intent, "latih", N_LATIH, rng, terpakai)

    # 2. kalimat manual tidak boleh sama atau sangat mirip dengan data latih
    galat = cek_kebocoran(manual, latih)
    norm_manual = [normalisasi(b["teks"]) for b in manual]
    dobel = {n for n in norm_manual if norm_manual.count(n) > 1}
    galat += [f"[{b['id_teks']}] kalimat manual dobel: \"{b['teks']}\"" for b in manual
              if normalisasi(b["teks"]) in dobel]
    if galat:
        print("GAGAL: kalimat uji manual harus diubah (tidak ada file yang ditulis):", file=sys.stderr)
        print("- " + "\n- ".join(galat), file=sys.stderr)
        return 1
    terpakai |= set(norm_manual)

    # 3. data uji = manual + kerangka uji sampai 40 per intent
    uji = []
    for intent in LABEL:
        m = [b for b in manual if b["intent"] == intent]
        uji += m
        uji += buat_bagian(intent, "uji", N_UJI - len(m), rng, terpakai)

    # 4. pemeriksaan sebelum menulis
    galat = cek_kebocoran([u for u in uji if u["cara_buat"] == "templat"], latih)
    kel_latih = {b["id_kelompok"] for b in latih}
    galat += [f"id_kelompok {k} ada di latih dan uji" for k in {u["id_kelompok"] for u in uji} & kel_latih]
    for intent in LABEL:
        nl = sum(b["intent"] == intent for b in latih)
        nu = sum(b["intent"] == intent for b in uji)
        if (nl, nu) != (N_LATIH, N_UJI):
            galat.append(f"{intent}: {nl} latih / {nu} uji, seharusnya {N_LATIH} / {N_UJI}")
    if galat:
        print("GAGAL: pemeriksaan data uji (tidak ada file yang ditulis):", file=sys.stderr)
        print("- " + "\n- ".join(galat), file=sys.stderr)
        return 1

    # 5. urutan acak (seed), ID final, tulis
    rng.shuffle(latih)
    rng.shuffle(uji)
    for i, b in enumerate(latih + uji, start=1):
        b["id_teks"] = f"IT{i:04d}"
    folder.mkdir(parents=True, exist_ok=True)
    tulis(folder / "intent_latih.csv", latih)
    tulis(folder / "intent_uji.csv", uji)

    print(f"Selesai (seed {args.seed}). Semua baris sumber_data = sintetis.")
    print(f"{'intent':<14}{'latih':>7}{'uji':>6}{'uji manual':>12}")
    for intent in LABEL:
        print(f"{intent:<14}{sum(b['intent'] == intent for b in latih):>7}"
              f"{sum(b['intent'] == intent for b in uji):>6}"
              f"{sum(b['intent'] == intent for b in manual):>12}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

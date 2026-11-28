# Analisis Data Inventaris dan Penjualan – Gurami Konsumsi Mang Ujang

Repositori jalur **Data Science** Capstone Project Asah 2026, tim **A26-CS181**.

> Status: draf. Bagian bertanda *(akan dilengkapi)* diisi seiring pengerjaan.

## 1. Masalah dan Peran Data

### Masalah UMKM
Gurami Konsumsi Mang Ujang adalah usaha budidaya ikan gurami konsumsi di Kabupaten Jombang, Jawa Timur. Ikan dijual per kg, dengan pembeli yang datang ke lokasi atau dikirim (COD). Setiap transaksi dicatat **manual di buku**: jumlah ekor, berat (kg), dan uang masuk.

Berdasarkan wawancara dengan UMKM, pencatatan manual ini menimbulkan beberapa masalah:
- **Rawan salah catat dan rawan hilang.** Catatan buku bisa rusak atau hilang, dan menghitung ulang totalnya memakan waktu.
- **Stok dan penjualan sulit dipantau.** Pemilik sulit mengetahui jumlah dan berat ikan yang tersedia, serta perkembangan penjualan dari waktu ke waktu.
- **Keputusan usaha belum didukung data.** Penjualan hanya ramai di waktu tertentu, misalnya menjelang hari raya, tetapi polanya belum pernah dirangkum.

### Peran data dalam solusi
Tim Data Science mengubah catatan buku menjadi data yang terstruktur dan dapat dianalisis:
1. **Mengumpulkan dan membersihkan data** dari catatan buku UMKM, dilengkapi data sintetis berlabel untuk data yang tidak dicatat UMKM (panen dan stok).
2. **Menganalisis inventaris dan penjualan**, termasuk rekapitulasi transaksi, pendapatan, harga per kg, dan perbandingan antarperiode, untuk menjawab pertanyaan bisnis.
3. **Menyediakan data** berupa dataset bersih dan hasil analisis untuk dashboard yang dikembangkan tim Full Stack, serta data produk untuk chatbot yang dikembangkan tim AI Engineer.
4. **Menyajikan temuan** dalam bahasa yang mudah dipahami pemilik UMKM sebagai bahan pertimbangan, misalnya dalam menyiapkan stok menjelang periode ramai.

### Keterbatasan data
- Data asli hanya tersedia untuk **dua periode**: Februari 2026 dan Juni 2026.
- Buku **tidak mencantumkan tanggal per transaksi**, sehingga analisis dilakukan per periode (bulan).
- UMKM **tidak mencatat panen dan stok**, sehingga analisis inventaris memakai **data sintetis berlabel**. Cara pembuatannya dijelaskan di bagian Sumber Data.

## 2. Pertanyaan Bisnis
Disetujui tim (25 Nov 2026), direvisi 28 Nov 2026 sesuai jawaban UMKM 27 Nov, Project Plan, dan Use Case. Rincian 5W1H dan pemeriksaan SMART ada di [`docs/pertanyaan_bisnis.md`](docs/pertanyaan_bisnis.md).

1. **P1 – Penjualan dan rekapitulasi:** Berapa jumlah transaksi, total ikan terjual (ekor dan kg), dan total uang masuk pada Februari 2026 dan Juni 2026, serta rata-ratanya per transaksi?
2. **P2 – Harga:** Berapa rata-rata, median, dan rentang harga per kg di setiap periode, berapa transaksi yang harganya jauh dari harga umum (median) periodenya, dan bagaimana posisinya terhadap harga pasar gurami di Jawa Timur?
3. **P3 – Perbandingan antarperiode:** Bagaimana perubahan jumlah transaksi, ekor, kg, uang masuk, dan harga per kg dari Februari 2026 (awal Ramadan, ±1 bulan sebelum Idul Fitri) ke Juni 2026?
4. **P4 – Pola pembelian:** Berapa berat pembelian per transaksi yang paling sering, dan berapa ukuran ikan terjual (ekor per kg) di setiap periode dibandingkan ukuran yang disebutkan UMKM (3–4 ekor/kg)?
5. **P5 – Inventaris (stok siap jual):** Bagaimana stok siap jual di kolam penjualan (ekor dan kg) berubah akibat transaksi penjualan Februari dan Juni 2026, dari ikan masuk hasil panen sampai stok habis setelah Juni? *(simulasi dengan data sintetis berlabel)*
6. **P6 – Kualitas pencatatan:** Seberapa lengkap dan akurat pencatatan penjualan di buku: berapa transaksi yang datanya tidak lengkap, berapa selisih subtotal tulisan pemilik dengan jumlah sebenarnya, dan informasi apa yang tidak tercatat?

P1–P4 dan P6 dijawab dengan data asli. P5 adalah simulasi dengan data sintetis berlabel.

## 3. Sumber Data
| Dataset | Sumber | Label |
|---|---|---|
| `penjualan_asli.csv` | Catatan buku penjualan UMKM (Februari dan Juni 2026), diketik ulang dan dicek dua orang | asli |
| `produk_asli.csv` | Jawaban tertulis UMKM (16 November 2026) | asli |
| Data panen dan stok (`data/sintetis/`) | Dibuat tim DS setelah analisis data asli (P1–P4 dan P6), berdasarkan pola data asli, jawaban UMKM (27 Nov 2026: 5 kolam budidaya panen bergiliran, stok = kolam penjualan), dan acuan budidaya gurami. Dipakai untuk simulasi stok siap jual (P5). Skrip `src/buat_sintetis.py` sedang ditulis ulang | sintetis |

Data sintetis (disebut data dummy di checklist dan playbook) dibuat berdasarkan pola data asli, jawaban UMKM, dan acuan budidaya gurami, diberi label sumber_data = sintetis.

Struktur kolom tiap dataset ada di [`docs/kamus_data.md`](docs/kamus_data.md). Proses dan keputusan pengumpulan data ada di [`docs/catatan_gathering.md`](docs/catatan_gathering.md).

Data hasil ketik ulang (`data/raw/`) disertakan di repositori karena UMKM menyatakan bersedia memberikan data dan tidak ada kendala terkait privasi data (ketentuan penggunaan data pada dokumen Interview dan Use Case UMKM). Data ini tidak memuat identitas pelanggan. Foto catatan buku **tidak diunggah**; foto disimpan di Google Drive tim.

## 4. Langkah Data Wrangling
*(akan dilengkapi: gathering, assessing, cleaning)*

## 5. Hasil Analisis
*(akan dilengkapi)*

## 6. Cara Menjalankan
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python src/gathering.py          # menyusun dataset asli dari data mentah
# python src/buat_sintetis.py   # data sintetis panen dan stok (skrip sedang ditulis ulang)
jupyter notebook "notebooks/Capstone Project Asah 2026.ipynb"
```

## 7. Hasil Pengujian
*(akan dilengkapi)*

## 8. Struktur Folder
```
data/raw/        data mentah hasil ketik ulang dan dataset asli
data/sintetis/   data sintetis berlabel
data/processed/  dataset bersih dan hasil analisis untuk FS/AE
data/external/   data pembanding dari sumber publik
docs/            kamus data, catatan gathering, pertanyaan bisnis
notebooks/       notebook analisis
src/             skrip gathering, pembuatan data sintetis, dan cleaning
tests/           unit test
```

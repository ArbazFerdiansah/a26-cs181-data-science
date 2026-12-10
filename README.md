# Analisis Data Inventaris dan Penjualan – Gurami Konsumsi Mang Ujang

Repositori jalur **Data Science** Capstone Project Asah 2026, tim **A26-CS181**.

## 1. Masalah dan Peran Data

### Masalah UMKM
Gurami Konsumsi Mang Ujang adalah usaha budidaya ikan gurami konsumsi di Kabupaten Jombang, Jawa Timur (lokasi menurut informasi PIC tim). Ikan dijual per kg. Pembeli bisa mengambil langsung di lokasi, memakai COD, atau minta diantar; COD dan antar dikenai biaya tambahan. Setiap transaksi dicatat **manual di buku**: jumlah ekor, berat (kg), dan uang masuk.

Berdasarkan wawancara dengan UMKM, pencatatan manual ini menimbulkan beberapa masalah:
- **Rawan salah catat dan rawan hilang.** Catatan buku bisa rusak atau hilang, dan menghitung ulang totalnya memakan waktu.
- **Stok dan penjualan sulit dipantau.** Pemilik sulit mengetahui jumlah dan berat ikan yang tersedia, serta perkembangan penjualan dari waktu ke waktu.
- **Keputusan usaha belum didukung data.** Penjualan hanya ramai di waktu tertentu, misalnya menjelang hari raya, tetapi polanya belum pernah dirangkum.

### Peran data dalam solusi
Tim Data Science mengubah catatan buku menjadi data yang terstruktur dan dapat dianalisis:
1. **Mengumpulkan dan membersihkan data** dari catatan buku UMKM. Buku diketik ulang menjadi data digital lebih dulu, sehingga analisis memakai data sampel historis yang sudah digital, sesuai batasan Use Case.
2. **Menganalisis inventaris dan penjualan**, termasuk rekapitulasi transaksi, pendapatan, harga per kg, dan perbandingan antarperiode, untuk menjawab pertanyaan bisnis.
3. **Menyediakan data** untuk tim lain: dataset bersih dan file indikator hasil analisis untuk dashboard tim Full Stack, format data demo web (data sintetis berlabel) yang diikuti web tim Full Stack, serta dataset intent dan data pengetahuan produk (sumber RAG) untuk chatbot tim AI Engineer.
4. **Menyajikan temuan** dalam bahasa yang mudah dipahami pemilik UMKM sebagai bahan pertimbangan, misalnya dalam menyiapkan stok menjelang periode ramai.

### Keterbatasan data
- Data asli hanya tersedia untuk **dua periode**: Februari 2026 dan Juni 2026.
- Buku **tidak mencantumkan tanggal per transaksi**, sehingga analisis dilakukan per periode (bulan).
- UMKM **tidak mencatat panen dan stok**, sehingga stok tersedia tidak bisa dihitung dari data asli; stok yang keluar dihitung dari transaksi asli. Level stok hanya digambarkan dengan **data sintetis berlabel** sebagai ilustrasi.
- Tidak ada model machine learning di repositori ini. Model klasifikasi intent chatbot dikerjakan tim AI Engineer, sehingga tautan model tidak diperlukan di sini.

## 2. Pertanyaan Bisnis
Disetujui tim (25 Nov 2026), direvisi 28 Nov 2026 sesuai jawaban UMKM 27 Nov, Project Plan, dan Use Case. Rincian 5W1H dan pemeriksaan SMART ada di [`docs/pertanyaan_bisnis.md`](docs/pertanyaan_bisnis.md).

1. **P1 – Penjualan dan rekapitulasi:** Berapa jumlah transaksi, total ikan terjual (ekor dan kg), dan total uang masuk pada Februari 2026 dan Juni 2026, serta rata-ratanya per transaksi?
2. **P2 – Harga:** Berapa rata-rata, median, dan rentang harga per kg di setiap periode, berapa transaksi yang harganya jauh dari harga umum (median) periodenya, dan bagaimana posisinya terhadap harga pasar gurami di Jawa Timur?
3. **P3 – Perbandingan antarperiode:** Bagaimana perubahan jumlah transaksi, ekor, kg, uang masuk, dan harga per kg dari Februari 2026 (awal Ramadan, ±1 bulan sebelum Idul Fitri) ke Juni 2026?
4. **P4 – Pola pembelian:** Berapa berat pembelian per transaksi yang paling sering, dan berapa ukuran ikan terjual (ekor per kg) di setiap periode dibandingkan ukuran yang disebutkan UMKM (3–4 ekor/kg)?
5. **P5 – Inventaris (stok siap jual):** Berapa stok yang keluar dari kolam penjualan (ekor dan kg) akibat transaksi di setiap periode, dan setelah transaksi ke berapa stok tercatat habis pada Juni 2026? *(Level stok sebelum terjual digambarkan dengan data sintetis berlabel sebagai ilustrasi)*
6. **P6 – Kualitas pencatatan:** Seberapa lengkap dan akurat pencatatan penjualan di buku: berapa transaksi yang datanya tidak lengkap, berapa selisih subtotal tulisan pemilik dengan jumlah sebenarnya, dan informasi apa yang tidak tercatat?

P1–P6 dijawab dengan data asli. Data sintetis berlabel hanya dipakai sebagai ilustrasi level stok di P5.

## 3. Sumber Data
| Dataset | Sumber | Label |
|---|---|---|
| `data/raw/buku_ketik_ulang.csv` | Catatan buku penjualan UMKM (Februari dan Juni 2026), diketik ulang sesuai tulisan di buku dan dicek dua orang. Data mentah, tidak diubah lagi | asli |
| `data/raw/penjualan_asli.csv` | Disusun dari `buku_ketik_ulang.csv` dengan `src/gathering.py` sesuai kamus data | asli |
| `data/raw/produk_asli.csv` | Jawaban tertulis UMKM (16 dan 27 November 2026), keadaan per 27 Nov 2026 | asli |
| `data/processed/penjualan_bersih.csv`, `produk_bersih.csv` | Hasil cleaning di notebook | asli |
| `data/processed/indikator_analisis.csv` | Indikator per periode dari data asli hasil cleaning, untuk dashboard tim Full Stack | asli |
| Data demo web (`data/sintetis/`: `produk_toko`, `panen`, `transaksi`, `mutasi_stok`) | Data contoh 3 tahun untuk web demo, dibuat tim DS mengikuti pola data asli, jawaban UMKM (27 Nov 2026: 5 kolam budidaya panen bergiliran, stok = kolam penjualan), kalender hari raya, harga pasar FishInfo Kab. Jombang per bulan, dan acuan budidaya gurami. Format dan parameternya di `docs/kamus_data.md` bagian 4. Dibuat dengan `src/buat_sintetis.py` (cara menjalankan dan jadwal menjalankan ulang di bagian 6) dan diperiksa di notebook bagian **Pemeriksaan Data Demo Web (Data Contoh Sintetis)** | sintetis |
| Data chatbot (`data/sintetis/chatbot/`: `intent_latih`, `intent_uji`, `kalimat_uji_manual`) | Kalimat pesan pelanggan berlabel intent untuk model klasifikasi intent tim AI Engineer. Kalimat templat dibuat dari kerangka kalimat dengan `src/buat_data_intent.py`; 60 kalimat uji (`cara_buat = tulis_manual`) ditulis sendiri oleh Arbaz. UMKM tidak bisa memberikan contoh chat WhatsApp karena privasi pelanggan, jadi gaya bahasa pelanggan adalah asumsi. Format di `docs/kamus_data.md` bagian 9, panduan label di `docs/panduan_label_intent.md` | sintetis |
| `data/sintetis/chatbot/pengetahuan_produk.csv` | Fakta produk untuk RAG chatbot: fakta dari UMKM (wawancara, use case, jawaban UMKM) dan nilai data demo web (harga, stok, pengaturan toko). Dibuat dengan `src/buat_pengetahuan_produk.py` | per baris: asli (fakta UMKM) atau sintetis (nilai data demo) |
| `data/external/fishinfo_harga_gurami_*.csv` | Harga gurami eceran [FishInfo Jatim](https://fishinfojatim.net/dashboard/dashharga) (DKP Provinsi Jawa Timur), Februari dan Juni 2026, diakses 28 Nov 2026, pembanding untuk P2. Disimpan terpisah, tidak digabung dengan data UMKM | eksternal |
| `data/external/fishinfo_jombang_bulanan_*.csv` | Harga gurami eceran FishInfo Jatim, Kab. Jombang per bulan, Januari 2024–November 2026, diakses 5 Des 2026. Jangkar harga data demo web, tidak dipakai di analisis | eksternal |

Data sintetis (disebut data dummy di checklist dan playbook) dibuat berdasarkan pola data asli, jawaban UMKM, dan acuan budidaya gurami, diberi label sumber_data = sintetis.

**Keterbatasan data pembanding dan data sintetis.**
- Harga FishInfo adalah harga eceran pasar, sedangkan harga UMKM adalah harga jual pembudidaya yang bisa termasuk biaya COD/ongkir. Perbandingannya hanya untuk melihat arah harga, bukan menilai harga UMKM benar atau salah. Kabupaten Jombang hanya punya 4 angka per bulan, jadi median harus dibaca bersama rentangnya (`docs/catatan_gathering.md` bagian 9). Data FishInfo per bulan 2024–2026 juga hanya 3–6 angka per bulan dan kebanyakan bulat (40.000 atau 45.000).
- Angka per bulan di data demo web adalah **contoh, bukan catatan asli**. Rentangnya 3 tahun, dan tahun sebelum 2026 sama sekali tidak punya catatan UMKM: pola panennya diulang dari jawaban UMKM dan harganya mengikuti FishInfo Kab. Jombang. Februari dan Juni 2026 di data demo berbeda dengan buku, dan Desember di data demo berisi panen meskipun menurut UMKM stok 2026 baru ada lagi tahun baru 2027. Angka data demo tidak boleh dibandingkan atau ditampilkan sebagai angka yang sama dengan hasil analisis.

Struktur kolom tiap dataset ada di [`docs/kamus_data.md`](docs/kamus_data.md). Proses dan keputusan pengumpulan data ada di [`docs/catatan_gathering.md`](docs/catatan_gathering.md).

Data hasil ketik ulang (`data/raw/`) disertakan di repositori karena UMKM menyatakan bersedia memberikan data dan tidak ada kendala terkait privasi data (ketentuan penggunaan data pada dokumen Interview dan Use Case UMKM). Data ini tidak memuat identitas pelanggan. Foto catatan buku **tidak diunggah**; foto disimpan di Google Drive tim.

**Arsip dan rencana penghapusan.** Arsip sumber, yaitu foto catatan buku dan spreadsheet ketik ulang (Google Sheets), disimpan di Google Drive tim dan tidak diunggah ke repositori. Rencana penghapusan salinan data (foto, Google Sheets, dan `data/raw/` di repositori, termasuk catatan bahwa file yang pernah di-commit tetap ada di riwayat git) **masih menunggu kesepakatan tim dan UMKM**.

## 4. Langkah Data Wrangling
Semua langkah ada di notebook bagian **Data Wrangling**.

1. **Gathering:** buku penjualan diketik ulang (`data/raw/buku_ketik_ulang.csv`), dicek anggota DS lain, lalu disusun dengan `src/gathering.py` menjadi `penjualan_asli.csv` dan `produk_asli.csv`. Harga pembanding FishInfo Jatim disimpan terpisah di `data/external/`.
2. **Assessing:** memeriksa missing value, duplikat, invalid value, kecocokan dengan total berjalan dan subtotal di buku, konsistensi satuan, outlier (IQR per periode), identitas pelanggan, serta sumber, kredibilitas, dan potensi bias data.
3. **Cleaning:** tidak ada transaksi yang dihapus dan tidak ada nilai kosong yang diisi. Tipe data disesuaikan dengan kamus, `harga_per_kg_rp` dihitung dari uang masuk ÷ berat, dan transaksi tidak lengkap, harga dan berat di luar IQR, serta tulisan "habis" ditandai dengan kolom tambahan. Aturan untuk input tidak valid (baris duplikat persis, berat negatif atau berupa teks, periode salah format) juga disiapkan: baris ditandai dan dijelaskan, tidak dihapus, dan tidak dipakai di perhitungan. Di data asli tidak ada. Hasilnya disimpan di `data/processed/penjualan_bersih.csv` dan `data/processed/produk_bersih.csv`.
4. **Pemeriksaan ketepatan dan data untuk tim lain** (notebook bagian **Pemeriksaan Ketepatan dan Data untuk Tim Lain**): perhitungan pembanding terpisah untuk bulan uji Juni 2026, file indikator untuk tim Full Stack, dan pengecek kolom berdasarkan kamus data.
5. **Pemeriksaan data demo web** (notebook bagian **Pemeriksaan Data Demo Web (Data Contoh Sintetis)**): bagian terpisah yang hanya membaca `data/sintetis/`. Isinya validasi aturan antar tabel (`docs/kamus_data.md` bagian 4.6), uji stok akhir satu minggu yang dihitung terpisah dari kolom saldo, cek label `sumber_data` di semua file, dan ilustrasi level stok P5 berlabel "data contoh" yang tidak masuk `indikator_analisis.csv`. Jika folder `data/sintetis/` kosong, bagian ini dilewati dengan pesan.
6. **Pemeriksaan data chatbot** (notebook bagian **Pemeriksaan Data Chatbot (Data Sintetis untuk Tim AI Engineer)**): bagian terpisah yang hanya membaca `data/sintetis/chatbot/`. Isinya pengecek kolom, jumlah kalimat per intent di data latih dan uji, pemeriksaan kebocoran data latih ke data uji (teks sama, `id_kelompok` sama, dan kalimat sangat mirip), dan pemeriksaan label. Data latih dan uji dibagi per kelompok kerangka kalimat, bukan acak per baris (alasan di notebook).

## 5. Hasil Analisis
Rincian, grafik, dan rekomendasi ada di notebook bagian **Visualization & Explanatory Analysis** dan **Conclusion**. Semua jawaban memakai data asli buku UMKM.

| No | Jawaban singkat |
|---|---|
| P1 | 72 transaksi, 677 ekor, ±149,8 kg, Rp7.042.000 (Februari 30 transaksi, Rp3.115.000; Juni 42 transaksi, Rp3.927.000). Ekor dan kg hanya dari transaksi yang nilainya tercatat: 2 transaksi Februari tanpa ekor dan berat, 8 transaksi Juni tanpa berat |
| P2 | Median harga Februari Rp40.000/kg (sama dengan harga eceran pasar Jombang), Juni Rp45.464/kg (masih di dalam rentang harga eceran pasar Jombang Rp45.000–55.000, hanya 4 data mingguan) |
| P3 | Juni dibanding Februari: transaksi +40%, uang masuk +26%, harga per kg tertimbang +13,6%, berat tercatat +4,7%, jumlah ekor −2,6%; kenaikan uang masuk paling sejalan dengan kenaikan harga (perbandingan dua periode, bukan tren) |
| P4 | Pembelian paling sering 1 sampai di bawah 2 kg (40% transaksi); ukuran ikan Juni sesuai 3–4 ekor/kg, Februari lebih kecil (±4,8 ekor/kg) |
| P5 | Stok keluar Februari 343 ekor (73,185 kg), Juni 334 ekor (76,62 kg); stok tercatat habis setelah transaksi Juni ke-42 (PJ072) |
| P6 | 13,9% transaksi tidak lengkap; uang masuk akurat, tetapi subtotal ekor tulisan pemilik selisih sampai 10 ekor (kumulatif Juni selisih bersih 8 ekor dari dua kesalahan) |

**Rekomendasi untuk UMKM** (rincian dan dasarnya di notebook bagian **Conclusion**):
1. Tampilkan transaksi yang umum (median) di samping total di dasbor penjualan (P1).
2. Catat setiap transaksi secara lengkap: jumlah ekor, berat, harga per kg, cara pengambilan, dan ongkir terpisah (P2, P6).
3. Catat tanggal setiap transaksi agar penjualan bisa dibandingkan per musim (P3).
4. Sediakan pilihan cepat 1 kg dan 2 kg saat memesan (P4).
5. Sampaikan ukuran ikan sesuai stok yang sedang dijual (P4).
6. Catat stok masuk ke kolam penjualan dan stok habis secara jelas (P5).
7. Biarkan aplikasi yang menghitung subtotal dan total (P6).

## 6. Cara Menjalankan
Diuji dengan Python 3.13 dan versi pustaka di `requirements.txt`.

**Di laptop**
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python src/gathering.py          # menyusun dataset asli dari data mentah
python src/buat_sintetis.py --tanggal-akhir 2026-12-23 --seed 2026   # data demo web sintetis 3 tahun ke data/sintetis/
python src/buat_pengetahuan_produk.py   # sumber RAG chatbot, setiap kali data demo dibuat ulang
python src/buat_data_intent.py --seed 2026   # dataset intent chatbot ke data/sintetis/chatbot/
jupyter notebook "notebooks/Capstone Project Asah 2026.ipynb"
```
Notebook membaca data dari `../data/`, jadi buka notebook dari folder `notebooks/` (perintah di atas sudah melakukannya).

**Data demo web.** `--tanggal-akhir` diisi 1 hari sebelum data dimuat ke web atau dipakai demo (rentang yang valid 15–31 Desember 2026; di luar itu generator berhenti dengan pesan). Seed dan tanggal yang sama selalu menghasilkan file yang sama. Generator memeriksa semua aturan di `docs/kamus_data.md` bagian 4.6 sebelum menulis CSV, lalu mencatat seed dan tanggal di `data/sintetis/metadata.json`. Folder output bisa diganti dengan `--keluaran <folder>`.

**Jadwal menjalankan ulang generator.** Generator dijalankan ulang dua kali dengan seed yang sama (2026): (1) sebelum pengumpulan 20 Desember 2026, dengan `--tanggal-akhir` = sehari sebelum data dimuat; (2) sebelum demo ke UMKM 24–31 Desember 2026 (Playbook, "Demo dan Final Survey UMKM"), juga dengan `--tanggal-akhir` = sehari sebelum data dimuat untuk demo. Karena `--tanggal-akhir` paling awal 15 Desember 2026, data paling cepat dimuat 16 Desember 2026. Setelah setiap run, jalankan juga `python src/buat_pengetahuan_produk.py` (supaya harga dan stok di chatbot sama dengan web demo), lalu jalankan ulang notebook untuk memeriksa hasilnya.

**Data chatbot.** `src/buat_data_intent.py` membaca `data/sintetis/chatbot/kalimat_uji_manual.csv` dan berhenti tanpa menulis file jika ada kalimat uji manual yang sama atau sangat mirip dengan data latih, lalu menampilkan kalimat latih yang paling mirip. Seed dan file kalimat manual yang sama selalu menghasilkan file yang sama.

**Notebook.** Jalankan semua sel dari atas: hasil cleaning dan file indikator disimpan ulang ke `data/processed/`.

**Di Google Colab, cara cadangan dari repositori** (tanpa akses Google Drive tim)
1. Buka notebook di Colab (File → Upload notebook).
2. Salin repositori ke `/content/a26-cs181-data-science`, misalnya dengan `!git clone <url-repositori> /content/a26-cs181-data-science` jika punya akses, atau unggah ZIP repositori lalu jalankan `!unzip -q <nama-file>.zip -d /content` dan pastikan nama foldernya `a26-cs181-data-science`.
3. Jalankan semua sel. Notebook otomatis memakai `/content/a26-cs181-data-science/data/` jika folder itu ada.

**Di Google Colab, cara tim** (Google Drive tim)
Notebook me-mount Google Drive dan membaca folder `MyDrive/Data Capstone Gurami Konsumsi Mang Ujang/` yang berisi:
```
raw/         buku_ketik_ulang.csv, penjualan_asli.csv, produk_asli.csv
external/    fishinfo_harga_gurami_raw.csv, fishinfo_harga_gurami_ringkasan.csv,
             fishinfo_jombang_bulanan_raw.csv, fishinfo_jombang_bulanan_ringkasan.csv
processed/   hasil cleaning dan file indikator (dibuat ulang oleh notebook)
sintetis/    data demo web, hasil src/buat_sintetis.py (label sintetis)
sintetis/chatbot/   dataset intent dan pengetahuan produk untuk chatbot
```

## 7. Cara Memakai Dataset (untuk tim Full Stack dan AI Engineer)
| File | Untuk | Cara pakai |
|---|---|---|
| `data/processed/indikator_analisis.csv` | Full Stack (dashboard analisis) | Satu baris per periode dari data asli. Tampilkan apa adanya. Jangan dicampur atau dibandingkan dengan data demo web. Tempat tampilnya di web masih menunggu kesepakatan dengan tim Full Stack |
| `data/processed/penjualan_bersih.csv` | Full Stack, analisis lanjutan | 72 transaksi asli hasil cleaning. Untuk total dan harga, abaikan baris `duplikat = True` (di data asli 0 baris). Sel kosong berarti tidak tercatat di buku, bukan nol |
| `data/processed/produk_bersih.csv` | Analisis, bahan `pengetahuan_produk.csv` | Informasi produk dari UMKM, keadaan per 27 Nov 2026 (`status_ketersediaan`, `tersedia_kembali` adalah perkiraan pemilik). Chatbot memakai `pengetahuan_produk.csv`, bukan file ini langsung |
| `data/sintetis/*.csv` | Full Stack (data demo web) | Format di `docs/kamus_data.md` bagian 4, dimuat langsung ke database. Semua baris berlabel `sumber_data = sintetis`; web perlu menampilkan penanda "data contoh". Angkanya contoh, tidak boleh dibandingkan dengan hasil analisis. Seed dan `tanggal_akhir` tercatat di `data/sintetis/metadata.json` |
| `data/sintetis/chatbot/intent_latih.csv`, `intent_uji.csv` | AI Engineer (model klasifikasi intent) | 160 kalimat latih dan 40 kalimat uji per intent, teks mentah (preprocessing dikerjakan tim AI Engineer). Jangan memindahkan kalimat antar file, karena pembagiannya per kelompok kerangka. Semua kalimat sintetis |
| `data/sintetis/chatbot/pengetahuan_produk.csv` | AI Engineer (sumber RAG) | Satu baris satu fakta. Nilai berjenis `berubah` (harga, stok, pengaturan) diambil dari API tim Full Stack saat demo; nilai di file hanya potret. Tidak ada angka ongkir atau biaya membersihkan, jadi chatbot tidak boleh mengarangnya |
| `data/external/*.csv` | Pembanding P2 | Data publik, tidak digabung dengan data UMKM |

Contoh memuat data dengan pandas:
```python
import pandas as pd

indikator = pd.read_csv("data/processed/indikator_analisis.csv", dtype={"periode": str})
penjualan = pd.read_csv("data/processed/penjualan_bersih.csv", dtype={"periode": str})
penjualan = penjualan[~penjualan["duplikat"]]          # baris yang dihitung
asli = penjualan[penjualan["sumber_data"] == "asli"]    # label sumber data
```
Arti setiap kolom, tipe, dan satuan ada di [`docs/kamus_data.md`](docs/kamus_data.md). Sebelum memuat file, nama dan tipe kolomnya bisa diperiksa dengan fungsi `cek_kolom` di notebook (bagian Pemeriksaan Ketepatan dan Data untuk Tim Lain): file dengan kolom hilang atau tipe salah akan terdeteksi.

## 8. Hasil Pengujian
Semua test dijalankan dengan `unittest` di notebook: **63 test, semuanya lulus** (25 test fungsi cleaning, 12 test pemeriksaan ketepatan, pengecek kolom, dan indikator, 9 test data demo web, serta 17 test data chatbot). Jika `data/sintetis/` atau `data/sintetis/chatbot/` kosong, test data demo web atau data chatbot dilewati dengan pesan.

| No | Pengujian (rencana pengujian Project Plan) | Status | Lokasi bukti |
|---|---|---|---|
| 1 | Fungsi cleaning: berat kosong, berat negatif, berat berupa teks, format waktu salah, baris duplikat | Lulus. Karena buku tidak mencatat tanggal, yang diuji adalah **periode** salah format (`Feb-2026`). Semua input tidak valid ditandai dan dijelaskan di `catatan_cleaning`, tidak dihapus, dan tidak dipakai di perhitungan harga; baris duplikat juga tidak dihitung di total | Notebook, Cleaning Data → Test |
| 2 | Deteksi outlier: berat 500 kg dan harga Rp500.000/kg | Lulus. Keduanya terdeteksi sebagai outlier dan tetap ada di data | Notebook, Cleaning Data → Test |
| 3 | Analisis inventaris: stok akhir satu minggu uji | Lulus. Data asli tidak mencatat tanggal dan stok masuk, jadi di data asli yang dicocokkan adalah **stok keluar** Juni 2026 (334 ekor, 76,62 kg). Stok akhir satu minggu uji dihitung terpisah pada data mutasi stok sintetis (data contoh): untuk seed 2026 dan `tanggal_akhir` 23 Des 2026, minggu uji 14–20 Des 2026 menghasilkan 31,86 kg dan 115 ekor, sama dengan saldo tercatat, dan semua minggu lain juga sama. Selisih yang sengaja dibuat terdeteksi | Notebook, Pemeriksaan Ketepatan dan Pemeriksaan Data Demo Web |
| 4 | Penjualan dan rekapitulasi: jumlah transaksi, pendapatan, harga rata-rata per kg untuk satu bulan uji, dihitung terpisah | Lulus untuk Juni 2026: 42 transaksi, Rp3.927.000, ±Rp46.802/kg, sama dengan hasil analisis. Harga = uang dari transaksi yang beratnya tercatat ÷ total beratnya (alasan di notebook) | Notebook, Pemeriksaan Ketepatan |
| 5 | Data hasil analisis untuk FS: angka di dashboard sama dengan notebook, termasuk data tanpa transaksi | Sebagian. File indikator sama dengan P1–P4, dan data tanpa transaksi tidak menimbulkan error. Pencocokan dengan dashboard menunggu tim Full Stack | Notebook, Pemeriksaan Ketepatan |
| 6 | Dataset untuk FS dan AE: dimuat sesuai kamus data, termasuk file dengan kolom hilang | Sebagian. Semua file sesuai kamus (nama dan tipe kolom), termasuk empat file data chatbot, dan file dengan kolom hilang atau tipe salah terdeteksi. Pemuatan oleh tim Full Stack dan AI Engineer belum dikonfirmasi | Notebook, Pemeriksaan Ketepatan dan Pemeriksaan Data Chatbot |
| 7 | Pembagian data latih dan uji untuk AE | Lulus. Dataset intent (`data/sintetis/chatbot/`, seed 2026): 160 latih dan 40 uji per intent (80/20), 60 kalimat uji ditulis sendiri oleh Arbaz. Pembagian per kelompok kerangka kalimat, bukan acak per baris. Pemeriksaan terpisah dari generator: 0 teks uji sama dengan teks latih, 0 `id_kelompok` di kedua bagian, 0 kalimat sangat mirip (kemiripan tertinggi 0,49, ambang 0,50), dan teks yang sengaja disalin, kelompok yang sama, serta kalimat yang hanya ditambah satu kata terdeteksi. Penerimaan file oleh AI Engineer belum dikonfirmasi | Notebook, Pemeriksaan Data Chatbot |
| 8 | Label data sintetis di semua file | Lulus. Data asli dan hasil cleaning berlabel `asli` (`buku_ketik_ulang.csv` tanpa kolom label, berlabel asli per file), semua file di `data/sintetis/` termasuk `metadata.json` dan dataset intent berlabel `sintetis`, `pengetahuan_produk.csv` berlabel per baris (11 fakta `asli` dari UMKM, 9 nilai data demo `sintetis`), data eksternal disimpan terpisah, dan `indikator_analisis.csv` hanya berisi data asli. Label yang salah terdeteksi | Notebook, Pemeriksaan Ketepatan, Pemeriksaan Data Demo Web, dan Pemeriksaan Data Chatbot |
| 9 | Kelengkapan jawaban pertanyaan bisnis | Lihat tabel di bawah | Notebook, Visualization & Explanatory Analysis |

| Pertanyaan | Jawaban | Grafik | Penjelasan makna |
|---|---|---|---|
| P1 | ada | ada | ada |
| P2 | ada | ada | ada |
| P3 | ada | ada | ada |
| P4 | ada | ada | ada |
| P5 | ada (stok keluar dan titik habis) | ada | ada; ilustrasi level stok dari data contoh sintetis di notebook bagian Pemeriksaan Data Demo Web |
| P6 | ada | ada | ada |

## 9. Struktur Folder
```
data/raw/        data mentah hasil ketik ulang dan dataset asli
data/processed/  dataset bersih dan file indikator untuk tim lain
data/sintetis/   data demo web sintetis berlabel (hasil src/buat_sintetis.py)
data/sintetis/chatbot/   dataset intent dan pengetahuan produk untuk chatbot
data/external/   data pembanding dari sumber publik
docs/            kamus data, catatan gathering, pertanyaan bisnis, panduan label intent
notebooks/       notebook analisis
src/             skrip gathering, pembuatan data demo web, dan data chatbot
```

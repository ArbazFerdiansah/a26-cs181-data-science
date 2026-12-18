# Analisis Data Inventaris dan Penjualan – Gurami Konsumsi Mang Ujang

Repositori jalur **Data Science** Capstone Project Asah 2026, tim **A26-CS181**.

Isi utama: analisis buku penjualan UMKM (data asli, bagian 1–5), data untuk tim Full Stack dan AI Engineer (bagian 7), serta dashboard Streamlit dan model prediksi permintaan (bagian 10–11). Dashboard: https://dasbor-gurami-mang-ujang.streamlit.app/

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
5. **Dashboard dan model prediksi permintaan:** dasbor Streamlit untuk pemilik (hasil analisis buku, pemantauan stok dan penjualan, perkiraan kebutuhan stok) dan model Random Forest yang memperkirakan penjualan 7–28 hari ke depan pada data contoh (bagian 10).

### Keterbatasan data
- Data asli hanya tersedia untuk **dua periode**: Februari 2026 dan Juni 2026.
- Buku **tidak mencantumkan tanggal per transaksi**, sehingga analisis dilakukan per periode (bulan).
- UMKM **tidak mencatat panen dan stok**, sehingga stok tersedia tidak bisa dihitung dari data asli; stok yang keluar dihitung dari transaksi asli. Level stok hanya digambarkan dengan **data sintetis berlabel** sebagai ilustrasi.
- Model prediksi permintaan dilatih dan diuji pada **data contoh sintetis**, karena data asli tidak bertanggal per transaksi. Hasil ujinya menunjukkan model bekerja pada data contoh, bukan akurasi pada penjualan nyata UMKM (bagian 10). Model klasifikasi intent chatbot dikerjakan tim AI Engineer di repositori mereka.

## 2. Pertanyaan Bisnis
Disetujui tim dan disesuaikan dengan jawaban UMKM, Project Plan, dan Use Case. Rincian 5W1H dan pemeriksaan SMART ada di [`docs/pertanyaan_bisnis.md`](docs/pertanyaan_bisnis.md).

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
| Data demo web (`data/sintetis/`: `produk_toko`, `panen`, `transaksi`, `mutasi_stok`) | Data contoh 3 tahun untuk web demo, dibuat tim DS mengikuti pola data asli, jawaban UMKM (27 Nov 2026: 5 kolam budidaya panen bergiliran, stok = kolam penjualan), kalender hari raya, harga pasar FishInfo Kab. Jombang per bulan, dan acuan budidaya gurami. Format dan parameternya di `docs/kamus_data.md` bagian 4. Dibuat dengan `src/buat_sintetis.py` (cara menjalankan dan status data final di bagian 6) dan diperiksa di notebook bagian **Pemeriksaan Data Demo Web (Data Contoh Sintetis)** | sintetis |
| Data chatbot (`data/sintetis/chatbot/`: `intent_latih`, `intent_uji`, `kalimat_uji_manual`) | Kalimat pesan pelanggan berlabel intent untuk model klasifikasi intent tim AI Engineer. Kalimat templat dibuat dari kerangka kalimat dengan `src/buat_data_intent.py`; 60 kalimat uji ditulis manual oleh tim DS, bukan dari templat (`cara_buat = tulis_manual`). UMKM tidak bisa memberikan contoh chat WhatsApp karena privasi pelanggan, jadi gaya bahasa pelanggan adalah asumsi. Format di `docs/kamus_data.md` bagian 9, panduan label di `docs/panduan_label_intent.md` | sintetis |
| `data/sintetis/chatbot/pengetahuan_produk.csv` | Fakta produk untuk RAG chatbot: fakta dari UMKM (wawancara, use case, jawaban UMKM) dan nilai data demo web (harga, stok, pengaturan toko). Dibuat dengan `src/buat_pengetahuan_produk.py` | per baris: asli (fakta UMKM) atau sintetis (nilai data demo) |
| `data/external/fishinfo_harga_gurami_*.csv` | Harga gurami eceran [FishInfo Jatim](https://fishinfojatim.net/dashboard/dashharga) (DKP Provinsi Jawa Timur), Februari dan Juni 2026, diakses 28 Nov 2026, pembanding untuk P2. Disimpan terpisah, tidak digabung dengan data UMKM | eksternal |
| `models/model_permintaan_ikan.joblib`, `models/dashboard/` | Model prediksi permintaan dan file keluarannya, hasil `notebooks/Capstone Project Asah 2026 Model Prediksi.ipynb` dari data demo web. Dibaca dasbor. Isi tiap file di [`models/README.md`](models/README.md) | sintetis (hasil model) |
| `data/external/fishinfo_jombang_bulanan_*.csv` | Harga gurami eceran FishInfo Jatim, Kab. Jombang per bulan, Januari 2024–November 2026, diakses 5 Des 2026. Jangkar harga data demo web, tidak dipakai di analisis | eksternal |

Data sintetis (disebut data dummy di checklist dan playbook) dibuat berdasarkan pola data asli, jawaban UMKM, dan acuan budidaya gurami, diberi label sumber_data = sintetis.

**Keterbatasan data pembanding dan data sintetis.**
- Harga FishInfo adalah harga eceran pasar, sedangkan harga UMKM adalah harga jual pembudidaya yang bisa termasuk biaya COD/ongkir. Perbandingannya hanya untuk melihat arah harga, bukan menilai harga UMKM benar atau salah. Kabupaten Jombang hanya punya 4 angka per bulan, jadi median harus dibaca bersama rentangnya (`docs/catatan_gathering.md` bagian 8). Data FishInfo per bulan 2024–2026 juga hanya 3–6 angka per bulan dan kebanyakan bulat (40.000 atau 45.000).
- Angka per bulan di data demo web adalah **contoh, bukan catatan asli**. Rentangnya 3 tahun, dan tahun sebelum 2026 sama sekali tidak punya catatan UMKM: pola panennya diulang dari jawaban UMKM dan harganya mengikuti FishInfo Kab. Jombang. Februari dan Juni 2026 di data demo berbeda dengan buku, dan Desember di data demo berisi panen meskipun menurut UMKM stok 2026 baru ada lagi tahun baru 2027. Angka data demo tidak boleh dibandingkan atau ditampilkan sebagai angka yang sama dengan hasil analisis.
- Data demo berakhir 23 Desember 2026, setelah tanggal pengumpulan, karena disiapkan untuk demo aplikasi ke UMKM pada 24–31 Desember 2026. Semua tanggal di data demo adalah tanggal contoh.

Struktur kolom tiap dataset ada di [`docs/kamus_data.md`](docs/kamus_data.md). Proses dan keputusan pengumpulan data ada di [`docs/catatan_gathering.md`](docs/catatan_gathering.md).

Data hasil ketik ulang (`data/raw/`) disertakan di repositori karena UMKM menyatakan bersedia memberikan data dan tidak ada kendala terkait privasi data (ketentuan penggunaan data pada dokumen Interview dan Use Case UMKM). Data ini tidak memuat identitas pelanggan. Foto catatan buku **tidak diunggah**; foto disimpan di Google Drive tim.

**Arsip sumber.** Foto catatan buku dan spreadsheet ketik ulang (Google Sheets) disimpan di Google Drive tim dan tidak diunggah ke repositori.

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
| P4 | Pembelian paling sering 1 sampai di bawah 2 kg (25 dari 62 transaksi yang beratnya tercatat, 40%); ukuran ikan Juni sesuai 3–4 ekor/kg (median 4,0), Februari lebih kecil (median 4,8 ekor/kg) |
| P5 | Stok keluar Februari 343 ekor (73,185 kg), Juni 334 ekor (76,62 kg); stok tercatat habis setelah transaksi Juni ke-42 (PJ072) |
| P6 | 13,9% transaksi tidak lengkap; uang masuk cocok dengan total berjalan di buku, tetapi subtotal ekor tulisan pemilik selisih sampai 10 ekor (kumulatif Juni selisih bersih 8 ekor dari dua kesalahan) |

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
python src/buat_pengetahuan_produk.py   # sumber RAG chatbot dari data demo web
python src/buat_data_intent.py --seed 2026   # dataset intent chatbot ke data/sintetis/chatbot/
jupyter notebook "notebooks/Capstone Project Asah 2026.ipynb"   # analisis data asli
jupyter notebook "notebooks/Capstone Project Asah 2026 Model Prediksi.ipynb"   # model prediksi permintaan (data contoh)
```
Kedua notebook membaca data dari `../data/`, jadi buka notebook dari folder `notebooks/` (perintah di atas sudah melakukannya). Repositori ini tidak memakai kredensial, API key, atau file `.env`.

**Data demo web.** `--tanggal-akhir` adalah tanggal terakhir data demo (rentang yang valid 15–31 Desember 2026; di luar itu generator berhenti dengan pesan). Seed dan tanggal yang sama selalu menghasilkan file yang sama. Generator memeriksa semua aturan di `docs/kamus_data.md` bagian 4.6 sebelum menulis CSV, lalu mencatat seed dan tanggal di `data/sintetis/metadata.json`. Folder output bisa diganti dengan `--keluaran <folder>`.

**Data demo final.** Data di `data/sintetis/` dibuat sekali dengan `--tanggal-akhir 2026-12-23 --seed 2026` dan sudah diserahkan ke tim Full Stack dan AI Engineer, jadi generator tidak dijalankan ulang, termasuk untuk demo ke UMKM 24–31 Desember 2026. Perintah di atas dengan seed dan tanggal yang sama menghasilkan file yang sama, jadi bisa dipakai untuk memeriksa bahwa data dapat dibuat ulang. Jika generator dijalankan dengan tanggal atau seed lain, `python src/buat_pengetahuan_produk.py` dan notebook juga harus dijalankan ulang, dan semua file harus dikirim ulang ke kedua tim.

**Data chatbot.** `src/buat_data_intent.py` membaca `data/sintetis/chatbot/kalimat_uji_manual.csv` dan berhenti tanpa menulis file jika ada kalimat uji manual yang sama atau sangat mirip dengan data latih, lalu menampilkan kalimat latih yang paling mirip. Seed dan file kalimat manual yang sama selalu menghasilkan file yang sama.

**Notebook analisis.** Jalankan semua sel dari atas: hasil cleaning dan file indikator disimpan ulang ke `data/processed/`.

**Notebook model.** Jalankan semua sel dari atas: model dan file keluarannya ditulis ulang ke `models/`. Model hasil jalankan ulang sama persis (Random Forest memakai `random_state = 42`), tetapi beberapa angka di file CSV bisa berbeda di digit ke-15 karena urutan hitung desimal di komputer yang berbeda, dan path di `metadata_model_permintaan.json` mengikuti tempat notebook dijalankan. File di `models/` yang ada di repositori adalah file yang dipakai dasbor, jadi hasil jalankan ulang tidak perlu di-commit kecuali modelnya memang diubah.

**Dashboard.** Dari root repositori:
```bash
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```
Rincian halaman, sumber data, dan deploy ada di [`dashboard/README.md`](dashboard/README.md).

**Pengujian.**
```bash
# Test notebook analisis (63 test): menjalankan semua sel, hasilnya disimpan ke folder uji_notebook/
jupyter nbconvert --to notebook --execute "notebooks/Capstone Project Asah 2026.ipynb" --output-dir uji_notebook

# Test dasbor (32 test)
pip install pytest
python -m pytest dashboard/tests
```
Hasil test notebook tercetak di sel unit test (`OK` berarti lulus); bisa juga dengan membuka notebook dan menjalankan semua sel. Folder `uji_notebook/` tidak di-commit.

**Di Google Colab, cara cadangan dari repositori** (tanpa akses Google Drive tim)
1. Buka notebook di Colab (File → Upload notebook).
2. Salin repositori ke `/content/a26-cs181-data-science`. Dengan ZIP hasil Download ZIP dari GitHub, unggah ZIP ke Colab lalu jalankan dua perintah berikut, karena folder di dalam ZIP bernama `a26-cs181-data-science-main`:
   ```
   !unzip -q a26-cs181-data-science-main.zip -d /content
   !mv /content/a26-cs181-data-science-main /content/a26-cs181-data-science
   ```
   Jika punya akses ke repositori, bisa juga `!git clone <url-repositori> /content/a26-cs181-data-science`.
3. Jalankan semua sel. Notebook otomatis memakai `/content/a26-cs181-data-science/data/` jika folder itu ada. Cara ini berlaku untuk kedua notebook; notebook model menulis keluarannya ke `/content/a26-cs181-data-science/models/`.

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
| `data/processed/indikator_analisis.csv` | Full Stack (dashboard analisis) | Satu baris per periode dari data asli. Tampilkan apa adanya. Jangan dicampur atau dibandingkan dengan data demo web. Hasil analisis yang sama juga tampil di dasbor DS (halaman Buku), yang tautannya dipasang di menu admin web |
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
Test notebook analisis dijalankan dengan `unittest` di notebook: **63 test, semuanya lulus** (25 test fungsi cleaning, 12 test pemeriksaan ketepatan, pengecek kolom, dan indikator, 9 test data demo web, serta 17 test data chatbot). Jika `data/sintetis/` atau `data/sintetis/chatbot/` kosong, test data demo web atau data chatbot dilewati dengan pesan. Di output notebook, sel test kedua mencetak `Ran 37 tests` karena menjalankan ulang 25 test cleaning bersama 12 test baru, jadi jumlah test yang berbeda tetap 63. Peringatan `RuntimeWarning: Mean of empty slice` di sel itu memang diharapkan: test sengaja memakai periode tanpa berat untuk memastikan indikator tidak error. Test dasbor dijalankan dengan `pytest`: **32 test, semuanya lulus**. Cara menjalankan keduanya ada di bagian 6. Hasil uji model prediksi ada di bagian 10.

| No | Pengujian (rencana pengujian Project Plan) | Status | Lokasi bukti |
|---|---|---|---|
| 1 | Fungsi cleaning: berat kosong, berat negatif, berat berupa teks, format waktu salah, baris duplikat | Lulus. Karena buku tidak mencatat tanggal, yang diuji adalah **periode** salah format (`Feb-2026`). Semua input tidak valid ditandai dan dijelaskan di `catatan_cleaning`, tidak dihapus, dan tidak dipakai di perhitungan harga; baris duplikat juga tidak dihitung di total | Notebook, Cleaning Data → Test |
| 2 | Deteksi outlier: berat 500 kg dan harga Rp500.000/kg | Lulus. Keduanya terdeteksi sebagai outlier dan tetap ada di data | Notebook, Cleaning Data → Test |
| 3 | Analisis inventaris: stok akhir satu minggu uji | Lulus. Data asli tidak mencatat tanggal dan stok masuk, jadi di data asli yang dicocokkan adalah **stok keluar** Juni 2026 (334 ekor, 76,62 kg). Stok akhir satu minggu uji dihitung terpisah pada data mutasi stok sintetis (data contoh): untuk seed 2026 dan `tanggal_akhir` 23 Des 2026, minggu uji 14–20 Des 2026 menghasilkan 31,86 kg dan 115 ekor, sama dengan saldo tercatat, dan semua minggu lain juga sama. Selisih yang sengaja dibuat terdeteksi | Notebook, Pemeriksaan Ketepatan dan Pemeriksaan Data Demo Web |
| 4 | Penjualan dan rekapitulasi: jumlah transaksi, pendapatan, harga rata-rata per kg untuk satu bulan uji, dihitung terpisah | Lulus untuk Juni 2026: 42 transaksi, Rp3.927.000, ±Rp46.802/kg, sama dengan hasil analisis. Harga = uang dari transaksi yang beratnya tercatat ÷ total beratnya (alasan di notebook) | Notebook, Pemeriksaan Ketepatan |
| 5 | Data hasil analisis untuk FS: angka di dashboard sama dengan notebook, termasuk data tanpa transaksi | Lulus untuk dasbor DS. File indikator sama dengan P1–P4, dan data tanpa transaksi tidak menimbulkan error. Angka halaman Buku di dasbor dicocokkan otomatis dengan `indikator_analisis.csv` dan hasil notebook (stok keluar, titik habis, tulisan "habis", kelengkapan pencatatan, penanda IQR) | Notebook, Pemeriksaan Ketepatan; `dashboard/tests/` |
| 6 | Dataset untuk FS dan AE: dimuat sesuai kamus data, termasuk file dengan kolom hilang | Lulus untuk pemeriksaan di repositori ini. Semua file sesuai kamus (nama dan tipe kolom), termasuk empat file data chatbot, dan file dengan kolom hilang atau tipe salah terdeteksi. File diserahkan ke tim Full Stack dan AI Engineer untuk dimuat di aplikasi masing-masing | Notebook, Pemeriksaan Ketepatan dan Pemeriksaan Data Chatbot |
| 7 | Pembagian data latih dan uji untuk AE | Lulus. Dataset intent (`data/sintetis/chatbot/`, seed 2026): 160 latih dan 40 uji per intent (80/20), 60 kalimat uji ditulis manual. Pembagian per kelompok kerangka kalimat, bukan acak per baris. Pemeriksaan terpisah dari generator: 0 teks uji sama dengan teks latih, 0 `id_kelompok` di kedua bagian, 0 kalimat sangat mirip (kemiripan tertinggi 0,49, ambang 0,50), dan teks yang sengaja disalin, kelompok yang sama, serta kalimat yang hanya ditambah satu kata terdeteksi | Notebook, Pemeriksaan Data Chatbot |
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
data/raw/                data mentah hasil ketik ulang dan dataset asli
data/processed/          dataset bersih dan file indikator untuk tim lain
data/sintetis/           data demo web sintetis berlabel (hasil src/buat_sintetis.py)
data/sintetis/chatbot/   dataset intent dan pengetahuan produk untuk chatbot
data/external/           data pembanding dari sumber publik
docs/                    kamus data, catatan gathering, pertanyaan bisnis, panduan label intent
notebooks/               Capstone Project Asah 2026.ipynb (analisis data asli)
                         Capstone Project Asah 2026 Model Prediksi.ipynb (model, data contoh)
src/                     skrip gathering, pembuatan data demo web, dan data chatbot
models/                  model prediksi permintaan (.joblib) dan README isi folder
models/dashboard/        file keluaran notebook model yang dibaca dasbor
models/prediksi_stok_web.json  hasil prediksi stok untuk web admin tim Full Stack
dashboard/               aplikasi Streamlit, template unggahan, dan test (dashboard/tests/)
.streamlit/config.toml   tema dasbor (dibaca Streamlit dari root repositori)
requirements.txt         pustaka untuk notebook dan skrip src/
dashboard/requirements.txt   pustaka untuk dasbor (dipakai Streamlit Community Cloud)
```

**Pemetaan ke Checklist Tech Stack Data Science.** Satu file bisa memuat lebih dari satu kategori, jadi pemetaannya per bagian:

| File atau folder | Isi | Main Quest / Side Quest |
|---|---|---|
| `notebooks/Capstone Project Asah 2026.ipynb`, bagian Menentukan Pertanyaan Bisnis sampai Visualization & Explanatory Analysis, dan Conclusion | Pertanyaan bisnis, data wrangling, EDA, jawaban P1–P6, rekomendasi | Main Quest |
| `notebooks/Capstone Project Asah 2026.ipynb`, bagian Pemeriksaan Ketepatan dan Data untuk Tim Lain | Perhitungan pembanding, file indikator, pengecek kolom, unit test | Main Quest |
| `notebooks/Capstone Project Asah 2026.ipynb`, bagian Pemeriksaan Data Demo Web | Validasi data demo web untuk tim Full Stack dan ilustrasi level stok P5 | Main Quest (data untuk tim lain) |
| `notebooks/Capstone Project Asah 2026.ipynb`, bagian Pemeriksaan Data Chatbot | Pemeriksaan dataset intent dan kebocoran data latih ke data uji | Side Quest: Penyediaan Data untuk Model AI |
| `data/raw/`, `data/processed/`, `data/external/`, `src/gathering.py` | Data asli, hasil cleaning, indikator, data pembanding | Main Quest |
| `data/sintetis/*.csv`, `src/buat_sintetis.py` | Data demo web untuk tim Full Stack | Main Quest (data untuk tim lain) |
| `data/sintetis/chatbot/`, `src/buat_data_intent.py`, `src/buat_pengetahuan_produk.py`, `docs/panduan_label_intent.md` | Dataset intent dan sumber RAG untuk tim AI Engineer | Side Quest: Penyediaan Data untuk Model AI |
| `docs/pertanyaan_bisnis.md`, `docs/catatan_gathering.md` | Rincian pertanyaan bisnis dan proses pengumpulan data | Main Quest |
| `docs/kamus_data.md` | Bagian 1–8: data analisis dan data demo web; bagian 9: data chatbot; bagian 10: model | Main Quest (1–8); Side Quest: Penyediaan Data untuk Model AI (9) dan Model Prediksi (10) |
| `notebooks/Capstone Project Asah 2026 Model Prediksi.ipynb`, `models/` | Model prediksi permintaan, evaluasi, file keluaran | Side Quest: Model Prediksi untuk Fitur Aplikasi |
| `dashboard/ekspor_prediksi_web.py`, `models/prediksi_stok_web.json` | Hasil prediksi stok untuk ditampilkan di web admin | Side Quest: Model Prediksi untuk Fitur Aplikasi (integrasi hasil prediksi ke aplikasi web) |
| `dashboard/`, `.streamlit/config.toml` | Dasbor Streamlit | Side Quest: Dasbor untuk Memantau Bisnis |

## 10. Dashboard dan Model Prediksi

### Dashboard
Dashboard Streamlit untuk pemilik usaha: https://dasbor-gurami-mang-ujang.streamlit.app/ (tautannya dipasang di menu admin web toko). Halamannya:

| Halaman | Isi | Data |
|---|---|---|
| Buku penjualan 2026 | Temuan utama dan saran untuk pemilik, lalu tab Ringkasan, Harga, Pembelian, Stok keluar, dan Pencatatan. Setiap transaksi dirujuk ke halaman dan baris buku | Data asli |
| Pantau stok dan penjualan | Stok, terjual, pendapatan, dan hari stok kosong untuk rentang pilihan, dalam ekor atau kg; tab Stok (neraca stok), Penjualan, dan Musim | Data contoh |
| Perkiraan kebutuhan | Status stok (cukup atau kurang, kapan habis), sisa stok per minggu selama 4 minggu, dan simulasi rencana panen | Hasil model, data contoh |
| Tentang data | Sumber dan batasan data, unggah CSV transaksi | Data unggahan |

Data asli dan data contoh tidak pernah digabung dalam satu angka atau grafik. Rincian ada di [`dashboard/README.md`](dashboard/README.md).

### Model prediksi permintaan
**Masalah dan pengguna.** Pemilik perlu tahu kapan stok di kolam penjualan habis supaya bisa menyiapkan panen atau pemindahan ikan lebih awal. Selama ini perkiraan itu dibuat dari ingatan, karena buku tidak mencatat tanggal maupun stok masuk. Model memperkirakan berapa kg dan berapa ekor ikan yang akan terjual dalam 7, 14, 21, dan 28 hari setelah tanggal acuan; halaman Perkiraan membandingkannya dengan stok.

**Data.** Data demo web (`data/sintetis/`, data contoh), diringkas menjadi riwayat harian penjualan, stok, dan panen (2024-03-03 sampai 2026-12-23). Setiap 7 hari menjadi satu tanggal acuan. Targetnya total penjualan transaksi selesai, yaitu penjualan yang terlayani, bukan seluruh permintaan.

**Pembagian data.** Menurut urutan waktu, tidak diacak: 107 tanggal acuan untuk training (2024-03-31 sampai 2026-04-12), jeda 28 hari supaya periode target training tidak bertumpuk dengan testing, lalu 28 tanggal acuan untuk testing (2026-05-17 sampai 2026-11-22).

**Model yang dibandingkan** (metrik sama, data uji sama):
- Baseline: rata-rata penjualan harian 28 hari terakhir × panjang horizon.
- Random Forest dengan 8 fitur dasar (stok saat ini, penjualan 7 dan 28 hari terakhir, bulan).
- Random Forest dengan 28 fitur hasil feature engineering: fitur dasar ditambah penjualan 14 hari, rata-rata harian, panen 28 hari terakhir, pola tahunan, dan jumlah hari di jendela Idul Fitri dan Tahun Baru pada periode yang diprediksi.

Parameter Random Forest sama untuk keduanya (`n_estimators = 150`, `max_depth = 5`, `min_samples_leaf = 3`, `random_state = 42`), tanpa penyetelan hyperparameter.

**Hasil uji (MAE, data uji yang tidak dipakai training).**

| Horizon | Kg: RF 28 fitur | Kg: RF 8 fitur | Kg: baseline | Ekor: RF 28 fitur | Ekor: RF 8 fitur | Ekor: baseline |
|---|---|---|---|---|---|---|
| 7 hari | **0,65** | 0,75 | 1,29 | **2,56** | 3,27 | 5,33 |
| 14 hari | **0,86** | 1,94 | 3,23 | **3,32** | 7,74 | 13,05 |
| 21 hari | **1,41** | 2,57 | 5,46 | **4,83** | 10,18 | 22,06 |
| 28 hari | **2,16** | 3,63 | 8,68 | **7,02** | 14,24 | 34,89 |

RMSE, bias, WAPE, dan R² untuk semua kombinasi ada di `models/dashboard/evaluasi_model_permintaan_7_14_21_28_hari.csv`.

**Pemilihan model.** Random Forest 28 fitur dipilih karena MAE-nya paling kecil di semua horizon, untuk kg maupun ekor. Feature engineering menurunkan MAE 13–56% untuk kg dan 22–57% untuk ekor dibanding 8 fitur; penurunan terbesar ada di horizon 14–28 hari. Pada horizon 7 hari, model 28 fitur punya MAE lebih kecil tetapi RMSE lebih besar (kg 1,44 vs 1,31), artinya kesalahan rata-ratanya lebih kecil tetapi sesekali meleset lebih jauh.

**Pemakaian di dasbor.** Halaman Perkiraan memakai keluaran langsung model untuk 7, 14, 21, dan 28 hari, beserta MAE-nya sebagai angka ±. Notebook juga berisi proyeksi rekursif untuk durasi bebas (prediksi 7 hari dibagi 7 lalu diulang per hari), tetapi proyeksi itu tidak diuji pada data uji, jadi tidak dipakai di halaman Perkiraan.

**Hasil prediksi untuk aplikasi web.** Web tim Full Stack (React dan Express) tidak menjalankan model. Hasil prediksi diserahkan sebagai satu file JSON, `models/prediksi_stok_web.json`, yang dibuat oleh `python dashboard/ekspor_prediksi_web.py` dengan model, data contoh, dan fungsi yang sama dengan halaman Perkiraan. Isinya stok pada tanggal acuan (23 Des 2026), perkiraan terjual 28 hari beserta MAE-nya, tanggal stok diperkirakan habis, kekurangan, serta terjual, sisa, dan status (aman, menipis, kurang) per minggu, dalam kg dan ekor, dengan label "Hasil model" dan "Data contoh". Test `dashboard/tests/test_ekspor_prediksi_web.py` memastikan isi file sama dengan halaman Perkiraan dan sama dengan hasil membuat ulang. Prediksi dibuat sekali (batch), bukan dijalankan langsung dari data web, karena model dilatih pada data contoh yang sudah final: menjalankannya pada data yang kelak dicatat UMKM akan menghasilkan angka dari model yang belum pernah melihat data asli. Arti setiap field ada di `docs/kamus_data.md` bagian 10.6.

**Keterbatasan.**
- Model dilatih dan diuji pada data contoh. Pola musim di data contoh berasal dari aturan pembuat data (`docs/kamus_data.md` bagian 4.8), jadi hasil uji menunjukkan model bisa menangkap pola itu, bukan bahwa pola yang sama terjadi di UMKM.
- Data uji hanya 28 tanggal acuan.
- Penjualan yang gagal karena stok kosong tidak tercatat, jadi model cenderung meremehkan permintaan saat stok habis.
- Harga di file keluaran berupa skenario dari harga produk UMKM dan harga pasar FishInfo, bukan prediksi. Harga normal di skenario memakai Rp38.000/kg dari jawaban UMKM (`data/raw/produk_asli.csv`), jadi berbeda dengan harga produk di data demo (Rp47.500/kg) dan median buku Juni (Rp45.464/kg). File skenario ini tidak dipakai dasbor.
- Untuk dipakai pada penjualan nyata, model perlu dilatih ulang dengan transaksi bertanggal dari aplikasi, minimal beberapa musim.

## 11. Tautan Model ML
- **Unduh model:** [folder model di Google Drive](https://drive.google.com/drive/folders/1sCSZUXUB_MYNJPBQbM7qTNJhD-JNfIBY?usp=drive_link), berisi `model_permintaan_ikan.joblib`, `evaluasi_model_permintaan_7_14_21_28_hari.csv`, `riwayat_harian_penjualan_stok_sintetis.csv`, `metadata_model_permintaan.json`, dan `prediksi_stok_web.json`.
- File yang sama ada di `models/` karena dibaca dashboard (`model_permintaan_ikan.joblib` identik byte per byte).
- Memuat model butuh `scikit-learn==1.6.1` dan `joblib==1.6.0` (sudah ada di `requirements.txt`):

```python
import joblib
import pandas as pd

paket = joblib.load("models/model_permintaan_ikan.joblib")
paket["fitur"]               # 28 nama fitur, urutannya harus sama
paket["horizon_latih_hari"]  # [7, 14, 21, 28]

# fitur: DataFrame satu baris per tanggal acuan dengan kolom paket["fitur"],
# dibuat seperti fungsi buat_fitur_tanggal di notebook model atau build_features di dashboard/forecast_engine.py
kg = paket["model_permintaan_kg"].predict(fitur[paket["fitur"]])      # 4 kolom: total kg 7/14/21/28 hari
ekor = paket["model_permintaan_ekor"].predict(fitur[paket["fitur"]])  # 4 kolom: total ekor 7/14/21/28 hari
```

## 12. Kontribusi Tim
Tabel ini hanya mencakup isi repositori Data Science. Pekerjaan tim Full Stack dan AI Engineer ada di repositori masing-masing.

| Nama | Peran | Kontribusi |
|---|---|---|
| Arbaz Ferdiansah | Data Science | Pertanyaan bisnis, pengumpulan dan penilaian data, perapian analisis P1–P6, data demo web dan generatornya, data untuk tim AI Engineer, perapian dan pengembangan dashboard yang telah dibuat, serta dokumentasi (README, kamus data)  |
| Emilio Sinji | Data Science | Pembersihan data dan analisis P1–P6, notebook model permintaan Random Forest dan file ekspornya, pembuatan dashboard sebagai tahap perancangan awal, serta melakukan deployment dashboard di Streamlit Community Cloud |

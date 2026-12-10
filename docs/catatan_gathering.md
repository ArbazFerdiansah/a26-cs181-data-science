# Catatan Gathering Data – Data Science A26-CS181

> Status: data panen/stok versi lama (bagian 7) dan parameter lama di bagian 8 hanya **riwayat**. Data sintetis sekarang dibuat sebagai data demo web dengan format dan parameter di `docs/kamus_data.md` bagian 4 (keputusan tim 3 Des 2026), dan dibuat dengan `src/buat_sintetis.py` (5 Des 2026). UMKM sudah menjawab kelima pertanyaan pada 27 Nov 2026 (bagian 8, termasuk revisi nomor 1); catatan A sudah dikonfirmasi; catatan B sebagian.

## 1. Sumber data

| Sumber | Isi | Diterima | Cara memperoleh |
|---|---|---|---|
| Foto buku catatan penjualan UMKM (PDF, 6 halaman) | Transaksi penjualan periode Februari dan Juni 2026 | 20 Nov 2026 | Difoto pemilik UMKM, dikirim melalui PIC tim |
| Jawaban tertulis UMKM | Gambaran penjualan, panen, stok, dan produk | 16 Nov 2026 | Pertanyaan tim DS, diteruskan melalui PIC tim |
| Jawaban tertulis UMKM (lanjutan) | Kolam, panen, harga, arti "habis", catatan bulan lain (bagian 8) | 27 Nov 2026 | Pertanyaan lanjutan tim DS, diteruskan melalui PIC tim |
| Jawaban UMKM (lanjutan 2) | Contoh chat pelanggan, produk yang dijual, bibit, pembersihan ikan, gurami olahan (bagian 8) | 5 Des 2026 | Pertanyaan tim DS untuk data chatbot tim AI Engineer, diteruskan melalui PIC tim |
| Notulensi wawancara UMKM (dan transkrip rapat) | Profil usaha, alur transaksi, kondisi harga, kendala | Wawancara 23 Okt 2026 | Wawancara daring tim pendamping dengan pengelola UMKM |

UMKM: Gurami Konsumsi Mang Ujang, Kabupaten Jombang, Jawa Timur. Ikan dijual per kg.

**Izin penggunaan data:** pihak UMKM bersedia memberikan data acuan dan menyatakan tidak ada kendala terkait privasi data (ketentuan penggunaan data pada dokumen Interview dan Use Case UMKM). Data hasil ketik ulang disimpan di repositori; foto catatan buku hanya disimpan di Google Drive tim.

## 2. Ketersediaan data per tabel

| Tabel | Kolom tersedia | Kolom tidak tersedia | Sumber |
|---|---|---|---|
| penjualan | jumlah_ekor, berat_kg, uang_masuk_rp, periode | tanggal transaksi, harga_per_kg_rp (tidak dicatat), cara_pengambilan | Buku |
| produk | ukuran, harga per kg, harga musim ramai, waktu tersedia, status ketersediaan, perkiraan tersedia kembali, cara pengambilan, catatan harga | kapasitas panen (tidak dimasukkan ke tabel produk) | Jawaban UMKM 16 dan 27 Nov 2026 |
| panen | 5 kolam budidaya, masing-masing dipanen 1 kali per tahun secara bergiliran (±200 ekor per kolam); panen bertahap | tanggal, jumlah ekor, berat per panen | Jawaban UMKM 16 dan 27 Nov 2026 |
| stok | stok = ikan layak jual di kolam penjualan; habis setelah Juni 2026, ada lagi tahun baru 2027 | stok masuk, sisa ekor/kg | Jawaban UMKM 27 Nov 2026 |

## 3. Proses gathering

1. Buku diketik ulang ke spreadsheet internal (Google Sheets, locale United States), satu baris per transaksi, lengkap dengan rujukan halaman dan baris.
2. Hasil ketik ulang dicek ulang oleh anggota DS lain terhadap foto. Entri yang meragukan dikonfirmasi melalui PIC tim yang mengenal operasional UMKM.
3. Hasil akhir diekspor menjadi `data/raw/buku_ketik_ulang.csv` (data mentah, tidak diubah lagi).
4. `src/gathering.py` menyusun `penjualan_asli.csv` dan `produk_asli.csv` sesuai kamus data.
5. Data panen dan stok dibuat sebagai data demo web sintetis di `data/sintetis/` dengan `src/buat_sintetis.py`, dengan format dan parameter di `docs/kamus_data.md` bagian 4.

## 4. Keputusan dan asumsi

- **Penjualan dicatat per periode, bukan per tanggal.** Buku tidak mencantumkan tanggal transaksi; waktu hanya ada di judul halaman. Disepakati tim pada 24 Nov 2026.
- **Periode halaman tanpa judul.** Halaman 2 dianggap lanjutan Februari 2026, halaman 5–6 lanjutan Juni 2026.
- **Tanpa keterangan periode.** Dataset hanya memuat `periode` (YYYY-MM). Tulisan "Awal puasa, 19 Februari 2026" hanya ada di judul halaman 1, sedangkan halaman lain tidak punya keterangan, sehingga tidak dijadikan kolom agar semua periode konsisten. Tulisan aslinya tetap tersimpan di data mentah (kolom `keterangan_waktu`). Konteks musim, seperti Ramadan dan hari raya, ditambahkan saat analisis dari kalender resmi.
- **Potongan harga.** Satu transaksi (buku hal. 6 baris 4) tertulis Rp230.000 dengan catatan "- 15.000". Berdasarkan konfirmasi melalui PIC tim, angka ini potongan harga, sehingga uang masuk dicatat Rp215.000.
- **Satuan berat.** Angka tanpa titik di buku (misalnya 655, 600, 310) dibaca sebagai gram dan diubah ke kg.
- **Nilai kosong.** Sel kosong berarti tidak tertulis di buku, bukan nol.
- **Tabel produk per 27 Nov 2026.** Tabel produk tetap 1 baris. Kolom baru: `status_ketersediaan` (keadaan per 27 Nov 2026), `tersedia_kembali` (perkiraan pemilik), `cara_pengambilan_tersedia`, dan `catatan_harga`. `tanggal_update` diganti menjadi 2026-11-27 dan `ref_sumber` menyebut kedua jawaban (16 dan 27 Nov). Penjelasan di kamus data bagian 3. Kapasitas panen tidak dimasukkan ke tabel produk.

**Konteks dari notulensi wawancara (23 Okt 2026)**
- "Harga ikan gurame relatif stabil dan cenderung naik belakangan ini." Dipakai sebagai konteks P2 (perbandingan harga per kg antarperiode) dan P3 (perbandingan uang masuk antarperiode).
- "Penjualan tidak dapat dilakukan setiap hari" karena masa panen hingga ±1 tahun. Parameter data sintetis harian harus memuat hari tanpa penjualan, bukan penjualan setiap hari.

## 5. Data yang sengaja tidak diambil

- Halaman 3 PDF: catatan pengeluaran pribadi/rumah tangga, bukan penjualan. Tidak diketik dan tidak disimpan di repositori.
- Satu baris di halaman 5 yang dicoret oleh pemilik.

## 6. Temuan awal untuk tahap assessing

- Total: 72 transaksi, 677 ekor, 149,805 kg, Rp7.042.000 (Februari: 343 ekor, 73,185 kg, Rp3.115.000; Juni: 334 ekor, 76,620 kg, Rp3.927.000).
- Total uang di buku cocok dengan total berjalan yang ditulis pemilik (hal. 1, hal. 2 atas, hal. 4).
- Ada selisih kecil pada subtotal yang ditulis pemilik: ekor Februari −1, ekor hal. 4 +10, berat hal. 4 −0,05 kg, ekor kumulatif hal. 5–6 −2.
- Beberapa transaksi tidak punya berat atau jumlah ekor.
- Perkiraan pemilik pada 16 Nov 2026 (±200 ekor, ±40 kg per tahun) jauh di bawah angka di buku (677 ekor, ±150 kg dalam dua periode). Jawaban 27 Nov 2026 menjelaskan bahwa ±200 ekor itu **per kolam**, dan 5 kolam budidaya dipanen bergiliran (maksimal ±1.000 ekor per tahun), sehingga angka buku masuk akal (bagian 8, catatan A). Untuk analisis, yang dipakai adalah angka dari buku.

## 7. Data panen dan stok versi lama (riwayat, sudah dihapus)

> **Riwayat.** File panen dan stok versi lama dihapus pada 27 Nov 2026 karena parameternya tidak sesuai jawaban UMKM 27 Nov 2026 (bagian 8). Versi lama dibuat oleh skrip `buat_dummy.py` dengan label `dummy`; sejak 27 Nov istilahnya **data sintetis** (`sumber_data = sintetis`). Parameter di bagian ini **tidak dipakai lagi**; format dan parameter yang berlaku ada di `docs/kamus_data.md` bagian 4.

UMKM tidak mencatat panen dan stok, sehingga kedua tabel versi lama dibuat sebagai data berlabel oleh skrip tersebut. Semua asumsi ada di bagian PARAMETER skrip, dan hasilnya selalu sama karena memakai seed tetap (2026).

**Dasar pembuatan**
- **Data penjualan asli:** total ekor dan kg yang dipanen per periode sama dengan total penjualan di buku (Februari: 343 ekor, 73,185 kg; Juni: 334 ekor, 76,620 kg). Bobot rata-rata ikan diambil dari transaksi yang punya data ekor dan kg (Februari ±213 g/ekor, Juni ±256 g/ekor).
- **Jawaban UMKM:** panen dilakukan bertahap; stok dicek sekitar 2 bulan sekali; ikan yang tersisa dijual atau dipindah, sehingga stok berakhir habis. Tulisan "habis" di buku periode Juni dipakai sebagai tanda stok habis.
- **Acuan budidaya gurami:** tingkat hidup 85% (SNI 01-7241-2006 menyebut 85–95%, dikutip sekunder; DKP Jatim memakai 80%) dan bobot benih 11 g (benih pembesaran I SNI 7–15 g).

**Cara perhitungan**
- Jumlah tebar = total ikan terjual ÷ tingkat hidup = 677 ÷ 0,85 ≈ 796 ekor.
- Panen tiap periode dibagi acak menjadi beberapa tahap (Februari 3 tahap mulai 19 Feb; Juni 4 tahap). Panen pertama jatuh pada awal periode.
- Stok saat cek = jumlah tebar − ikan mati (bertambah merata sampai panen terakhir) − ikan yang sudah dipanen. Berat stok = sisa ekor × bobot rata-rata, dengan bobot naik bertahap dari benih ke bobot jual Februari lalu Juni.

**Asumsi versi lama (riwayat, sudah dijawab UMKM 27 Nov 2026)**
| Asumsi | Nilai sementara | Pertanyaan terkait |
|---|---|---|
| Jumlah kolam | 1 kolam | Jumlah dan jenis kolam |
| Siklus | 1 siklus tebar (15 Okt 2025), dijual habis pada Feb dan Jun 2026 | Catatan bulan lain; frekuensi panen |
| Jumlah tahap panen | Feb 3 tahap, Jun 4 tahap | Frekuensi panen |
| Arti "habis" | Ikan di kolam habis | Arti tulisan "habis" |

Tabel versi lama ini tidak dipakai lagi. Data sintetis yang baru juga hanya disajikan sebagai **contoh atau ilustrasi**, bukan kondisi kolam yang sebenarnya.

## 8. Jawaban UMKM (27 Nov dan 5 Des 2026)

| No | Pertanyaan | Jawaban UMKM | Dampak ke data |
|---|---|---|---|
| 1 | Catatan penjualan bulan lain | Bulan-bulan lain sebenarnya dicatat, tetapi buku/notanya hilang. | Data penjualan tetap 72 transaksi (Februari dan Juni 2026). Ditulis sebagai keterbatasan: tidak ada data bulan lain, bukan karena tidak ada penjualan. |
| 2 | Penyebab harga per kg berbeda | Harga jual mengikuti harga pasar gurami (naik saat harga pasar naik), dan kemungkinan ada tambahan biaya COD. Jika dalam bulan yang sama ada harga yang berbeda cukup jauh, penyebabnya biaya COD atau ongkir antar, bukan harga pasar. | Beda harga antarperiode dijelaskan oleh harga pasar; beda harga yang jauh dalam satu periode dijelaskan oleh biaya COD/ongkir (bisa dipakai sebagai indikasi transaksi COD/antar di P2, tetapi tetap disebut dugaan karena tidak tercatat per transaksi). Cara pengambilan tidak tercatat per transaksi, jadi `cara_pengambilan` tetap kosong. Harga pasar FishInfo Jatim (bagian 9) bisa dipakai sebagai pembanding. |
| 3 | Jumlah ikan per panen dan frekuensi panen | ±200 ekor adalah jumlah ikan per kolam; setiap kolam dipanen 1 kali per tahun. Kelima kolam budidaya panennya gantian, masing-masing ±200 ekor, jadi dalam 1 tahun maksimal ±1.000 ekor. Karena ada ikan mati atau hilang saat budidaya, jumlahnya kadang tidak pas 200. | Parameter data sintetis panen: 5 kolam budidaya, panen bergiliran, ±200 ekor × tingkat hidup per kolam (lihat catatan A). |
| 4 | Jumlah dan jenis kolam | 7 kolam: 5 kolam budidaya, 1 kolam pendederan (kolam kecil untuk pembesaran benih, tahap awal sebelum dipindah ke kolam budidaya), dan 1 kolam penjualan. Panen berasal dari 5 kolam budidaya; ikan yang layak jual ditaruh di kolam penjualan. Data panen dari 5 kolam budidaya, data stok dari 1 kolam penjualan. | Alur: pendederan → kolam budidaya → panen → kolam penjualan → terjual. Tabel panen perlu kolom `id_kolam` (5 kolam budidaya asal panen); tabel stok = stok kolam penjualan (sama dengan konsep "Stok Siap Jual" di prototipe FS). Kamus data diubah setelah disepakati dengan FS dan AE. |
| 5 | Arti tulisan "habis" | Seluruh ikan layak jual pada tahun itu habis, dan baru ada lagi pada tahun berikutnya, tepatnya tahun baru 2027. | Stok kolam penjualan habis setelah Juni 2026 dan baru terisi lagi Januari 2027. Sisa pertanyaan di catatan B. |

**Catatan A – sudah dijawab (27 Nov 2026, jawaban revisi).** Setiap kolam budidaya dipanen 1 kali per tahun dan kelima kolam panennya bergiliran, masing-masing ±200 ekor. Kolam pendederan tidak termasuk kolam panen. Kapasitas panen maksimal ±5 × 200 = ±1.000 ekor per tahun (dikurangi ikan mati/hilang), sehingga 677 ekor terjual di Februari dan Juni 2026 masuk akal. Angka ±200 ekor per kolam setara ±43–51 kg memakai ukuran ikan di buku (agregat ±3,9–4,7 ekor/kg), atau ±50–67 kg memakai klaim UMKM (3–4 ekor/kg); perkiraan "40 kg" pada jawaban 16 Nov sedikit di bawah keduanya. Karena stok habis setelah Juni 2026 dan baru ada lagi Januari 2027 (jawaban 5), panen 2026 diasumsikan terjadi pada Januari–Juni.

**Catatan B – sebagian sudah jelas.** Revisi jawaban menyebut stok kembali pada tahun baru **2027**, jadi "habis" terjadi pada 2026 dan cocok dengan buku periode Juni 2026. Yang belum jelas: tulisan "habis" muncul di tiga baris periode Juni (hal. 4 baris 15, hal. 5 baris 9 dan 12), dan setelah baris pertama penjualan masih berlanjut. Perlu ditanyakan apakah "habis" di baris-baris itu berarti ukuran tertentu habis atau stok kolam penjualan habis lalu diisi lagi dari kolam panen.

**Keputusan 28 Nov 2026 (untuk P5):** titik stok habis = transaksi terakhir Juni 2026 (PJ072, hal. 6 baris 13), karena UMKM menyatakan stok layak jual tahun itu sudah habis (jawaban 5). Tulisan "habis" di tiga baris Juni tetap dicatat sebagai temuan assessing, tetapi tidak dipakai sebagai titik habis.

Data sintetis panen dan stok versi lama **sudah dihapus** (27 Nov 2026). Parameter sementara yang ditulis setelah jawaban 27 Nov (panen Januari–Juni 2026, stok habis setelah Juni) kini juga menjadi **riwayat**: sejak 3 Des 2026 data sintetis dibuat sebagai data demo web, dan sejak 5 Des 2026 rentangnya 3 tahun, dengan parameter di `docs/kamus_data.md` bagian 4.7 (5 kolam budidaya bergiliran, ±200 ekor per kolam, total ≤ ±1.000 ekor per tahun kalender). Catatan B tidak menghalangi pembuatan data sintetis.

**Jawaban 5 Des 2026** (pertanyaan untuk data chatbot tim AI Engineer, diteruskan melalui PIC tim)

| No | Topik | Jawaban UMKM | Dampak ke data |
|---|---|---|---|
| 1 | Contoh chat WhatsApp pelanggan (nama dan nomor dihapus) | Tidak bisa diberikan karena privasi pelanggan. | Dataset intent (`data/sintetis/chatbot/`) seluruhnya sintetis. Gaya bahasa pelanggan di dataset adalah **asumsi**, karena tidak ada contoh chat asli; tidak ada data uji berlabel `asli`. |
| 2 | Produk yang dijual | Hanya menjual gurami konsumsi; tidak menjual bibit. | Fakta berlabel `asli` di `pengetahuan_produk.csv`. Pertanyaan pelanggan tentang bibit atau ikan lain tetap berlabel `tanya_produk`; jawabannya "tidak dijual" (`docs/panduan_label_intent.md`). |
| 3 | Ikan dibersihkan | Ikan bisa dibersihkan. Biaya membersihkan tidak disebutkan. | Fakta berlabel `asli`. Tidak ada angka biaya membersihkan di data. |
| 4 | Gurami olahan | Tidak ada gurami olahan. | Fakta berlabel `asli`. |

## 9. Data pembanding eksternal

Disimpan terpisah di `data/external/`, tidak digabung dengan data UMKM, sumber dicantumkan:
- **Harga gurami eceran FishInfo Jatim** (DKP Prov. Jawa Timur), periode Februari dan Juni 2026, untuk P2. Diambil 28 Nov 2026 (lihat di bawah).
- **Harga gurami eceran FishInfo Kab. Jombang per bulan, Januari 2024–November 2026**, sebagai jangkar harga data demo web (kamus data bagian 4.7), tidak untuk analisis. Diambil 5 Des 2026 (lihat di bawah).
- Parameter budidaya sebagai acuan data sintetis (tingkat hidup 80–95% di kamus data bagian 4.7):
  - Sintasan standar pembesaran 85–95% (juga padat tebar 15–20 ekor/m²) menurut SNI 01-7241-2006. Teks SNI asli tidak dapat diakses, sehingga angka ini dikutip sekunder dari laporan "Teknik Pembesaran Ikan Gurame (*Osphronemus gouramy*)" di repositori Universitas Airlangga: https://repository.unair.ac.id/138436/1/141911535032_IFByDa5TBimtlavOVxtfgFP_s4vP6O.pdf
  - Sintasan realisasi 80% (padat tebar 15 ekor/m², tebar awal 1.140 ekor di kolam 76 m², pembesaran 5–7 bulan): Aditya & Latuconsina (2023), "Evaluasi Teknik Pembesaran Ikan Gurami (*Osphronemus goramy* Lacepède, 1801) pada Kolam Semi Intensif di Instalasi Perikanan Budidaya Pandaan, Jawa Timur", https://www.researchgate.net/publication/373602358. Studi kasus satu lokasi; ukuran panennya (500–750 g/ekor) lebih besar dari ikan UMKM (3–4 ekor/kg), jadi hanya angka sintasannya yang dipakai.

### Harga gurami FishInfo Jatim

**File**
- `data/external/fishinfo_harga_gurami_raw.csv`: semua harga terlapor (351 baris), satu baris per baris tabel FishInfo, lengkap dengan URL kueri, filter, dan tanggal akses.
- `data/external/fishinfo_harga_gurami_ringkasan.csv`: ringkasan per varian × periode (tingkatan wilayah yang dipakai, jumlah baris, median, min, maks). Isi `kosong` berarti tidak ada harga terlapor.

**Cara pengambilan**
- Halaman: `https://fishinfojatim.net/dashboard/dashharga` (tabel "Harga Rata-Rata"), diakses 28 Nov 2026.
- Filter: `ikan` = 616 Gurami (acuan utama), 723 Gurame (Size Besar), 724 Gurame (Size Kecil); `jenis=0` (eceran); `kota` = 3517 Kab. Jombang, 3516 Kab. Mojokerto, 3506 Kab. Kediri, `all` (Jawa Timur); `pasar=null` (semua pasar); `tgl1`–`tgl2` = 1–28 Feb 2026 dan 1–30 Jun 2026.
- Tingkatan cadangan: (1) Kab. Jombang, (2) kabupaten terdekat (Kab. Mojokerto, Kab. Kediri), (3) rata-rata Jawa Timur. Tingkatan dipakai = tingkatan pertama yang berisi.
- Semua harga terlapor dalam bulan itu diambil, lalu diringkas per bulan dengan median.

**Hasil (eceran, Rp/kg)**

| Varian | Periode | Tingkatan dipakai | Baris | Median | Min–maks |
|---|---|---|---|---|---|
| Gurami (acuan) | Feb 2026 | 1 Kab. Jombang | 4 | 40.000 | 40.000–40.000 |
| Gurami (acuan) | Jun 2026 | 1 Kab. Jombang | 4 | 50.000 | 45.000–55.000 |
| Gurame (Size Besar) | Feb 2026 | kosong di semua tingkatan | 0 | kosong | kosong |
| Gurame (Size Besar) | Jun 2026 | 3 Jawa Timur (tingkat 1–2 kosong) | 1 | 48.000 | 48.000 (Kota Kediri) |
| Gurame (Size Kecil) | Feb 2026 | kosong di semua tingkatan | 0 | kosong | kosong |
| Gurame (Size Kecil) | Jun 2026 | 3 Jawa Timur (tingkat 1–2 kosong) | 2 | 45.000 | 40.000–50.000 (Kota Madiun) |

Sebagai konteks, Gurami tingkat Jawa Timur juga disimpan di file raw: median Februari 40.000 (143 baris, 33 kota/kabupaten) dan Juni 45.000 (197 baris, 30 kota/kabupaten).

**Catatan dan keterbatasan**
- Angka FishInfo adalah "Harga Rata-Rata" yang sudah dirata-rata oleh FishInfo (bukan harga satu transaksi). Median di ringkasan adalah median dari angka-angka rata-rata itu.
- Harga FishInfo adalah harga eceran di pasar, sedangkan harga UMKM adalah harga jual pembudidaya (bisa termasuk biaya COD/ongkir). Perbandingan di P2 hanya untuk melihat arah harga, bukan menilai harga UMKM benar atau salah.
- Kueri per bulan tidak menampilkan tanggal dan pasar. Untuk Kab. Jombang, minggu dan pasar setiap baris diketahui dari kueri per minggu per pasar (satu pasar per minggu, kolom `tanggal_mulai`, `tanggal_sampai`, `pasar`). Untuk Jawa Timur, tanggal dan pasar per baris tidak diketahui.
- Kab. Jombang hanya punya 4 baris per bulan. Median Juni 50.000 adalah nilai tengah antara 45.000 dan 55.000, jadi harus dibaca bersama min–maks.
- Data Jawa Timur Juni memuat banyak baris dengan kota dan harga yang sama (misalnya Kab. Bondowoso 45.000 sebanyak 28 baris, Kota Mojokerto 40.000 sebanyak 22 baris). Tidak bisa dipastikan apakah itu duplikat atau laporan yang berbeda, jadi semua disimpan apa adanya.
- FishInfo tidak menjelaskan batas ukuran "Size Besar" dan "Size Kecil", sehingga kedua varian hanya pembanding dan tidak dipakai untuk mencocokkan ukuran UMKM (3–4 ekor/kg).
- Data diakses 28 Nov 2026. Data di situs bisa berubah setelah tanggal itu.

### Harga gurami FishInfo Kab. Jombang per bulan (Januari 2024–November 2026)

**File**
- `data/external/fishinfo_jombang_bulanan_raw.csv`: 150 baris, satu baris per harga terlapor, lengkap dengan pasar, minggu, URL kueri, filter, dan tanggal akses.
- `data/external/fishinfo_jombang_bulanan_ringkasan.csv`: 35 baris, satu baris per bulan (jumlah baris, median, min, maks, URL kueri bulanan).
- File 28 Nov (`fishinfo_harga_gurami_raw.csv` dan `fishinfo_harga_gurami_ringkasan.csv`) yang dibaca P2 tidak diubah.

**Cara pengambilan**
- Halaman dan tabel sama dengan pengambilan 28 Nov, diakses 5 Des 2026 lewat browser.
- Filter: `ikan=616` (Gurami), `jenis=0` (eceran), `kota=3517` (Kab. Jombang). Hanya tingkatan Kab. Jombang, karena semua 35 bulan berisi, jadi tingkatan cadangan tidak diperlukan. Varian Size Besar dan Size Kecil tidak diambil.
- Kueri per bulan (`pasar=null`, tanggal 1 sampai akhir bulan) untuk jumlah baris dan ringkasan. Pasar dan minggu setiap baris diketahui dari kueri per pasar (14 kode pasar Kab. Jombang di daftar FishInfo), lalu per minggu (tanggal 1–7, 8–14, 15–21, 22–28, dan 29 sampai akhir bulan).
- Semua harga terlapor dalam satu bulan diringkas dengan median.
- Pemeriksaan: jumlah baris kueri bulanan sama dengan jumlah baris kueri per minggu per pasar di 34 dari 35 bulan. Oktober 2024 punya 6 baris di kueri bulanan, tetapi hanya 5 yang ditemukan per pasar; baris keenam (40.000) disimpan dengan pasar kosong dan rentang satu bulan, dan dijelaskan di kolom `keterangan`. Angka Februari dan Juni 2026 sama dengan hasil 28 Nov.

**Hasil (median per bulan, Rp ribu/kg)**

| Tahun | Jan | Feb | Mar | Apr | Mei | Jun | Jul | Agu | Sep | Okt | Nov | Des |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024 | 45 | 45 | 45 | 45 | 40 | 41 | 40 | 40 | 40 | 40 | 40 | 40 |
| 2025 | 40 | 40 | 40 | 40 | 42,5 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| 2026 | 40 | 40 | 45 | 45 | 45 | 50 | 45 | 45 | 45 | 45 | 45 | belum ada |

Rentang min–maks per tahun: 2024 40.000–45.000, 2025 34.000–45.000 (34.000 di Juli dan Agustus), 2026 40.000–55.000.

**Dipakai untuk:** jangkar harga data demo web pada bulan yang tidak punya data buku (`docs/kamus_data.md` bagian 4.7). Februari dan Juni 2026 memakai median buku; Desember 2026 belum ada di FishInfo dan memakai perkiraan UMKM (jawaban 16 Nov, 45.000–50.000, diambil 47.500). Data ini tidak dipakai di analisis P1–P6.

**Catatan dan keterbatasan**
- Angkanya kebanyakan bulat (40.000 atau 45.000) dan hanya ada 3–6 baris per bulan, satu pasar per minggu. Median per bulan kasar: perubahan 5.000 bisa berasal dari satu atau dua pasar.
- Pasar yang melapor berganti tiap minggu, jadi beda antarbulan bisa sebagian disebabkan oleh beda pasar.
- Beberapa nama pasar punya lebih dari satu kode (Citra Niaga 168, 228, 362; Cukir 171, 361; Ngoro 173, 363). Kodenya tercatat di URL.
- Sama dengan data 28 Nov: harga eceran pasar, bukan harga pembudidaya, dan angkanya sudah dirata-rata oleh FishInfo.
- Efek hari raya pada harga lemah: bulan puasa dan Lebaran 2024 sama dengan Januari–Februari 2024, dan 2025 hanya naik kecil di Mei.
- Data diakses 5 Des 2026. Data di situs bisa berubah setelah tanggal itu.

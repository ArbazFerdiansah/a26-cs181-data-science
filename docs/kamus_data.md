# Kamus Data – Data Science A26-CS181

> Status: bagian 1–3 **disepakati** dengan tim FS dan AE (21 November 2026, weekly meeting tim). Perubahan 28 November 2026 (empat kolom baru tabel produk dan label `sintetis`) dan bagian 6 perlu dikabarkan ulang ke FS dan AE. Bagian 4 (data demo web) **ditentukan tim DS pada 3 Desember 2026 atas permintaan tim FS**, direvisi 5 Desember 2026 (rentang 3 tahun, jangkar harga per bulan, kolom `url_foto` dihapus, asumsi generator dan jadwal menjalankan generator di bagian 4.7), dan belum dikonfirmasi FS/AE. Bagian 5, 7, dan 8 menjelaskan file pendukung. Bagian 9 (data chatbot) mengikuti format yang **disetujui tim AE pada 5 Desember 2026**; penerimaan file oleh AE belum dikonfirmasi. Bagian 10 menjelaskan model prediksi permintaan dan file keluarannya (data contoh) yang dibaca dasbor DS.

## 1. Aturan umum file
| Aturan | Ketentuan |
|---|---|
| Format | CSV, encoding UTF-8, pemisah kolom koma, baris pertama berisi nama kolom |
| Angka desimal | Titik (contoh: `5.01`). Berat data asli hingga 3 angka desimal sesuai tulisan di buku; berat data demo web selalu 2 angka desimal (batas form web) |
| Pemisah ribuan | Tidak ada (contoh: `199000`) |
| Tanggal dan waktu | Tanggal `YYYY-MM-DD`; periode bulanan `YYYY-MM`; waktu ISO 8601 dengan zona waktu (contoh `2026-02-21T08:30:00+07:00`) |
| Nilai kosong | Sel kosong = **tidak tercatat di sumber**, bukan nol |
| Nama kolom | huruf kecil, kata dipisah garis bawah, satuan sebagai akhiran (`_kg`, `_rp`) |
| Label sumber | Setiap tabel data UMKM dan data sintetis punya kolom `sumber_data` berisi `asli` atau `sintetis`. Data eksternal (bagian 8) memakai kolom `sumber` berisi nama situs |
| Pemeriksaan | Nama dan tipe kolom setiap file bisa diperiksa dengan fungsi `cek_kolom` di notebook (bagian Pemeriksaan Ketepatan dan Data untuk Tim Lain) |

## 2. Tabel `penjualan` (`penjualan_asli.csv`)
Satu baris = satu transaksi penjualan dari buku UMKM.

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `id_penjualan` | teks | – | `PJ001` | ID unik transaksi |
| `periode` | teks | `YYYY-MM` | `2026-02` | Bulan transaksi (buku tidak mencatat tanggal) |
| `jumlah_ekor` | bilangan bulat | ekor | `19` | Jumlah ikan terjual |
| `berat_kg` | desimal (hingga 3 angka) | kg | `5.01` | Berat ikan terjual |
| `uang_masuk_rp` | bilangan bulat | Rupiah | `199000` | Uang yang diterima, sudah dikurangi potongan harga jika ada |
| `harga_per_kg_rp` | bilangan bulat | Rp/kg | – | Kosong di data asli (tidak dicatat). Dihitung saat cleaning sebagai `uang_masuk_rp ÷ berat_kg` |
| `cara_pengambilan` | teks | – | – | `lokasi`, `cod`, atau `antar`. Kosong di data asli (tidak dicatat) |
| `sumber_data` | teks | – | `asli` | `asli` atau `sintetis` |
| `ref_sumber` | teks | – | `buku hal. 1 baris 1` | Rujukan ke halaman dan baris buku |

## 3. Tabel `produk` (`produk_asli.csv`)
Satu baris = informasi produk gurami konsumsi menurut jawaban UMKM, **keadaan per `tanggal_update` (27 Nov 2026)**. Tabel ini bukan catatan stok terkini; stok di data demo web dicatat di tabel `mutasi_stok` (bagian 4.4).

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `ukuran_ekor_per_kg_min` | bilangan bulat | ekor/kg | `3` | Ukuran ikan yang biasa dijual (batas bawah) |
| `ukuran_ekor_per_kg_max` | bilangan bulat | ekor/kg | `4` | Ukuran ikan yang biasa dijual (batas atas) |
| `harga_per_kg_rp` | bilangan bulat | Rp/kg | `38000` | Harga saat ini (perkiraan UMKM, 16 Nov 2026) |
| `harga_musim_ramai_min_rp` | bilangan bulat | Rp/kg | `45000` | Perkiraan harga saat musim ramai (batas bawah) |
| `harga_musim_ramai_max_rp` | bilangan bulat | Rp/kg | `50000` | Perkiraan harga saat musim ramai (batas atas) |
| `waktu_tersedia` | teks | – | `menjelang hari-hari istimewa …` | Waktu ikan biasanya tersedia untuk dijual |
| `status_ketersediaan` | teks | – | `habis` | `tersedia` atau `habis`. **Keadaan per 27 Nov 2026**: stok layak jual tahun ini sudah habis (jawaban UMKM 27 Nov) |
| `tersedia_kembali` | teks | `YYYY-MM` | `2027-01` | **Perkiraan** pemilik kapan ikan tersedia lagi (tahun baru 2027), bukan kepastian. Kosong jika `status_ketersediaan = tersedia` |
| `cara_pengambilan_tersedia` | teks | – | `lokasi;cod;antar` | Cara pengambilan yang ditawarkan UMKM, dipisah titik koma. Nilai: `lokasi` (datang ke lokasi), `cod`, `antar` (diantar ke rumah). Bukan cara pengambilan per transaksi (lihat `penjualan.cara_pengambilan`) |
| `catatan_harga` | teks | – | `Harga mengikuti harga pasar gurami; …` | Keterangan harga dari UMKM: harga mengikuti harga pasar gurami; COD atau diantar dikenakan biaya tambahan (besarannya tidak disebutkan UMKM) |
| `tanggal_update` | tanggal | `YYYY-MM-DD` | `2026-11-27` | Tanggal jawaban UMKM terakhir yang dipakai di baris ini |
| `sumber_data` | teks | – | `asli` | `asli` atau `sintetis` |
| `ref_sumber` | teks | – | `jawaban UMKM melalui PIC tim: 16 Nov 2026 (…); 27 Nov 2026 (…)` | Asal informasi, per tanggal jawaban |

**Perubahan 28 Nov 2026.** Ditambah empat kolom (`status_ketersediaan`, `tersedia_kembali`, `cara_pengambilan_tersedia`, `catatan_harga`). `tanggal_update` diganti dari `2026-11-16` menjadi `2026-11-27` karena baris ini sekarang memuat jawaban 27 Nov. `ref_sumber` diganti agar menyebut kedua jawaban: 16 Nov (ukuran, harga, waktu tersedia, cara pengambilan, biaya COD/antar) dan 27 Nov (status ketersediaan, tersedia kembali, harga mengikuti harga pasar). Kapasitas panen tidak dimasukkan ke tabel ini.

## 4. Data demo web (sintetis, `data/sintetis/`, dibuat dengan `src/buat_sintetis.py`)
Format data contoh untuk web demo tim Full-stack. **Format ditentukan tim DS pada 3 Desember 2026** atas permintaan tim FS ("tim DS kasih formatnya aja, biar web/API ngikutin"). Arahan instruktur: web adalah demo untuk gambaran UMKM, bukan produk akhir, sehingga datanya boleh sintetis asalkan diberi label dan mengikuti karakteristik data asli.

**Penting:**
- **Seluruh baris adalah data sintetis** (`sumber_data = sintetis`) dan nama pembeli fiktif. Data asli buku tidak dimuat ke web karena tidak punya tanggal transaksi, 10 transaksi tidak punya berat atau ekor (keduanya wajib di web), 3 berat memakai 3 angka desimal (web maksimal 2), dan 3 transaksi memakai potongan harga (uang ≠ berat × harga).
- **Angka per bulan di data demo adalah contoh, bukan catatan asli.** Rentangnya 3 tahun (bagian 4.7). Tahun sebelum 2026 sama sekali tidak punya catatan UMKM: pola panennya diulang dari jawaban UMKM dan harganya mengikuti FishInfo Kab. Jombang. Februari dan Juni 2026 di data demo berbeda dengan buku (misalnya jumlah transaksi Februari demo lebih sedikit dari buku, 30). Panen Desember dan penjualan Januari dari sisa panen itu adalah asumsi demo, padahal menurut UMKM stok 2026 habis setelah Juni dan baru ada lagi tahun baru 2027. Angka data demo tidak boleh dibandingkan atau ditampilkan sebagai angka yang sama dengan hasil analisis maupun file indikator (bagian 7).
- Berat di data demo selalu **2 angka desimal** (batas form web). Waktu memakai format ISO 8601 dengan zona waktu, contoh `2026-02-21T08:30:00+07:00`. Tidak ada tanggal setelah `tanggal_akhir`.
- Web perlu menampilkan penanda "data contoh" saat demo (bagian tim FS).
- Data dimuat FS langsung ke database (seed), karena form mutasi stok di web tidak punya input tanggal.

Keterangan kolom **Diisi oleh**: *form* = diisi pengguna di form web; *sistem* = dibuat otomatis oleh web (di CSV dipakai untuk pengecekan, FS boleh menghitung ulang); *DS* = tambahan tim DS, tidak ada di prototipe maupun web.

### 4.1 `produk_toko.csv` (1 baris, pengaturan produk dan toko)
| Kolom | Tipe | Wajib | Diisi oleh | Nilai demo | Dasar |
|---|---|---|---|---|---|
| `nama_produk` | teks | ya | form | `Ikan Gurame Segar` | prototipe Produk & Toko |
| `deskripsi` | teks | tidak | form | `Gurame konsumsi dari kolam sendiri` | contoh |
| `harga_per_kg_rp` | bilangan bulat > 0 | ya | form | `47500` | di dalam perkiraan harga Tahun Baru 45.000–50.000 (jawaban UMKM 16 Nov) |
| `rata_ikan_per_kg` | desimal (1 angka) | ya | form | `3.9` | ukuran agregat Juni di buku 3,9 ekor/kg; klaim UMKM 3–4 ekor/kg |
| `minimal_pemesanan_kg` | desimal (2 angka) | ya | form | `1.00` | contoh; transaksi < 1 kg tetap boleh dicatat admin |
| `batas_stok_menipis_kg` | desimal (2 angka) | ya | form | `10.00` | contoh (prototipe), bukan dari UMKM |
| `nomor_whatsapp` | angka, awalan `62` | ya | form | `6281234567890` | contoh, **bukan nomor PIC** |
| `alamat` | teks | tidak | form | `Kabupaten Jombang, Jawa Timur` | informasi PIC tim, tanpa alamat lengkap |
| `jam_operasional` | teks | tidak | form | `Senin–Minggu, 07.00–17.00 WIB` | contoh, tidak pernah disebut UMKM |
| `tanggal_update` | tanggal | ya | sistem | = `tanggal_akhir` | – |
| `sumber_data` | teks | ya | DS | `sintetis` | – |
| `ref_sumber` | teks | ya | DS | asal tiap nilai (jawaban UMKM, data buku, atau contoh) | pola bagian 3 |

Foto produk tidak termasuk data demo: admin mengunggah foto sendiri dari perangkatnya lewat web (keputusan 5 Des 2026), jadi file ini tidak punya kolom foto.

Status `habis` dan perkiraan tersedia kembali `2027-01` tetap hanya ada di `produk_asli.csv` (bagian 3) untuk analisis, dan **tidak dipakai chatbot** karena bertentangan dengan stok data demo. Data produk untuk chatbot tim AI Engineer (`data/sintetis/chatbot/pengetahuan_produk.csv`, dibuat `src/buat_pengetahuan_produk.py`) diambil dari file ini dan saldo stok terakhir `mutasi_stok.csv` (berlabel `sintetis`), ditambah fakta dari jawaban UMKM (berlabel `asli`), supaya jawaban chatbot sama dengan web demo (keputusan 5 Des 2026). Saat demo, harga dan stok diambil chatbot dari API tim FS, bukan dari file.

### 4.2 `panen.csv`
Satu baris = satu kegiatan panen dari satu kolam budidaya. Panen **tidak otomatis menambah stok**; stok bertambah lewat mutasi `masuk`.

| Kolom | Tipe | Wajib | Diisi oleh | Contoh / nilai |
|---|---|---|---|---|
| `id_panen` | teks | ya | sistem | `PN001` |
| `tanggal_panen` | tanggal | ya | form | `2026-02-14` |
| `kolam` | teks (maks. 120 karakter) | opsional di web, **selalu diisi di data demo** | form | `Kolam Budidaya 1` sampai `Kolam Budidaya 5` |
| `jumlah_ekor` | bilangan bulat ≥ 1 | ya | form | `190` |
| `berat_kg` | desimal (2 angka) ≥ 0.01 | ya | form | `47.50` |
| `catatan` | teks (maks. 1000 karakter) | tidak | form | `170 ekor layak jual, 20 dikembalikan ke kolam budidaya` |
| `sumber_data` | teks | ya | DS | `sintetis` |

### 4.3 `transaksi.csv`
| Kolom | Tipe | Wajib | Diisi oleh | Contoh / nilai |
|---|---|---|---|---|
| `id_transaksi` | teks | ya | sistem | `TRX0001` |
| `tanggal_transaksi` | tanggal | ya | form | `2026-02-21` |
| `waktu_dicatat` | waktu ISO 8601 | ya | sistem | `2026-02-21T08:30:00+07:00` |
| `nama_pembeli` | teks (maks. 120 karakter), **fiktif** | tidak | form | `Pembeli 07` |
| `berat_kg` | desimal (2 angka) ≥ 0.01 | ya | form | `2.00` |
| `jumlah_ekor` | bilangan bulat ≥ 1 | ya | form | `8` |
| `harga_per_kg_rp` | bilangan bulat ≥ 1 | ya | form (bawaan harga produk, boleh diubah) | `45000` |
| `total_rp` | bilangan bulat = pembulatan `berat_kg × harga_per_kg_rp` | ya | sistem | `90000` |
| `metode_pengambilan` | `lokasi` / `cod` / `antar` | ya | form | `cod` |
| `status` | `selesai` / `dibatalkan` | ya | form | `selesai` |
| `alasan_pembatalan` | teks (maks. 500 karakter) | wajib jika `dibatalkan` | form | `Salah memasukkan berat` |
| `waktu_dibatalkan` | waktu ISO 8601 | wajib jika `dibatalkan` | sistem | `2026-02-21T09:00:00+07:00` |
| `catatan` | teks (maks. 1000 karakter) | tidak | form | `Gurame dibersihkan` |
| `sumber_data` | teks | ya | DS | `sintetis` |

### 4.4 `mutasi_stok.csv`
Satu baris = satu perubahan stok di kolam penjualan (stok siap jual).

| Kolom | Tipe | Wajib | Diisi oleh | Contoh / nilai |
|---|---|---|---|---|
| `id_mutasi` | teks | ya | sistem | `MS0001` |
| `waktu` | waktu ISO 8601 | ya | sistem | `2026-02-21T08:30:00+07:00` |
| `jenis` | `masuk` / `terjual` / `kematian` / `koreksi` / `batal_transaksi` | ya | form atau sistem | `terjual` |
| `perubahan_kg` | desimal (2 angka), bertanda | ya | form atau sistem | `-2.00` |
| `perubahan_ekor` | bilangan bulat, bertanda | ya | form atau sistem | `-8` |
| `saldo_kg` | desimal (2 angka) ≥ 0 | ya | sistem | `21.50` |
| `saldo_ekor` | bilangan bulat ≥ 0 | ya | sistem | `86` |
| `id_referensi` | teks | wajib untuk `terjual` dan `batal_transaksi` (`TRX…`); untuk `masuk` berisi `PN…` (tambahan DS) | sistem / DS | `TRX0001`, `PN001` |
| `keterangan` | teks (maks. 500 karakter) | wajib untuk `koreksi` | form atau sistem | `Hasil sortir panen Kolam Budidaya 1 — 14 Feb 2026` |
| `admin` | teks | ya | sistem | `Pemilik` |
| `sumber_data` | teks | ya | DS | `sintetis` |

Tanda per jenis: `masuk` (+kg, +ekor), `terjual` (−), `kematian` (−, minimal 1 ekor dan 0,01 kg), `koreksi` (boleh + atau −, tidak boleh keduanya 0), `batal_transaksi` (kebalikan persis mutasi `terjual` transaksinya).

### 4.5 Padanan nilai dengan web
| Kolom | Nilai di CSV | Nilai di web |
|---|---|---|
| `metode_pengambilan` | `lokasi` / `cod` / `antar` | `pickup_at_store` / `cod` / `deliver` |
| `status` | `selesai` / `dibatalkan` | `completed` / `voided` |
| `jenis` (mutasi) | `masuk` / `terjual` / `kematian` / `koreksi` / `batal_transaksi` | `restock` / `sale` / `mortality` / `correction` / `void_reversal` |

Nilai `lokasi` / `cod` / `antar` sama dengan kolom `cara_pengambilan` di data asli (bagian 2). Di data asli kolom itu kosong, jadi proporsi metode di data demo adalah asumsi.

### 4.6 Aturan antar tabel
1. Setiap transaksi, termasuk yang dibatalkan, punya tepat satu mutasi `terjual` dengan angka yang sama dan waktu = `waktu_dicatat`.
2. Transaksi yang dibatalkan juga punya tepat satu mutasi `batal_transaksi` pada `waktu_dibatalkan`, tidak dihitung sebagai kas masuk, dan tidak boleh dibatalkan dua kali.
3. Mutasi `masuk` merujuk `id_panen`, tanggalnya ≥ `tanggal_panen`, dan total masuk per panen ≤ hasil panen (ekor dan kg).
4. Saldo = saldo sebelumnya + perubahan, diurutkan menurut waktu dan dimulai dari 0. Saldo tidak pernah di bawah nol, dan transaksi tidak boleh melebihi saldo.
5. Setiap kolam budidaya dipanen paling banyak satu kali per tahun kalender, dengan jarak minimal ±330 hari dari panen sebelumnya di kolam yang sama (**asumsi**). Satu siklus berisi 1–3 baris panen, dengan total ±200 ekor × tingkat hidup. Total panen ≤ ±1.000 ekor per tahun kalender.
6. Panen terjadi sebelum periode penjualannya. Dalam setiap 30 hari bergulir paling banyak 42 transaksi dan ±345 ekor terjual (kepadatan bulan ramai di buku).
7. Saldo 0 boleh berlangsung lama (stok habis).
8. Semua tanggal berada dalam [`tanggal_akhir` − 3 tahun + 1 hari, `tanggal_akhir`], contohnya 24 Des 2023 sampai 23 Des 2026.

### 4.7 Parameter generator (bukan kolom CSV)
| Parameter | Nilai | Dasar |
|---|---|---|
| `tanggal_akhir` | data final: 23 Des 2026 (aturan awal: 1 hari sebelum data dimuat atau dipakai demo) | aturan awal: form web menolak tanggal masa depan; "Hari Ini" dibiarkan kosong untuk input langsung saat demo |
| Rentang `tanggal_akhir` yang valid | 15–31 Desember 2026; di luar rentang itu atau format tanggal salah, generator berhenti dengan pesan error | batas bawah: Kolam Budidaya 4–5 dipanen awal Desember, lalu perlu beberapa hari penjualan menjelang Tahun Baru agar stok turun ke saldo akhir ±20–30 kg tanpa melewati batas 30 hari (aturan 4.6 no. 6). Batas atas: Januari 2027 belum punya jangkar harga dan kalender hari raya 2027 belum ada di bagian 4.8 |
| Jadwal menjalankan generator | sekali, seed 2026 dan `tanggal_akhir` 23 Des 2026. Data final ini sudah diserahkan ke tim FS dan AE dan tidak dijalankan ulang, termasuk untuk demo ke UMKM 24–31 Des 2026 | semua tim memakai data yang sama; seed dan tanggal yang sama menghasilkan file yang sama |
| Rentang | 3 tahun sampai `tanggal_akhir` (contoh 24 Des 2023 – 23 Des 2026) | keputusan DS 5 Des 2026: tren bulanan di web menampilkan periode ramai dan sepi serta beda antartahun (hari raya maju ±11 hari per tahun, harga pasar per tahun berbeda). Jumlah baris tetap mengikuti kapasitas, bukan ditambah |
| Saldo awal / akhir | 0 / ±20–30 kg (±80–115 ekor) | saldo akhir di atas batas stok menipis 10 kg |
| Kapasitas | ≤ ±1.000 ekor per tahun kalender; tiap kolam budidaya sekali per tahun kalender, jarak ≥ ±330 hari | jawaban UMKM 27 Nov no. 3 ("dalam 1 tahun maksimal ±1.000 ekor"); jarak ±330 hari **asumsi** (keputusan 5 Des), karena hari raya maju ±11 hari per tahun sehingga aturan "sekali per 365 hari" tidak bisa dipenuhi tanpa menjauhkan panen dari hari raya |
| Pembagian kolam (setiap tahun) | puasa dan Idul Fitri: Kolam Budidaya 1–2; Idul Adha: Kolam Budidaya 3; menjelang Tahun Baru berikutnya: Kolam Budidaya 4–5 | jawaban UMKM 27 Nov (5 kolam budidaya, panen bergiliran, 1 kali per tahun); keputusan tim 3 Des; pola yang sama setiap tahun = **asumsi** (5 Des) |
| Tingkat hidup | 80–95% | sintasan standar 85–95% (SNI 01-7241-2006, dikutip sekunder) dan sintasan realisasi 80% (Aditya & Latuconsina, 2023, Instalasi Perikanan Budidaya Pandaan); rujukan lengkap di `docs/catatan_gathering.md` bagian 9 |
| Awal rentang sampai panen pertama | tanpa stok dan tanpa penjualan, saldo awal 0 (contoh: Desember 2023 sampai awal Maret 2024) | tidak ada panen Desember sebelum rentang |
| Januari (kecuali tahun pertama) | penjualan dari sisa panen Desember sebelumnya (Kolam Budidaya 4–5) | keputusan 5 Des 2026, menggantikan "Tahun Baru 2026 dikosongkan" (3 Des); **asumsi** demo |
| Juli–November setiap tahun | tanpa stok dan tanpa penjualan | jawaban UMKM 27 Nov no. 5 (stok 2026 habis setelah Juni); berlaku setiap tahun = **asumsi** |
| Lebar "menjelang" hari raya | 21 hari sebelum hari raya (**asumsi**); puasa dihitung sepanjang Ramadan | tidak ada keterangan UMKM |
| Jangkar harga per kg (per bulan) | (1) bulan yang punya data buku: median buku, Feb 2026 40.000 dan Jun 2026 45.464; (2) bulan lain: median FishInfo Kab. Jombang bulan itu (`data/external/fishinfo_jombang_bulanan_ringkasan.csv`), misalnya Feb 2024 45.000, Jun 2025 40.000, Mar–Apr 2026 45.000; (3) Des 2026 (belum ada di FishInfo): 47.500. Efek hari raya tidak ditambahkan di luar aturan ini. Bulan tanpa jangkar dari ketiga aturan ini membuat generator berhenti dengan pesan error | median buku (Jun 45.463,5 dibulatkan); jawaban UMKM 27 Nov no. 2 (harga jual mengikuti harga pasar); FishInfo diakses 5 Des 2026 (`docs/catatan_gathering.md` bagian 9); perkiraan Tahun Baru 45.000–50.000 (jawaban UMKM 16 Nov). Efek hari raya lemah di FishInfo dan P3 (keputusan 5 Des) |
| Harga per transaksi | −5% sampai +25% dari jangkar, sebagian besar sama dengan jangkar | sebaran harga di buku |
| Berat per transaksi | 0,31–8 kg, median ±2 kg, 2 angka desimal | buku 2026; dianggap sama setiap tahun (**asumsi**) |
| Ukuran ikan per transaksi | ±2,5–6,7 ekor/kg, median ±4 | buku 2026; dianggap sama setiap tahun (**asumsi**) |
| Volume per tahun | tanpa tren naik atau turun; beda antartahun hanya dari tingkat hidup 80–95% | tidak ada data pertumbuhan usaha (**asumsi**) |
| Hari tanpa penjualan | (1) hari Idul Fitri dan Idul Adha tidak ada penjualan (**asumsi**); (2) di luar hari raya, setiap hari dalam periode penjualan berpeluang 35% tanpa penjualan (**asumsi**); (3) Juli–November tanpa penjualan (baris di atas) | notulensi: "penjualan tidak dapat dilakukan setiap hari"; besaran peluang tidak ada di data UMKM |
| Bobot hari ramai | pengali peluang penjualan harian: Ramadan ×1,3, menjelang Idul Fitri ×1,6, menjelang Idul Adha ×1,6, menjelang Tahun Baru ×1,8 (**asumsi**). Bobot hanya menggeser waktu penjualan; total yang terjual tetap mengikuti stok panen | wawancara 23 Okt 2026 dan jawaban UMKM 16 Nov (penjualan ramai di waktu tertentu); besaran pengali tidak ada di data UMKM. Efeknya dibuat kecil karena efek hari raya lemah di FishInfo dan P3 |
| Proporsi metode pengambilan | lokasi 60%, COD 25%, antar 15% (**asumsi**) | cara pengambilan tidak dicatat di buku; jawaban UMKM 16 Nov: bisa diambil di lokasi, COD, atau diantar |
| Harga COD/antar dan pembulatan | transaksi COD/antar: 70% memakai harga jangkar ×(1,05–1,25) sebagai ganti biaya tambahan, 30% sama dengan jangkar; transaksi lokasi: 15% memakai jangkar ×(0,95–1,25), sisanya sama dengan jangkar. Harga yang berbeda dari jangkar dibulatkan ke Rp500 terdekat lalu dijaga di dalam −5% sampai +25% (**asumsi**) | jawaban UMKM 16 Nov (COD dan antar dikenai biaya tambahan, besarannya tidak disebutkan); 4 transaksi Februari jauh di atas harga umum (P2) |
| Transaksi dibatalkan | 3% transaksi (**asumsi**), dibatalkan pada hari yang sama 5–90 menit setelah dicatat, dengan alasan contoh | fitur pembatalan di web; tidak ada data UMKM |
| Ikan dikembalikan ke kolam budidaya | 25% baris panen (yang ≥ 20 ekor) mengembalikan 5–12% ekornya ke kolam budidaya, dicatat di kolom `catatan`; hanya sisanya yang masuk stok (**asumsi**) | sortir panen (alur Panen ke Stok di prototipe); besaran tidak ada di data UMKM |
| Satu siklus panen | 1–3 baris panen per kolam, berjarak 1–3 hari, dan seluruh baris satu siklus selesai dalam ≤ 7 hari (**asumsi**). Ukuran ikan hasil panen 3,4–4,6 ekor/kg (**asumsi**, sekitar median buku ±4) | panen bergiliran (jawaban UMKM 27 Nov); lama panen tidak disebutkan UMKM |
| Waktu panen dan stok habis | Kolam Budidaya 1–2: 6–9 hari sebelum 1 Ramadan (kolam kedua 0–2 hari setelah kolam pertama); Kolam Budidaya 3: 1–3 hari sebelum masa menjelang Idul Adha; Kolam Budidaya 4–5: 1–3 Desember (+0–2 hari). Sisa stok puasa saat panen Kolam Budidaya 3: 0–10%. Stok habis 20–30 Juni dan 20–31 Januari (**asumsi**) | pola panen dari jawaban UMKM 27 Nov; tanggal persisnya tidak disebutkan UMKM |
| Kematian dan koreksi di kolam penjualan | kematian: 1–3 ekor, sekali di periode puasa dan sekali di periode Desember–Januari (berat mengikuti rata-rata berat stok saat itu); koreksi: sekali per tahun di periode Idul Adha, ±1–2 ekor dan ±0,10–0,30 kg; saat stok dihabiskan (Juni dan Januari) sisa selisih timbang atau hitung dirapikan dengan satu koreksi negatif (**asumsi**) | tidak ada data UMKM; jenis mutasi mengikuti web |
| Nama pembeli dan catatan | nama fiktif `Pembeli 01`–`Pembeli 60`, 20% transaksi tanpa nama; 8% transaksi punya catatan contoh (**asumsi**) | nama asli pembeli tidak dipakai (bagian 4.3) |
| Nama admin | `Pemilik` | – |

Contoh pola per tahun (`tanggal_akhir` 23 Des 2026). Tanggal panen adalah contoh; aturannya ada di tabel di atas dan bagian 4.6.

| Tahun | Januari | Kolam Budidaya 1–2 (puasa) | Kolam Budidaya 3 (Idul Adha) | Juli–November | Kolam Budidaya 4–5 (Tahun Baru) |
|---|---|---|---|---|---|
| 2024 | kosong (saldo awal 0, Desember 2023 juga kosong) | ±4 Mar (1 Ramadan 12 Mar) | ±25 Mei (Idul Adha 17 Jun) | tanpa stok | awal Desember |
| 2025 | penjualan dari sisa panen Desember 2024 | ±21 Feb (1 Ramadan 1 Mar) | ±14 Mei (Idul Adha 6 Jun) | tanpa stok | awal Desember |
| 2026 | penjualan dari sisa panen Desember 2025 | ±12 Feb (1 Ramadan 19 Feb) | ±4 Mei (Idul Adha 27 Mei) | tanpa stok | awal Desember, stok akhir ±20–30 kg |

Perkiraan: ±900 ekor dipanen dan ±90 transaksi per tahun; total ±255–295 transaksi, ±300–350 mutasi stok, dan 25–35 baris panen (dicek pada seed 1–12 dengan `tanggal_akhir` 15, 23, dan 31 Des 2026). Seed 2026 dengan `tanggal_akhir` 23 Des 2026 menghasilkan 276 transaksi, 324 mutasi stok, dan 33 baris panen. Jumlah mutasi hanya sedikit di atas jumlah transaksi karena setiap transaksi punya satu mutasi `terjual`, ditambah mutasi `masuk` per panen dan beberapa `batal_transaksi`, `kematian`, dan `koreksi`.

**Data final.** Generator dijalankan sekali dengan seed 2026 dan `tanggal_akhir` 23 Des 2026. Hasilnya sudah diserahkan ke tim FS dan AE dan tidak dijalankan ulang. Hasil run diperiksa di notebook (bagian Pemeriksaan Data Demo Web).

### 4.8 `kalender_musim` (tabel di generator)
| `nama_periode` | `tanggal_mulai` | `tanggal_selesai` | `sumber_kalender` | `disebut_oleh` |
|---|---|---|---|---|
| Menjelang Tahun Baru 2024 (awal rentang, kosong) | 2023-12-11 | 2023-12-31 | kalender Masehi, 21 hari (asumsi) | wawancara 23 Okt 2026, jawaban UMKM 16 Nov |
| Ramadan 1445 H | 2024-03-12 | 2024-04-09 | penetapan pemerintah (sidang isbat) | wawancara 23 Okt 2026 ("buat sahur atau buka") |
| Menjelang Idul Fitri | 2024-03-20 | 2024-04-09 | 21 hari sebelum Idul Fitri (asumsi) | jawaban UMKM 16 Nov |
| Idul Fitri 1445 H | 2024-04-10 | 2024-04-10 | penetapan pemerintah | jawaban UMKM 16 Nov |
| Menjelang Idul Adha | 2024-05-27 | 2024-06-16 | 21 hari sebelum Idul Adha (asumsi) | jawaban UMKM 16 Nov |
| Idul Adha 1445 H | 2024-06-17 | 2024-06-17 | penetapan pemerintah | jawaban UMKM 16 Nov |
| Menjelang Tahun Baru 2025 | 2024-12-11 | 2024-12-31 | kalender Masehi, 21 hari (asumsi) | wawancara 23 Okt 2026, jawaban UMKM 16 Nov |
| Ramadan 1446 H | 2025-03-01 | 2025-03-30 | penetapan pemerintah (sidang isbat) | wawancara 23 Okt 2026 ("buat sahur atau buka") |
| Menjelang Idul Fitri | 2025-03-10 | 2025-03-30 | 21 hari sebelum Idul Fitri (asumsi) | jawaban UMKM 16 Nov |
| Idul Fitri 1446 H | 2025-03-31 | 2025-03-31 | penetapan pemerintah | jawaban UMKM 16 Nov |
| Menjelang Idul Adha | 2025-05-16 | 2025-06-05 | 21 hari sebelum Idul Adha (asumsi) | jawaban UMKM 16 Nov |
| Idul Adha 1446 H | 2025-06-06 | 2025-06-06 | penetapan pemerintah | jawaban UMKM 16 Nov |
| Menjelang Tahun Baru 2026 | 2025-12-11 | 2025-12-31 | kalender Masehi, 21 hari (asumsi) | wawancara 23 Okt 2026, jawaban UMKM 16 Nov |
| Ramadan 1447 H | 2026-02-19 | 2026-03-20 | penetapan pemerintah (sidang isbat) | wawancara 23 Okt 2026 ("buat sahur atau buka") |
| Menjelang Idul Fitri | 2026-02-28 | 2026-03-20 | 21 hari sebelum Idul Fitri (asumsi) | jawaban UMKM 16 Nov |
| Idul Fitri 1447 H | 2026-03-21 | 2026-03-21 | penetapan pemerintah | jawaban UMKM 16 Nov |
| Menjelang Idul Adha | 2026-05-06 | 2026-05-26 | 21 hari sebelum Idul Adha (asumsi) | jawaban UMKM 16 Nov |
| Idul Adha 1447 H | 2026-05-27 | 2026-05-27 | penetapan pemerintah | jawaban UMKM 16 Nov |
| Menjelang Tahun Baru 2027 | 2026-12-11 | 2026-12-31 | kalender Masehi, 21 hari (asumsi) | wawancara 23 Okt 2026, jawaban UMKM 16 dan 27 Nov |

Sumber tanggal hari raya (penetapan pemerintah):
- 1 Ramadan 1445 H, Selasa 12 Maret 2024: Sekretariat Kabinet, "Pemerintah Tetapkan 1 Ramadan 1445H Jatuh pada Selasa 12 Maret 2024", https://setkab.go.id/pemerintah-tetapkan-1-ramadan-1445h-jatuh-pada-selasa-12-maret-2024/
- Idul Fitri 1445 H, Rabu 10 April 2024: Sekretariat Kabinet, "Gov't Declares that 1 Syawal 1445H Falls on Wednesday, April 10, 2024", https://setkab.go.id/en/govt-declares-that-1-syawal-1445h-falls-on-wednesday-april-10-2024/
- Idul Adha 1445 H, Senin 17 Juni 2024: NU Online, "Kemenag RI Tetapkan Idul Adha Jatuh pada Senin 17 Juni 2024", https://nu.or.id/nasional/kemenag-ri-tetapkan-idul-adha-jatuh-pada-senin-17-juni-2024-kcNR2
- 1 Ramadan 1446 H, Sabtu 1 Maret 2025: NU Online, "Pemerintah Tetapkan 1 Ramadhan 1446 H Jatuh pada 1 Maret 2025", https://nu.or.id/nasional/pemerintah-tetapkan-1-ramadhan-1446-h-jatuh-pada-1-maret-2025-gAdTE
- Idul Fitri 1446 H, Senin 31 Maret 2025: NU Online, "Pemerintah Tetapkan 1 Syawal 1446 H Jatuh pada Senin 31 Maret 2025", https://nu.or.id/nasional/pemerintah-tetapkan-1-syawal-1446-h-jatuh-pada-senin-31-maret-2025-dVBFP
- Idul Adha 1446 H, Jumat 6 Juni 2025: NU Online, "Pemerintah Tetapkan Idul Adha 1446 H Jatuh pada Jumat 6 Juni 2025 M", https://nu.or.id/nasional/pemerintah-tetapkan-idul-adha-1446-h-jatuh-pada-jumat-6-juni-2025-m-FaTXI
- 1 Ramadan 1447 H, Kamis 19 Februari 2026: NU Online, "Pemerintah Tetapkan 1 Ramadhan 1447 H Jatuh Kamis, 19 Februari 2026", https://www.nu.or.id/nasional/pemerintah-tetapkan-1-ramadhan-1447-h-jatuh-kamis-19-februari-2026-hqQlG
- Idul Fitri 1447 H, Sabtu 21 Maret 2026: ANTARA Megapolitan, "Pemerintah resmi tetapkan Hari Raya Idul Fitri jatuh pada Sabtu 21 Maret 2026", https://megapolitan.antaranews.com/berita/515206/pemerintah-resmi-tetapkan-hari-raya-idul-fitri-jatuh-pada-sabtu-21-maret-2026
- Idul Adha 1447 H, 27 Mei 2026: InfoPublik, "Pemerintah Tetapkan Idul Adha 1447 H Jatuh pada 27 Mei 2026", https://infopublik.id/kategori/nasional-sosial-budaya/970512/pemerintah-tetapkan-idul-adha-1447-h-jatuh-pada-27-mei-2026

Hari raya tahun lain (misalnya 2027) ditambahkan jika rentang data masuk tahun itu. Generator berhenti dengan pesan error jika ada tahun dalam rentang yang belum punya tanggal di tabel ini.

## 5. Data mentah `buku_ketik_ulang.csv` (`data/raw/`)
Hasil ketik ulang buku penjualan, satu baris per baris transaksi di buku, sesuai tulisan pemilik. File ini tidak diubah lagi; `src/gathering.py` menyusunnya menjadi `penjualan_asli.csv`.

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `id` | bilangan bulat | – | `1` | Nomor urut transaksi (1–72), menjadi `PJ001`–`PJ072` |
| `halaman_pdf` | bilangan bulat | – | `1` | Halaman foto buku (PDF) |
| `baris_di_halaman` | bilangan bulat | – | `1` | Nomor baris di halaman itu |
| `periode_catatan` | teks | `YYYY-MM` | `2026-02` | Periode catatan |
| `keterangan_waktu` | teks | – | `Awal puasa, 19 Februari 2026` | Tulisan waktu di judul halaman |
| `blok` | teks | – | `F1` | Kelompok baris di antara subtotal yang ditulis pemilik (`F…` Februari, `J…` Juni) |
| `jumlah_ekor` | bilangan bulat | ekor | `19` | Jumlah ekor (penjumlahan seperti `35+2` sudah dihitung) |
| `berat_kg` | desimal | kg | `0.655` | Berat dalam kg (angka tanpa titik dibaca sebagai gram lalu diubah ke kg, misalnya `655` → `0.655`) |
| `total_harga_rp` | bilangan bulat | Rupiah | `199000` | Uang yang ditulis di baris itu (setelah potongan harga jika ada) |
| `total_berjalan_tertulis_rp` | bilangan bulat | Rupiah | `224000` | Total berjalan yang ditulis pemilik, jika ada |
| `catatan_di_buku` | teks | – | `Tulisan di kanan 'habis'` | Tulisan lain di baris itu, misalnya `habis` atau potongan harga |
| `status_baca` | teks | – | `jelas` | Hasil pengecekan tulisan |
| `alasan_dicek` | teks | – | `Berat kosong` | Keterangan cara membaca tulisan yang meragukan |

## 6. Tabel `penjualan_bersih` dan `produk_bersih` (`data/processed/`)
Hasil cleaning tabel `penjualan`. Isi dan urutan 72 transaksi sama dengan `penjualan_asli.csv`; tidak ada transaksi yang dihapus dan tidak ada nilai kosong yang diisi. Kolom 1–9 sama dengan tabel `penjualan` (bagian 2), dengan perbedaan berikut:

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `periode`, `berat_kg` | sama dengan bagian 2 | – | – | Jika tidak valid (periode bukan `YYYY-MM`; berat negatif, nol, atau berupa teks), nilainya dikosongkan dan tulisan aslinya disimpan di `catatan_cleaning`. Di data asli tidak ada |
| `harga_per_kg_rp` | bilangan bulat | Rp/kg | `39721` | `uang_masuk_rp ÷ berat_kg`, dibulatkan ke rupiah. Kosong jika berat atau uang masuk tidak tercatat (10 transaksi), berat tidak valid, atau barisnya duplikat |
| `data_lengkap` | boolean | – | `True` | `True` jika jumlah ekor, berat, dan uang masuk semuanya tercatat |
| `duplikat` | boolean | – | `False` | `True` jika baris sama persis (semua kolom, termasuk ID) dengan baris sebelumnya. Baris tidak dihapus, tetapi **tidak dihitung** di total maupun harga. Di data asli 0 baris |
| `nilai_tidak_valid` | boolean | – | `False` | `True` jika berat atau periode tidak valid lalu dikosongkan (lihat baris `periode`, `berat_kg`). Di data asli 0 baris |
| `harga_di_luar_iqr` | boolean | – | `False` | `True` jika harga per kg di luar batas IQR (k = 1,5) periodenya. Tidak dihapus; harga yang jauh di atas harga umum diduga karena biaya COD/ongkir |
| `berat_di_luar_iqr` | boolean | – | `False` | `True` jika berat per transaksi di luar batas IQR (k = 1,5) periodenya. Tidak dihapus; di data asli menandai dua pembelian besar yang wajar (PJ054 6,5 kg, PJ057 6 kg) |
| `tertulis_habis` | boolean | – | `False` | `True` jika baris buku transaksi itu bertuliskan "habis" |
| `catatan_cleaning` | teks | – | `tidak tercatat di buku: berat` | Keterangan nilai yang tidak tercatat atau keputusan cleaning; kosong jika tidak ada |

`produk_bersih.csv` sama dengan `produk_asli.csv`, dengan `tanggal_update` disimpan sebagai tanggal `YYYY-MM-DD`.

## 7. Tabel `indikator_analisis` (`data/processed/indikator_analisis.csv`)
Satu baris = indikator satu periode dari **data asli** hasil cleaning, untuk dashboard analisis tim FS. Dibuat di notebook bagian Pemeriksaan Ketepatan dan Data untuk Tim Lain, dan angkanya dicocokkan dengan P1–P4. Baris duplikat dan baris dengan periode tidak valid tidak dihitung. Angka yang sama ditampilkan di dasbor DS (halaman Buku) dan dicocokkan otomatis oleh test dasbor.

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `periode` | teks | `YYYY-MM` | `2026-06` | Periode |
| `jumlah_transaksi` | bilangan bulat | transaksi | `42` | Semua transaksi di periode itu |
| `transaksi_lengkap` | bilangan bulat | transaksi | `34` | Transaksi yang jumlah ekor, berat, dan uang masuknya tercatat |
| `total_ekor` | bilangan bulat | ekor | `334` | Ikan terjual dari transaksi yang ekornya tercatat; sama dengan stok keluar (P5) |
| `total_kg` | desimal (3 angka) | kg | `76.62` | Berat terjual dari transaksi yang beratnya tercatat; sama dengan stok keluar (P5) |
| `total_uang_rp` | bilangan bulat | Rupiah | `3927000` | Pendapatan: semua uang masuk yang tercatat |
| `rata_uang_per_transaksi_rp` | bilangan bulat | Rupiah | `95780` | Rata-rata uang masuk per transaksi |
| `median_uang_per_transaksi_rp` | bilangan bulat | Rupiah | `68000` | Uang masuk per transaksi yang umum (median) |
| `harga_median_rp` | bilangan bulat | Rp/kg | `45464` | Harga umum (median harga per kg per transaksi) |
| `harga_tertimbang_rp` | bilangan bulat | Rp/kg | `46802` | Uang masuk dari transaksi yang beratnya tercatat ÷ total berat transaksi tersebut |
| `harga_min_rp` | bilangan bulat | Rp/kg | `44444` | Harga per kg terendah |
| `harga_maks_rp` | bilangan bulat | Rp/kg | `55000` | Harga per kg tertinggi |
| `ekor_per_kg` | desimal (2 angka) | ekor/kg | `3.95` | Ukuran ikan: median ekor ÷ kg per transaksi (sama dengan P4) |
| `sumber_data` | teks | – | `asli` | Selalu `asli` |

Catatan pemakaian:
- **Harga pasar FishInfo tidak ada di file ini.** Data pembanding itu disimpan terpisah di `data/external/` (bagian 8) dan tidak digabung dengan data UMKM. Perbandingan harga UMKM dengan harga pasar sudah dijawab di P2.
- Stok tersedia tidak bisa dihitung dari data asli, karena buku tidak mencatat stok masuk.
- **Jangan dicampur atau dibandingkan dengan data demo web** (bagian 4). Hanya ada dua periode (Februari dan Juni 2026), jadi "tren" dibaca sebagai perbandingan kedua baris.
- Sel kosong berarti tidak bisa dihitung (misalnya periode tanpa transaksi yang beratnya tercatat).

## 8. Data eksternal FishInfo Jatim (`data/external/`)
Data publik harga gurami eceran sebagai pembanding P2 dan jangkar harga data demo web (bagian 4.7). **Disimpan terpisah dan tidak digabung dengan data UMKM.** File ini memakai kolom `sumber` (nama situs), bukan `sumber_data`, karena bukan data UMKM maupun data sintetis. Cara pengambilan dan keterbatasannya ada di `docs/catatan_gathering.md` bagian 9.

**`fishinfo_harga_gurami_raw.csv`** (satu baris per baris tabel FishInfo)
| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `sumber` | teks | – | `FishInfo Jatim (fishinfojatim.net)` | Nama situs sumber |
| `ikan_id`, `ikan` | bilangan bulat, teks | – | `616`, `Gurami` | Kode dan nama varian di FishInfo (616 Gurami, 723 Size Besar, 724 Size Kecil) |
| `jenis_harga` | teks | – | `eceran` | Jenis harga |
| `tingkatan_wilayah` | teks | – | `1_jombang` | `1_jombang`, `2_kabupaten_terdekat`, atau `3_jawa_timur` |
| `filter_kota`, `kota_kabupaten`, `pasar` | teks | – | `3517`, `Kabupaten Jombang`, `Pon Jombang` | Filter kota di kueri, nama wilayah, dan pasar (jika ditampilkan) |
| `periode` | teks | `YYYY-MM` | `2026-02` | Bulan harga |
| `tanggal_mulai`, `tanggal_sampai` | tanggal | `YYYY-MM-DD` | `2026-02-01`, `2026-02-07` | Rentang kueri (per minggu untuk Kab. Jombang, kosong jika tidak ditampilkan) |
| `harga_rata_rata_rp` | desimal | Rp/kg | `40000.0` | "Harga Rata-Rata" yang ditampilkan FishInfo |
| `url` | teks | – | `https://fishinfojatim.net/dashboard/dashharga?…` | Alamat kueri |
| `tanggal_akses` | tanggal | `YYYY-MM-DD` | `2026-11-28` | Tanggal akses |
| `keterangan` | teks | – | `baris per minggu per pasar` | Keterangan baris |

**`fishinfo_harga_gurami_ringkasan.csv`** (satu baris per varian × periode)
| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `ikan_id`, `ikan`, `periode`, `jenis_harga` | sama dengan file raw | – | `616`, `Gurami`, `2026-06`, `eceran` | Sama dengan file raw |
| `tingkatan_dipakai`, `wilayah` | teks | – | `1_jombang`, `Kabupaten Jombang` | Tingkatan wilayah pertama yang berisi data; `kosong` jika tidak ada di semua tingkatan |
| `n_baris` | bilangan bulat | baris | `4` | Jumlah harga terlapor |
| `median_rp`, `min_rp`, `max_rp` | bilangan bulat atau `kosong` | Rp/kg | `50000`, `45000`, `55000` | Ringkasan harga. Median harus dibaca bersama min–maks, karena Kab. Jombang hanya punya 4 angka per bulan |
| `url` | teks | – | `https://fishinfojatim.net/dashboard/dashharga?…` | Alamat kueri |
| `tanggal_akses` | tanggal | `YYYY-MM-DD` | `2026-11-28` | Tanggal akses |
| `keterangan` | teks | – | `acuan utama` | Keterangan baris |

**`fishinfo_jombang_bulanan_raw.csv`** dan **`fishinfo_jombang_bulanan_ringkasan.csv`** (Gurami Kab. Jombang per bulan, Januari 2024–November 2026, diakses 5 Des 2026)
Kolomnya sama dengan dua file di atas. Bedanya:
- Hanya `ikan_id = 616` (Gurami) dan tingkatan `1_jombang`.
- File raw (150 baris): setiap baris punya `pasar`, `tanggal_mulai`, dan `tanggal_sampai` per minggu, kecuali satu baris Oktober 2024 yang pasar dan minggunya tidak diketahui (dijelaskan di `keterangan`).
- File ringkasan (35 baris): satu baris per bulan, 3–6 harga per bulan, kebanyakan angka bulat 40.000 atau 45.000. Dipakai sebagai jangkar harga data demo (bagian 4.7), bukan untuk P2.

## 9. Data chatbot untuk tim AI Engineer (sintetis, `data/sintetis/chatbot/`)
Data untuk model klasifikasi intent dan sistem RAG chatbot. Format disetujui tim AI Engineer pada 5 Desember 2026, dan kasus batas label juga dikonfirmasi tim AI Engineer pada tanggal yang sama. **Semua kalimat intent adalah data sintetis, bukan chat asli pelanggan UMKM.** Pembagian tugas: tim DS menyiapkan label, format, pembagian latih/uji, pencegahan kebocoran, dan kamus ini; preprocessing teks, encoding, penyeimbangan, augmentasi, dan pelatihan model dikerjakan tim AI Engineer.

| File | Isi | Dibuat dengan |
|---|---|---|
| `intent_latih.csv` | 640 kalimat (160 per intent) | `python src/buat_data_intent.py --seed 2026` |
| `intent_uji.csv` | 160 kalimat (40 per intent: 15 tulis manual + 25 dari kerangka uji) | skrip yang sama |
| `kalimat_uji_manual.csv` | 60 kalimat uji yang ditulis sendiri oleh Arbaz (masukan skrip, isinya juga ada di `intent_uji.csv`) | ditulis tangan |
| `pengetahuan_produk.csv` | 20 fakta untuk RAG (11 `asli`, 9 `sintetis`) | `python src/buat_pengetahuan_produk.py` |

### 9.1 `intent_latih.csv` dan `intent_uji.csv`
Satu baris = satu pesan pelanggan beserta labelnya. Kolom kedua file sama, dan `kalimat_uji_manual.csv` memakai kolom yang sama.

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `id_teks` | teks | – | `IT0001` | ID unik di kedua file (`IT0001`–`IT0640` latih, `IT0641`–`IT0800` uji). Di `kalimat_uji_manual.csv` ID-nya `MN001`–`MN060` dan diganti `IT…` di `intent_uji.csv` |
| `teks` | teks | – | `tadi siang pesan 4 ekor yang datang kurang 2 nih` | Pesan pelanggan **mentah**: huruf besar/kecil, singkatan, typo, dan tanda baca dibiarkan. Belum di-preprocessing |
| `intent` | teks | – | `keluhan` | `tanya_produk`, `pemesanan`, `keluhan`, atau `lain_lain` (bagian 9.2) |
| `id_kelompok` | teks | – | `KL-L12` | Kelompok asal kalimat. Kerangka latih `XX-Lnn`, kerangka uji `XX-Unn` (XX = `TP`, `PM`, `KL`, `LL`), kalimat tulis manual memakai ID manualnya sendiri (`MN043`). **Satu kelompok hanya ada di satu file** |
| `cara_buat` | teks | – | `templat` | `templat` = dari kerangka kalimat di skrip; `tulis_manual` = ditulis sendiri oleh Arbaz (hanya ada di data uji) |
| `sumber_data` | teks | – | `sintetis` | Selalu `sintetis` |
| `catatan` | teks | – | `membatalkan pesanan` | Alasan label untuk kasus batas; kosong jika tidak perlu |

### 9.2 Definisi label
Definisi lengkap, aturan prioritas, dan tabel kasus batas ada di `docs/panduan_label_intent.md`. Ringkasnya:

| Label | Arti | Arah di chatbot |
|---|---|---|
| `tanya_produk` | Pertanyaan informasi produk atau toko (harga, ukuran, stok, cara ambil, ongkir, pembersihan, lokasi, jam buka, minimal beli, apakah harga bisa ditawar), termasuk produk yang tidak dijual | Dijawab RAG dari `pengetahuan_produk.csv` |
| `pemesanan` | Mau membeli, memberi rincian pesanan, mengubah atau membatalkan, menanyakan status pesanan dengan nada netral, menawar dengan menyebut jumlah beli, menanyakan cara memesan | Alur pemesanan: cara memesan dan tautan WhatsApp pemilik, bukan langsung "pesanan dicatat" |
| `keluhan` | Ketidakpuasan atas masalah yang sudah terjadi, termasuk menanyakan status pesanan dengan nada kesal | Diteruskan ke pemilik |
| `lain_lain` | Salam, terima kasih, pujian, basa-basi, topik di luar usaha (termasuk resep dan cara budidaya), teks acak | Balasan umum atau penolakan sopan |

Prioritas jika satu pesan memuat beberapa maksud: `keluhan` > `pemesanan` > `tanya_produk` > `lain_lain`. Chatbot tidak pernah memberi potongan harga sendiri.

### 9.3 Cara pembuatan dan keterbatasan
- **`cara_buat = tulis_manual` berarti kalimat ditulis sendiri oleh Arbaz** (60 kalimat, 15 per intent). Kalimat dari orang atau alat lain tidak boleh diberi nilai ini. Dua kalimat yang ditolak pemeriksaan kemiripan (MN001, MN046) ditulis ulang sendiri oleh Arbaz.
- Kalimat `templat` dibuat dari kerangka kalimat berisian (berat, jumlah ekor, waktu, nama kecamatan di Kab. Jombang, dan sebagainya) dengan variasi gaya acak: singkatan, partikel akhir menurut intent, tanda baca, huruf besar/kecil, dan typo pada sekitar 20% kalimat. Seed yang sama dan `kalimat_uji_manual.csv` yang sama selalu menghasilkan file yang sama.
- **Pembagian per kelompok:** kerangka latih dan kerangka uji ditulis terpisah, sehingga semua variasi satu kerangka hanya ada di satu file. Pembagian acak per baris tidak dipakai, karena variasi dari kerangka yang sama akan muncul di latih dan uji, sehingga hasil uji terlihat lebih baik dari kemampuan sebenarnya.
- **Pemeriksaan kebocoran** (skrip berhenti tanpa menulis file jika gagal, dan diperiksa ulang di notebook):
  - tidak ada teks uji yang sama dengan teks latih setelah normalisasi (huruf kecil, selain huruf dan angka menjadi spasi);
  - tidak ada teks uji yang sangat mirip dengan teks latih, yaitu kemiripan trigram karakter (Jaccard) 0,50 atau lebih. Ambang dipilih dari sebaran pada seed 2026: variasi dari satu kerangka bermedian 0,61, sedangkan kalimat dari kerangka lain paling tinggi 0,48;
  - tidak ada `id_kelompok` yang muncul di kedua file.
  Hasil seed 2026: 0 teks sama, 0 kelompok sama, kemiripan uji-latih tertinggi 0,49 (MN021).
- Di dalam satu file, variasi yang nyaris kembar dalam satu kerangka (kemiripan 0,85 atau lebih) tidak dipakai, dan satu isian kerangka paling banyak muncul dua kali.
- **Keterbatasan:**
  - UMKM tidak bisa memberikan contoh chat WhatsApp pelanggan karena privasi pelanggan (jawaban UMKM 5 Des 2026). Topik pertanyaan mengikuti wawancara dan jawaban UMKM, tetapi gaya bahasa pelanggan dan isi keluhan adalah **asumsi**.
  - Jumlah yang sama per intent (200) adalah pilihan desain, bukan sebaran pesan sebenarnya.
  - Kalimat templat berasal dari 148 kerangka (106 kerangka latih untuk 640 kalimat, 42 kerangka uji untuk 100 kalimat), jadi keragaman susunan kalimat terbatas. Hasil uji pada kalimat tulis manual lebih mendekati kemampuan model pada pesan baru dibanding hasil uji pada kalimat templat.
  - Nama dalam kalimat ("atas nama Budi") adalah nama panggilan fiktif yang umum, bukan nama pelanggan.

### 9.4 `pengetahuan_produk.csv` (sumber RAG)
Satu baris = satu fakta. Dibuat dari `produk_toko.csv`, saldo stok terakhir `mutasi_stok.csv` (data demo, bagian 4), `produk_bersih.csv`, dan jawaban UMKM. **Harus dibuat ulang jika data demo dibuat ulang**, supaya chatbot sama dengan web demo (data demo final tidak dibuat ulang, bagian 4.7).

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `id_info` | teks | – | `PI013` | ID unik fakta |
| `topik` | teks | – | `harga` | Topik fakta (`produk_dijual`, `produk_tidak_dijual`, `pembersihan`, `ukuran`, `cara_pengambilan`, `biaya_cod_antar`, `harga_pasar`, `tawar_harga`, `waktu_tersedia`, `cara_pemesanan`, `nama_produk`, `harga`, `rata_ikan_per_kg`, `stok`, `minimal_pemesanan`, `lokasi`, `kontak`, `jam_operasional`) |
| `teks` | teks | – | `Harga saat ini Rp47.500 per kilogram.` | Kalimat fakta yang dipakai RAG |
| `nilai` | teks atau angka | – | `47500` | Nilai inti fakta (angka memakai titik desimal); kosong jika fakta berupa kalimat saja |
| `satuan` | teks | – | `Rp/kg` | Satuan `nilai`; kosong jika tidak ada |
| `jenis` | teks | – | `berubah` | `tetap` = fakta usaha yang tidak berubah selama demo; `berubah` = harga, stok, dan pengaturan web. **Saat demo, nilai `berubah` diambil dari API tim Full Stack**; nilai di file ini hanya potret untuk pengembangan dan pengujian |
| `sumber_data` | teks | – | `sintetis` | `asli` = fakta dari UMKM (wawancara, use case, jawaban UMKM); `sintetis` = nilai data demo, **bukan data UMKM** |
| `ref_sumber` | teks | – | `data demo web (data/sintetis/produk_toko.csv), contoh, bukan data UMKM` | Asal fakta |
| `tanggal_update` | tanggal | `YYYY-MM-DD` | `2026-12-23` | Tanggal fakta (jawaban UMKM) atau tanggal akhir data demo |

Catatan pemakaian:
- Status "habis" dan perkiraan tersedia kembali "2027-01" di `produk_asli.csv` **tidak dimasukkan**, karena hanya dipakai untuk analisis dan bertentangan dengan stok data demo.
- **Tidak ada angka ongkir maupun biaya membersihkan ikan**, karena UMKM tidak menyebutkan besarannya. Chatbot tidak boleh mengarang angka itu.
- Fakta tawar harga (`PI009`, `asli`): harga bisa ditawar langsung dengan pemilik lewat WhatsApp. Chatbot tidak memberi potongan sendiri.

## 10. Model prediksi permintaan dan file keluarannya (`models/`, sintetis)
Semua file di bagian ini dibuat oleh `notebooks/Capstone Project Asah 2026 Model Prediksi.ipynb` dari data demo web (bagian 4), jadi semuanya **data contoh, bukan data UMKM**. File-file ini tidak punya kolom `sumber_data`; labelnya berlaku per folder (`models/` = sintetis) dan ditulis juga di kolom `label_data` pada file proyeksi. Penjelasan singkat tiap file dan file mana yang dibaca dasbor ada di `models/README.md`; cara memuat model ada di README bagian 11. Format angka, tanggal, dan nilai kosong mengikuti bagian 1, tetapi desimal tidak dibulatkan.

### 10.1 `model_permintaan_ikan.joblib` (paket model)
Dimuat dengan `joblib.load`, butuh `scikit-learn==1.6.1`. Isinya dictionary:

| Kunci | Tipe | Keterangan |
|---|---|---|
| `model_permintaan_kg` | `RandomForestRegressor` | Memprediksi total kg terjual 7, 14, 21, dan 28 hari setelah tanggal acuan (4 keluaran sekaligus) |
| `model_permintaan_ekor` | `RandomForestRegressor` | Sama, dalam ekor |
| `fitur` | list (28 teks) | Nama dan urutan kolom input: stok saat ini (kg, ekor), penjualan 7/14/28 hari terakhir dan rata-rata hariannya (kg, ekor), panen 28 hari terakhir (kg, ekor), pola bulan dan hari dalam tahun (sin/cos), penanda hari ini di jendela Tahun Baru atau Idul Fitri, dan jumlah hari di jendela Tahun Baru dan Idul Fitri untuk setiap horizon |
| `horizon_latih_hari` | list | `[7, 14, 21, 28]`, urutan kolom keluaran |
| `tanggal_acuan_demo` | teks | `2026-12-23`, tanggal terakhir data demo |
| `algoritma`, `fungsi_prediksi`, `batas_durasi_hari`, `sumber_training_testing`, `harga` | teks atau angka | Keterangan model dari notebook |

Jendela musim (asumsi analisis di notebook model): Idul Fitri 14 hari sebelum sampai 7 hari sesudah (10 Apr 2024, 31 Mar 2025, 21 Mar 2026); Tahun Baru 15 Desember sampai 7 Januari.

### 10.2 `dashboard/riwayat_harian_penjualan_stok_sintetis.csv`
Satu baris = satu hari, 2024-03-03 sampai 2026-12-23 (1.026 hari). Hari tanpa transaksi bernilai 0, bukan kosong.

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `tanggal` | tanggal | `YYYY-MM-DD` | `2024-03-04` | Hari |
| `stok_kg`, `stok_ekor` | desimal | kg, ekor | `39.95`, `157.0` | Saldo stok terakhir hari itu dari `mutasi_stok.csv`; hari tanpa mutasi memakai saldo hari sebelumnya |
| `penjualan_kg`, `penjualan_ekor` | desimal, bilangan bulat | kg, ekor | `2.1`, `9` | Total transaksi berstatus `selesai` |
| `jumlah_transaksi` | bilangan bulat | transaksi | `1` | Jumlah transaksi selesai |
| `panen_kg`, `panen_ekor` | desimal, bilangan bulat | kg, ekor | `45.19`, `179` | Total panen hari itu dari `panen.csv` |

### 10.3 `dashboard/evaluasi_model_permintaan_7_14_21_28_hari.csv`
Satu baris = satu model × target × horizon (24 baris), dihitung pada data uji (28 tanggal acuan, 2026-05-17 sampai 2026-11-22).

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `target` | teks | – | `permintaan_kg` | `permintaan_kg` atau `permintaan_ekor` |
| `horizon_hari` | bilangan bulat | hari | `7` | 7, 14, 21, atau 28 |
| `model` | teks | – | `RandomForest_fitur_lengkap` | `RandomForest_fitur_lengkap` (28 fitur, dipakai dasbor), `RandomForest_fitur_dasar` (8 fitur), `Baseline_rata28hari` |
| `MAE` | desimal | kg atau ekor | `0.6518` | Rata-rata selisih mutlak prediksi dan aktual; dipakai sebagai angka ± di halaman Perkiraan |
| `RMSE` | desimal | kg atau ekor | `1.4399` | Akar rata-rata kuadrat selisih; lebih peka pada kesalahan besar |
| `Bias` | desimal | kg atau ekor | `0.1435` | Rata-rata (prediksi − aktual); positif berarti cenderung melebihkan |
| `WAPE_pct` | desimal | % | `52.17` | Total selisih mutlak ÷ total aktual × 100 |
| `R2` | desimal | – | `0.802` | Koefisien determinasi |

### 10.4 `dashboard/forecast_harian_simulasi.csv` dan `dashboard/forecast_permintaan_stok_harga_fleksibel.csv`
Contoh proyeksi rekursif 6 bulan dari 23 Des 2026 tanpa rencana panen (182 baris harian; 7 baris ringkasan per bulan). Proyeksi ini tidak diuji pada data uji dan **tidak dipakai halaman Perkiraan**; file ringkasan dipakai test dasbor.

| Kolom | Tipe | Satuan | Keterangan |
|---|---|---|---|
| `tanggal` (harian) / `tanggal_mulai`, `tanggal_target` (ringkasan) | tanggal | `YYYY-MM-DD` | Hari, atau awal dan akhir interval |
| `permintaan_prediksi_kg`, `permintaan_prediksi_ekor` | desimal | kg, ekor | Prediksi penjualan (harian, atau jumlah dalam interval) |
| `panen_kg`, `panen_ekor` | desimal | kg, ekor | Rencana panen yang dimasukkan (di contoh ini 0) |
| `proyeksi_stok_akhir_kg`, `proyeksi_stok_akhir_ekor` | desimal | kg, ekor | Stok simulasi di akhir hari atau interval, tidak pernah di bawah 0 |
| `indikasi_kekurangan_kg`, `indikasi_kekurangan_ekor` | desimal | kg, ekor | Prediksi penjualan yang tidak tertutup stok |
| `periode` (harian) | teks | `YYYY-MM` | Bulan |
| `horizon_hari`, `tanggal_acuan` (ringkasan) | bilangan bulat, tanggal | hari | Jarak akhir interval dari tanggal acuan |
| `rata_berat_per_ikan_kg` (ringkasan) | desimal | kg/ekor | Prediksi kg ÷ prediksi ekor |
| `status_stok`, `label_data` (ringkasan) | teks | – | `Stok cukup menurut simulasi` atau `RISIKO STOK KURANG/HABIS`; label `SIMULASI SINTETIS — BUKAN STOK AKTUAL UMKM` |
| `skenario_harga`, `harga_skenario_min/tengah/max_rp_per_kg` (ringkasan) | teks, desimal | Rp/kg | Skenario harga dari `produk_asli.csv` (harga normal, atau rentang musim ramai jika interval menyentuh jendela musim); **bukan prediksi** |
| `median_harga_external_rp_per_kg`, `rentang_external_min/max_rp_per_kg`, `periode_external`, `wilayah_external` (ringkasan) | desimal, teks | Rp/kg | Harga pasar FishInfo terakhir yang tersedia, sebagai pembanding |
| `estimasi_omzet_min/tengah/max_rp`, `estimasi_nilai_stok_min/tengah/max_rp` (ringkasan) | desimal | Rupiah | Prediksi kg × harga skenario; stok akhir kg × harga skenario |
| `catatan` (ringkasan) | teks | – | `Skenario harga statis, bukan prediksi ML` |

### 10.5 File keluaran lain
- `dashboard/ringkasan_penjualan_musiman_sintetis.csv`: satu baris per kategori (`Hari biasa`, `Menjelang/sekitar Idul Fitri`, `Menjelang Tahun Baru`) dengan `jumlah_hari`, `rata_penjualan_kg_per_hari`, `median_penjualan_kg_per_hari`, `total_penjualan_kg`, `rata_penjualan_ekor_per_hari`. Pola musimnya berasal dari aturan data demo (bagian 4.8), bukan bukti pola di UMKM.
- `dashboard/benchmark_harga_external.csv`: salinan baris Gurami dari `data/external/fishinfo_harga_gurami_ringkasan.csv`, kolomnya sama dengan bagian 8.
- `dashboard/metadata_model_permintaan.json`: keterangan model (target, horizon, rumus stok, label data, peringatan) dan path file keluaran saat notebook dijalankan. Path itu berasal dari Colab dan tidak dipakai dasbor.

### 10.6 `prediksi_stok_web.json` (hasil prediksi untuk web admin)
Dibuat oleh `python dashboard/ekspor_prediksi_web.py` dari model, data contoh, dan fungsi yang sama dengan halaman Perkiraan dasbor; isinya dijaga test `dashboard/tests/test_ekspor_prediksi_web.py`. Semua angka **sintetis** (data contoh sampai tanggal acuan), bukan data asli UMKM. Angka disimpan dengan 3 desimal; untuk tampilan, bulatkan nilai mutlaknya (ekor tanpa desimal, kg 1 desimal).

| Field | Tipe | Arti |
|---|---|---|
| `versi_format` | teks | Versi format file, sekarang `1.0` |
| `sumber_data` | teks | Selalu `sintetis` |
| `label.hasil`, `label.data` | teks | Label yang wajib tampil di web: `Hasil model` dan `Data contoh s.d. <tanggal acuan>` |
| `keterangan` | teks | Penjelasan singkat sumber dan batas berlakunya angka |
| `model.nama`, `model.file`, `model.sha256` | teks | Nama model, lokasi file di repo DS, dan SHA256 file model yang dipakai |
| `tanggal_acuan` | tanggal (YYYY-MM-DD) | Tanggal terakhir data contoh; perkiraan dihitung untuk 28 hari setelahnya |
| `stok_acuan.kg`, `stok_acuan.ekor` | angka | Stok kolam penjualan pada tanggal acuan |
| `batas_menipis.kg`, `batas_menipis.ekor` | angka | Batas stok menipis dari pengaturan toko (10 kg); dalam ekor = 10 kg × rata-rata ekor per kg, dibulatkan |
| `perkiraan_habis.tanggal`, `perkiraan_habis.hari_setelah_acuan` | tanggal, bilangan bulat | Hari pertama perkiraan terjual kumulatif melewati stok (paling awal dari hitungan kg dan ekor); `null` jika stok cukup 28 hari |
| `terjual_28_hari.kg`, `terjual_28_hari.ekor` | angka | Perkiraan penjualan yang terlayani selama 28 hari (keluaran model horizon 28 hari) |
| `rata_meleset_28_hari.kg`, `rata_meleset_28_hari.ekor` | angka | MAE model horizon 28 hari pada data uji (rata-rata meleset), bukan rentang keyakinan |
| `kekurangan_28_hari.kg`, `kekurangan_28_hari.ekor` | angka | Kekurangan stok di akhir 28 hari tanpa panen tambahan; 0 jika cukup |
| `per_minggu[].minggu` | bilangan bulat | Minggu ke-1 sampai ke-4 setelah tanggal acuan |
| `per_minggu[].mulai`, `per_minggu[].selesai` | tanggal | Hari pertama dan terakhir minggu itu |
| `per_minggu[].terjual_kg`, `per_minggu[].terjual_ekor` | angka | Perkiraan terjual dalam minggu itu (selisih dua keluaran model berurutan) |
| `per_minggu[].sisa_kg`, `per_minggu[].sisa_ekor` | angka | Sisa stok di akhir minggu; negatif berarti kurang |
| `per_minggu[].status` | teks | `aman`, `menipis` (sisa di bawah batas menipis), atau `kurang` (sisa negatif); yang paling buruk dari hitungan kg dan ekor |
| `pembulatan` | teks | Aturan pembulatan untuk tampilan |
| `tautan_rincian` | teks (URL) | Halaman Perkiraan di dasbor untuk grafik, akurasi, dan simulasi rencana panen |

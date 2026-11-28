# Kamus Data – Data Science A26-CS181

> Status: **disepakati** dengan tim FS dan AE (21 November 2026, weekly meeting tim). Tabel panen dan stok masih dapat berubah setelah UMKM menjawab pertanyaan tentang kolam dan panen.

## 1. Aturan umum file
| Aturan | Ketentuan |
|---|---|
| Format | CSV, encoding UTF-8, pemisah kolom koma, baris pertama berisi nama kolom |
| Angka desimal | Titik (contoh: `5.010`) |
| Pemisah ribuan | Tidak ada (contoh: `199000`) |
| Tanggal | `YYYY-MM-DD`; periode bulanan `YYYY-MM` |
| Nilai kosong | Sel kosong = **tidak tercatat di sumber**, bukan nol |
| Nama kolom | huruf kecil, kata dipisah garis bawah, satuan sebagai akhiran (`_kg`, `_rp`) |
| Label sumber | Setiap tabel punya kolom `sumber_data` berisi `asli` atau `sintetis` |

## 2. Tabel `penjualan` (`penjualan_asli.csv`)
Satu baris = satu transaksi penjualan dari buku UMKM.

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `id_penjualan` | teks | – | `PJ001` | ID unik transaksi |
| `periode` | teks | `YYYY-MM` | `2026-02` | Bulan transaksi (buku tidak mencatat tanggal) |
| `jumlah_ekor` | bilangan bulat | ekor | `19` | Jumlah ikan terjual |
| `berat_kg` | desimal (3 angka) | kg | `5.010` | Berat ikan terjual |
| `uang_masuk_rp` | bilangan bulat | Rupiah | `199000` | Uang yang diterima, sudah dikurangi potongan harga jika ada |
| `harga_per_kg_rp` | bilangan bulat | Rp/kg | – | Kosong di data asli (tidak dicatat). Dihitung saat cleaning sebagai `uang_masuk_rp ÷ berat_kg` |
| `cara_pengambilan` | teks | – | – | `lokasi`, `cod`, atau `antar`. Kosong di data asli (tidak dicatat) |
| `sumber_data` | teks | – | `asli` | `asli` atau `sintetis` |
| `ref_sumber` | teks | – | `buku hal. 1 baris 1` | Rujukan ke halaman dan baris buku |

## 3. Tabel `produk` (`produk_asli.csv`)
Satu baris = informasi produk gurami konsumsi saat ini.

| Kolom | Tipe | Satuan | Contoh | Keterangan |
|---|---|---|---|---|
| `ukuran_ekor_per_kg_min` | bilangan bulat | ekor/kg | `3` | Ukuran ikan yang biasa dijual (batas bawah) |
| `ukuran_ekor_per_kg_max` | bilangan bulat | ekor/kg | `4` | Ukuran ikan yang biasa dijual (batas atas) |
| `harga_per_kg_rp` | bilangan bulat | Rp/kg | `38000` | Harga saat ini (perkiraan UMKM) |
| `harga_musim_ramai_min_rp` | bilangan bulat | Rp/kg | `45000` | Perkiraan harga saat musim ramai (batas bawah) |
| `harga_musim_ramai_max_rp` | bilangan bulat | Rp/kg | `50000` | Perkiraan harga saat musim ramai (batas atas) |
| `waktu_tersedia` | teks | – | `menjelang hari-hari istimewa …` | Waktu ikan biasanya tersedia untuk dijual |
| `tanggal_update` | tanggal | `YYYY-MM-DD` | `2026-11-16` | Tanggal informasi diberikan UMKM |
| `sumber_data` | teks | – | `asli` | `asli` atau `sintetis` |
| `ref_sumber` | teks | – | `jawaban UMKM …` | Asal informasi |

## 4. Tabel `panen` (data sintetis, `data/sintetis/`, belum dibuat ulang)
Satu baris = satu kegiatan panen. **Seluruhnya data sintetis berlabel**, karena UMKM tidak mencatat panen.

| Kolom | Tipe | Satuan | Keterangan |
|---|---|---|---|
| `id_panen` | teks | – | ID unik, contoh `PN001` |
| `tanggal_panen` | tanggal | `YYYY-MM-DD` | Tanggal panen (sintetis) |
| `periode` | teks | `YYYY-MM` | Bulan panen, untuk digabung dengan penjualan |
| `jumlah_ekor` | bilangan bulat | ekor | Jumlah ikan dipanen |
| `berat_kg` | desimal | kg | Total berat ikan dipanen |
| `metode_panen` | teks | – | `sekaligus` atau `bertahap` |
| `sumber_data` | teks | – | Selalu `sintetis` |

## 5. Tabel `stok` (data sintetis, `data/sintetis/`, belum dibuat ulang)
Satu baris = satu pengecekan stok kolam. **Seluruhnya data sintetis berlabel.**

| Kolom | Tipe | Satuan | Keterangan |
|---|---|---|---|
| `id_cek` | teks | – | ID unik, contoh `SK001` |
| `tanggal_cek` | tanggal | `YYYY-MM-DD` | Tanggal pengecekan (sekitar 2 bulan sekali, sesuai keterangan UMKM) |
| `periode` | teks | `YYYY-MM` | Bulan pengecekan |
| `sisa_ekor` | bilangan bulat | ekor | Perkiraan jumlah ikan di kolam |
| `sisa_kg` | desimal | kg | Perkiraan berat ikan di kolam |
| `sumber_data` | teks | – | Selalu `sintetis` |

**Dasar data sintetis panen dan stok:** jawaban UMKM (panen bertahap, stok dicek ±2 bulan sekali, ukuran jual 3–4 ekor/kg), data penjualan asli di buku (stok harus cukup menutup penjualan; tulisan "habis" sebagai titik stok habis), dan acuan budidaya gurami dari SNI 01-7241-2006 serta standar DKP Provinsi Jawa Timur. Rincian parameter dan cara pembuatannya ada di `docs/catatan_gathering.md`.

Kolom tabel panen dan stok dapat berubah setelah UMKM menjawab pertanyaan tentang jumlah kolam dan frekuensi panen.

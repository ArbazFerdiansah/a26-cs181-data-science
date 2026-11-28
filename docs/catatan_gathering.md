# Catatan Gathering Data – Data Science A26-CS181

> Status: draf. Data sintetis panen/stok versi lama (**parameter sementara**, bagian 7) sudah dihapus dan akan dibuat ulang setelah analisis data asli (P1–P4 dan P6); UMKM sudah menjawab kelima pertanyaan pada 27 Nov 2026 (bagian 8, termasuk revisi nomor 1); catatan A sudah dikonfirmasi; catatan B sebagian.

## 1. Sumber data

| Sumber | Isi | Diterima | Cara memperoleh |
|---|---|---|---|
| Foto buku catatan penjualan UMKM (PDF, 6 halaman) | Transaksi penjualan periode Februari dan Juni 2026 | 20 Nov 2026 | Difoto pemilik UMKM, dikirim melalui PIC tim |
| Jawaban tertulis UMKM | Gambaran penjualan, panen, stok, dan produk | 16 Nov 2026 | Pertanyaan tim DS, diteruskan melalui PIC tim |

UMKM: Gurami Konsumsi Mang Ujang, Kabupaten Jombang, Jawa Timur. Ikan dijual per kg.

**Izin penggunaan data:** pihak UMKM bersedia memberikan data acuan dan menyatakan tidak ada kendala terkait privasi data (ketentuan penggunaan data pada dokumen Interview dan Use Case UMKM). Data hasil ketik ulang disimpan di repositori; foto catatan buku hanya disimpan di Google Drive tim.

## 2. Ketersediaan data per tabel

| Tabel | Kolom tersedia | Kolom tidak tersedia | Sumber |
|---|---|---|---|
| penjualan | jumlah_ekor, berat_kg, uang_masuk_rp, periode | tanggal transaksi, harga_per_kg_rp (tidak dicatat), cara_pengambilan | Buku |
| produk | ukuran, harga per kg, harga musim ramai, waktu tersedia | – | Jawaban UMKM |
| panen | metode panen (bertahap) | tanggal, jumlah ekor, berat per panen | Jawaban UMKM (perkiraan) |
| stok | pola pengecekan (±2 bulan sekali) | tanggal cek, sisa ekor/kg | Jawaban UMKM; tanda "habis" di buku |

## 3. Proses gathering

1. Buku diketik ulang ke spreadsheet internal (Google Sheets, locale United States), satu baris per transaksi, lengkap dengan rujukan halaman dan baris.
2. Hasil ketik ulang dicek ulang oleh anggota DS lain terhadap foto. Entri yang meragukan dikonfirmasi melalui PIC tim yang mengenal operasional UMKM.
3. Hasil akhir diekspor menjadi `data/raw/buku_ketik_ulang.csv` (data mentah, tidak diubah lagi).
4. `src/gathering.py` menyusun `penjualan_asli.csv` dan `produk_asli.csv` sesuai kamus data.
5. Data panen dan stok dibuat sebagai data sintetis di `data/sintetis/` dengan `src/buat_sintetis.py` setelah analisis data asli (P1–P4 dan P6) (lihat bagian 7 dan 8).

## 4. Keputusan dan asumsi

- **Penjualan dicatat per periode, bukan per tanggal.** Buku tidak mencantumkan tanggal transaksi; waktu hanya ada di judul halaman. Disepakati tim pada 24 Nov 2026.
- **Periode halaman tanpa judul.** Halaman 2 dianggap lanjutan Februari 2026, halaman 5–6 lanjutan Juni 2026.
- **Tanpa keterangan periode.** Dataset hanya memuat `periode` (YYYY-MM). Tulisan "Awal puasa, 19 Februari 2026" hanya ada di judul halaman 1, sedangkan halaman lain tidak punya keterangan, sehingga tidak dijadikan kolom agar semua periode konsisten. Tulisan aslinya tetap tersimpan di data mentah (kolom `keterangan_waktu`). Konteks musim, seperti Ramadan dan hari raya, ditambahkan saat analisis dari kalender resmi.
- **Potongan harga.** Satu transaksi (buku hal. 6 baris 4) tertulis Rp230.000 dengan catatan "- 15.000". Berdasarkan konfirmasi melalui PIC tim, angka ini potongan harga, sehingga uang masuk dicatat Rp215.000.
- **Satuan berat.** Angka tanpa titik di buku (misalnya 655, 600, 310) dibaca sebagai gram dan diubah ke kg.
- **Nilai kosong.** Sel kosong berarti tidak tertulis di buku, bukan nol.

## 5. Data yang sengaja tidak diambil

- Halaman 3 PDF: catatan pengeluaran pribadi/rumah tangga, bukan penjualan. Tidak diketik dan tidak disimpan di repositori.
- Satu baris di halaman 5 yang dicoret oleh pemilik.

## 6. Temuan awal untuk tahap assessing

- Total: 72 transaksi, 677 ekor, 149,805 kg, Rp7.042.000 (Februari: 343 ekor, 73,185 kg, Rp3.115.000; Juni: 334 ekor, 76,620 kg, Rp3.927.000).
- Total uang di buku cocok dengan total berjalan yang ditulis pemilik (hal. 1, hal. 2 atas, hal. 4).
- Ada selisih kecil pada subtotal yang ditulis pemilik: ekor Februari −1, ekor hal. 4 +10, berat hal. 4 −0,05 kg, ekor kumulatif hal. 5–6 −2.
- Beberapa transaksi tidak punya berat atau jumlah ekor.
- Perkiraan pemilik (±200 ekor, ±40 kg per tahun; dipertegas pada jawaban 27 Nov 2026: ±200 ekor per kolam, 1 kolam dipanen per tahun) jauh di bawah angka di buku (677 ekor, ±150 kg dalam dua periode). Untuk analisis, yang dipakai adalah angka dari buku; selisihnya sedang dikonfirmasi (bagian 8, catatan A).

## 7. Data sintetis panen dan stok (versi lama, sudah dihapus)

> **27 Nov 2026:** file panen dan stok versi lama dihapus karena parameternya tidak sesuai jawaban UMKM 27 Nov 2026 (bagian 8). Istilah yang dipakai sekarang adalah **data sintetis** (`sumber_data = sintetis`). Bagian ini disimpan sebagai catatan cara pembuatan versi lama.

UMKM tidak mencatat panen dan stok, sehingga kedua tabel dibuat sebagai data sintetis berlabel (`sumber_data = sintetis`) oleh `src/buat_sintetis.py`. Semua asumsi ada di bagian PARAMETER skrip, dan hasilnya selalu sama karena memakai seed tetap (2026).

**Dasar pembuatan**
- **Data penjualan asli:** total ekor dan kg yang dipanen per periode sama dengan total penjualan di buku (Februari: 343 ekor, 73,185 kg; Juni: 334 ekor, 76,620 kg). Bobot rata-rata ikan diambil dari transaksi yang punya data ekor dan kg (Februari ±213 g/ekor, Juni ±256 g/ekor).
- **Jawaban UMKM:** panen dilakukan bertahap; stok dicek sekitar 2 bulan sekali; ikan yang tersisa dijual atau dipindah, sehingga stok berakhir habis. Tulisan "habis" di buku periode Juni dipakai sebagai tanda stok habis.
- **Acuan budidaya gurami:** tingkat hidup 85% (SNI 01-7241-2006 menyebut 85–95%, dikutip sekunder; DKP Jatim memakai 80%) dan bobot benih 11 g (benih pembesaran I SNI 7–15 g).

**Cara perhitungan**
- Jumlah tebar = total ikan terjual ÷ tingkat hidup = 677 ÷ 0,85 ≈ 796 ekor.
- Panen tiap periode dibagi acak menjadi beberapa tahap (Februari 3 tahap mulai 19 Feb; Juni 4 tahap). Panen pertama jatuh pada awal periode.
- Stok saat cek = jumlah tebar − ikan mati (bertambah merata sampai panen terakhir) − ikan yang sudah dipanen. Berat stok = sisa ekor × bobot rata-rata, dengan bobot naik bertahap dari benih ke bobot jual Februari lalu Juni.

**Asumsi sementara yang menunggu jawaban UMKM**
| Asumsi | Nilai sementara | Pertanyaan terkait |
|---|---|---|
| Jumlah kolam | 1 kolam | Jumlah dan jenis kolam |
| Siklus | 1 siklus tebar (15 Okt 2025), dijual habis pada Feb dan Jun 2026 | Catatan bulan lain; frekuensi panen |
| Jumlah tahap panen | Feb 3 tahap, Jun 4 tahap | Frekuensi panen |
| Arti "habis" | Ikan di kolam habis | Arti tulisan "habis" |

Hasil analisis yang memakai tabel ini (pertanyaan P5) disajikan sebagai **simulasi**, bukan kondisi kolam yang sebenarnya.

## 8. Jawaban UMKM (27 Nov 2026)

| No | Pertanyaan | Jawaban UMKM | Dampak ke data |
|---|---|---|---|
| 1 | Catatan penjualan bulan lain | Bulan-bulan lain sebenarnya dicatat, tetapi buku/notanya hilang. | Data penjualan tetap 72 transaksi (Februari dan Juni 2026). Ditulis sebagai keterbatasan: tidak ada data bulan lain, bukan karena tidak ada penjualan. |
| 2 | Penyebab harga per kg berbeda | Harga jual mengikuti harga pasar gurami (naik saat harga pasar naik), dan kemungkinan ada tambahan biaya COD. Jika dalam bulan yang sama ada harga yang berbeda cukup jauh, penyebabnya biaya COD atau ongkir antar, bukan harga pasar. | Beda harga antarperiode dijelaskan oleh harga pasar; beda harga yang jauh dalam satu periode dijelaskan oleh biaya COD/ongkir (bisa dipakai sebagai indikasi transaksi COD/antar di P2, tetapi tetap disebut dugaan karena tidak tercatat per transaksi). Cara pengambilan tidak tercatat per transaksi, jadi `cara_pengambilan` tetap kosong. Harga pasar FishInfo Jatim (bagian 9) bisa dipakai sebagai pembanding. |
| 3 | Jumlah ikan per panen dan frekuensi panen | ±200 ekor adalah jumlah ikan per kolam; setiap kolam dipanen 1 kali per tahun. Kelima kolam budidaya panennya gantian, masing-masing ±200 ekor, jadi dalam 1 tahun maksimal ±1.000 ekor. Karena ada ikan mati atau hilang saat budidaya, jumlahnya kadang tidak pas 200. | Parameter data sintetis panen: 5 kolam budidaya, panen bergiliran, ±200 ekor × tingkat hidup per kolam (lihat catatan A). |
| 4 | Jumlah dan jenis kolam | 7 kolam: 5 kolam budidaya, 1 kolam pendederan (kolam kecil untuk pembesaran benih, tahap awal sebelum dipindah ke kolam budidaya), dan 1 kolam penjualan. Panen berasal dari 5 kolam budidaya; ikan yang layak jual ditaruh di kolam penjualan. Data panen dari 5 kolam budidaya, data stok dari 1 kolam penjualan. | Alur: pendederan → kolam budidaya → panen → kolam penjualan → terjual. Tabel panen perlu kolom `id_kolam` (5 kolam budidaya asal panen); tabel stok = stok kolam penjualan (sama dengan konsep "Stok Siap Jual" di prototipe FS). Kamus data diubah setelah disepakati dengan FS dan AE. |
| 5 | Arti tulisan "habis" | Seluruh ikan layak jual pada tahun itu habis, dan baru ada lagi pada tahun berikutnya, tepatnya tahun baru 2027. | Stok kolam penjualan habis setelah Juni 2026 dan baru terisi lagi Januari 2027. Sisa pertanyaan di catatan B. |

**Catatan A – sudah dijawab (27 Nov 2026, jawaban revisi).** Setiap kolam budidaya dipanen 1 kali per tahun dan kelima kolam panennya bergiliran, masing-masing ±200 ekor. Kolam pendederan tidak termasuk kolam panen. Kapasitas panen maksimal ±5 × 200 = ±1.000 ekor per tahun (dikurangi ikan mati/hilang), sehingga 677 ekor terjual di Februari dan Juni 2026 masuk akal. Angka ±200 ekor per kolam setara ±43–51 kg memakai ukuran ikan di buku (agregat ±3,9–4,7 ekor/kg), atau ±50–67 kg memakai klaim UMKM (3–4 ekor/kg); perkiraan "40 kg" pada jawaban 16 Nov sedikit di bawah keduanya. Karena stok habis setelah Juni 2026 dan baru ada lagi Januari 2027 (jawaban 5), panen 2026 diasumsikan terjadi pada Januari–Juni.

**Catatan B – sebagian sudah jelas.** Revisi jawaban menyebut stok kembali pada tahun baru **2027**, jadi "habis" terjadi pada 2026 dan cocok dengan buku periode Juni 2026. Yang belum jelas: tulisan "habis" muncul di tiga baris periode Juni (hal. 4 baris 15, hal. 5 baris 9 dan 12), dan setelah baris pertama penjualan masih berlanjut. Perlu ditanyakan apakah "habis" di baris-baris itu berarti ukuran tertentu habis atau stok kolam penjualan habis lalu diisi lagi dari kolam panen.

Data sintetis panen dan stok versi lama **sudah dihapus** (27 Nov 2026). Parameter barunya (5 kolam budidaya bergiliran, ±200 ekor per kolam, panen Januari–Juni 2026, stok kolam penjualan habis setelah Juni) dipakai saat membuat data sintetis berformat FS setelah analisis data asli (P1–P4 dan P6). Catatan B tidak menghalangi pembuatan data sintetis.

## 9. Data pembanding eksternal

Disimpan terpisah di `data/external/`, tidak digabung dengan data UMKM, sumber dicantumkan:
- Harga gurami tingkat pedagang Jawa Timur/Jombang dari FishInfo Jatim (DKP Prov. Jawa Timur), periode Februari dan Juni 2026. **Dibutuhkan untuk P2, belum diambil.**
- Parameter budidaya (padat tebar, sintasan, ukuran panen) dari SNI 01-7241-2006 dan jurnal, sebagai acuan data sintetis.

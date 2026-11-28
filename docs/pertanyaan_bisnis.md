# Pertanyaan Bisnis – Data Science A26-CS181

> Status: **disetujui tim.** P3 dan P5 dapat disesuaikan setelah UMKM menjawab pertanyaan lanjutan (catatan bulan lain, kolam, dan arti "habis").

## Dasar penyusunan
- **Kebutuhan pemantauan di use case:** inventaris, penjualan, dan tren penjualan, sebagai dasar pengambilan keputusan UMKM.
- **Data yang tersedia:** catatan penjualan per transaksi (ekor, kg, uang masuk) untuk periode Februari 2026 dan Juni 2026 tanpa tanggal transaksi, data produk dari UMKM, serta data panen/stok sintetis berlabel.

## Daftar pertanyaan

| No | Cakupan | Pertanyaan |
|---|---|---|
| P1 | Penjualan dan rekapitulasi | Berapa jumlah transaksi, total ikan terjual (ekor dan kg), dan total uang masuk UMKM pada periode Februari 2026 dan Juni 2026, serta berapa rata-ratanya per transaksi? |
| P2 | Penjualan (harga) | Berapa rata-rata dan rentang harga per kg (uang masuk ÷ berat) pada setiap periode, dan seberapa banyak transaksi yang harganya jauh di atas atau di bawah harga umum? |
| P3 | Tren penjualan | Bagaimana perubahan jumlah transaksi, berat terjual, uang masuk, dan harga per kg dari Februari 2026 ke Juni 2026? |
| P4 | Pola pembelian | Berapa berat pembelian per transaksi yang paling sering, dan berapa rata-rata ukuran ikan terjual (ekor per kg) pada setiap periode dibandingkan ukuran jual yang disebutkan UMKM (3–4 ekor/kg)? |
| P5 | Inventaris | Berapa perkiraan stok ikan (ekor dan kg) sebelum dan sesudah setiap periode penjualan, dan pada titik mana stok habis? *(dijawab dengan data panen/stok sintetis berlabel yang dikalibrasi terhadap penjualan asli)* |

## Rincian 5W1H

| No | What | Who | When | Where | Why | How |
|---|---|---|---|---|---|---|
| P1 | Rekap transaksi, ekor, kg, uang masuk | Pemilik UMKM | Feb dan Jun 2026 | Usaha di Jombang | Mengetahui skala penjualan tanpa menghitung manual dari buku | Agregasi per periode |
| P2 | Harga per kg | Pemilik UMKM | Feb dan Jun 2026 | Usaha di Jombang | Menilai konsistensi harga jual | Statistik deskriptif dan deteksi outlier (IQR) harga per kg |
| P3 | Perubahan antarperiode | Pemilik UMKM | Feb → Jun 2026 | Usaha di Jombang | Melihat periode mana yang lebih ramai dan menguntungkan | Selisih dan persentase perubahan antarperiode |
| P4 | Berat per transaksi dan ekor per kg | Pemilik UMKM | Feb dan Jun 2026 | Usaha di Jombang | Mengetahui kebutuhan pembeli dan ukuran ikan yang laku | Distribusi berat per transaksi; rasio ekor ÷ kg |
| P5 | Stok ekor dan kg | Pemilik UMKM | Sekitar Feb dan Jun 2026 | Kolam UMKM | Memantau ketersediaan ikan sebelum dan sesudah periode ramai | Data panen/stok sintetis berlabel dikurangi penjualan asli |

## Pemeriksaan SMART

| No | Specific | Measurable | Achievable | Relevant | Time-bound |
|---|---|---|---|---|---|
| P1 | Rekap empat ukuran penjualan | Jumlah, ekor, kg, Rp | Data asli tersedia (72 transaksi) | Kebutuhan memantau penjualan | Feb dan Jun 2026 |
| P2 | Harga per kg | Rp/kg, jumlah outlier | Dihitung dari uang masuk dan berat | Dasar penetapan harga | Feb dan Jun 2026 |
| P3 | Perubahan antarperiode | Selisih dan % | Data asli dua periode | Kebutuhan memantau tren penjualan | Feb → Jun 2026 |
| P4 | Berat transaksi dan ekor per kg | kg, ekor/kg | Data asli; transaksi tanpa berat dikecualikan | Persiapan ukuran ikan yang dijual | Feb dan Jun 2026 |
| P5 | Stok sebelum/sesudah periode | ekor, kg | Data sintetis berlabel | Kebutuhan memantau inventaris | Sekitar Feb dan Jun 2026 |

## Catatan
- P1–P4 dijawab dengan **data asli**. P5 dijawab dengan **data sintetis berlabel**, sehingga hasilnya disajikan sebagai simulasi, bukan kondisi kolam yang sebenarnya.
- Karena hanya ada dua periode, P3 disebut **perbandingan dua periode**, bukan tren bulanan, dan tidak dipakai untuk prediksi.
- Data pembanding publik (misalnya harga gurami tingkat pedagang di Jawa Timur) dapat dipakai sebagai konteks pada P2, tetapi tidak digabung dengan data UMKM.

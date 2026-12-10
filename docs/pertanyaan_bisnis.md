# Pertanyaan Bisnis – Data Science A26-CS181

> Status: **Disetujui tim (25 Nov 2026), direvisi 28 Nov 2026 sesuai jawaban UMKM 27 Nov, Project Plan, dan Use Case.**

## Dasar penyusunan
- **Cakupan Project Plan:** inventaris (stok dan perubahannya akibat transaksi), penjualan dan rekapitulasi, serta tren antarperiode, termasuk menjelang Idul Fitri.
- **Masalah utama Use Case:** pencatatan manual di buku berisiko kesalahan dan kehilangan data.
- **Kebutuhan pemantauan di Use Case:** inventaris, penjualan, dan tren penjualan, sebagai dasar pengambilan keputusan UMKM.
- **Jawaban UMKM 27 Nov 2026:** harga jual mengikuti harga pasar, sedangkan beda harga yang jauh dalam bulan yang sama berasal dari biaya COD/ongkir; panen berasal dari 5 kolam budidaya yang dipanen bergiliran dan ditaruh di kolam penjualan (stok siap jual); buku bulan lain hilang.
- **Data yang tersedia:** catatan penjualan per transaksi (ekor, kg, uang masuk) untuk periode Februari 2026 dan Juni 2026 tanpa tanggal transaksi, data produk dari UMKM, data sintetis berlabel untuk ilustrasi level stok (bagian dari data demo web, belum dibuat), dan data pembanding harga pasar dari FishInfo Jatim (diambil 28 Nov 2026, disimpan terpisah).

## Daftar pertanyaan

| No | Cakupan | Pertanyaan |
|---|---|---|
| P1 | Penjualan dan rekapitulasi | Berapa jumlah transaksi, total ikan terjual (ekor dan kg), dan total uang masuk pada Februari 2026 dan Juni 2026, serta rata-ratanya per transaksi? |
| P2 | Harga | Berapa rata-rata, median, dan rentang harga per kg di setiap periode, berapa transaksi yang harganya jauh dari harga umum (median) periodenya, dan bagaimana posisinya terhadap harga pasar gurami di Jawa Timur? |
| P3 | Perbandingan antarperiode | Bagaimana perubahan jumlah transaksi, ekor, kg, uang masuk, dan harga per kg dari Februari 2026 (awal Ramadan, ±1 bulan sebelum Idul Fitri) ke Juni 2026? |
| P4 | Pola pembelian | Berapa berat pembelian per transaksi yang paling sering, dan berapa ukuran ikan terjual (ekor per kg) di setiap periode dibandingkan ukuran yang disebutkan UMKM (3–4 ekor/kg)? |
| P5 | Inventaris (stok siap jual) | Berapa stok yang keluar dari kolam penjualan (ekor dan kg) akibat transaksi di setiap periode, dan setelah transaksi ke berapa stok tercatat habis pada Juni 2026? *(Level stok sebelum terjual digambarkan dengan data sintetis berlabel sebagai ilustrasi)* |
| P6 | Kualitas pencatatan | Seberapa lengkap dan akurat pencatatan penjualan di buku: berapa transaksi yang datanya tidak lengkap, berapa selisih subtotal tulisan pemilik dengan jumlah sebenarnya, dan informasi apa yang tidak tercatat? |

## Rincian 5W1H

| No | What | Who | When | Where | Why | How |
|---|---|---|---|---|---|---|
| P1 | Rekap transaksi, ekor, kg, uang masuk | Pemilik UMKM | Feb dan Jun 2026 | Usaha di Jombang | Mengetahui skala penjualan tanpa menghitung manual dari buku | Agregasi per periode |
| P2 | Harga per kg: rata-rata, median, rentang, transaksi yang jauh dari median, posisi terhadap harga pasar | Pemilik UMKM | Feb dan Jun 2026 | Usaha di Jombang | Acuan harga jual, dan memisahkan pengaruh COD/ongkir dari harga pasar (menurut UMKM, beda harga yang jauh dalam satu bulan berasal dari biaya COD/ongkir) | Statistik deskriptif; median sebagai harga umum (Project Plan, tabel risiko); outlier IQR per periode; dibandingkan dengan harga FishInfo Jatim (tidak digabung) |
| P3 | Perubahan transaksi, ekor, kg, uang masuk, dan harga per kg | Pemilik UMKM | Feb 2026 (awal Ramadan) → Jun 2026 | Usaha di Jombang | Mengetahui periode mana yang lebih ramai dan uang masuknya lebih besar | Selisih dan persentase perubahan antarperiode, dengan konteks awal Ramadan |
| P4 | Berat per transaksi dan ekor per kg | Pemilik UMKM | Feb dan Jun 2026 | Usaha di Jombang | Mengetahui kebutuhan pembeli dan ukuran ikan yang laku | Distribusi berat per transaksi; rasio ekor ÷ kg |
| P5 | Stok keluar dari kolam penjualan (ekor dan kg) dan titik stok habis | Pemilik UMKM | Feb dan Jun 2026 | Kolam penjualan | Mengetahui berapa stok yang terjual dan kapan stok habis, sebagai dasar memantau kapan stok perlu diisi ulang | Stok keluar dihitung kumulatif per transaksi dari data asli sesuai urutan baris di buku (asumsi: urutan baris = urutan waktu); titik habis = transaksi terakhir Juni 2026 (PJ072, hal. 6 baris 13), karena UMKM menyatakan stok layak jual tahun itu sudah habis (jawaban no. 5); tulisan "habis" di 3 baris Juni (PJ045, PJ056, PJ059) dicatat sebagai temuan, bukan titik habis; level stok dari data sintetis berlabel hanya sebagai ilustrasi. Kapasitas budidaya tidak dianalisis (Use Case bagian I: proses budidaya di luar scope) |
| P6 | Kelengkapan dan akurasi pencatatan penjualan | Pemilik UMKM | Feb dan Jun 2026 | Buku penjualan | Menunjukkan risiko pencatatan manual (masalah utama Use Case) dan menentukan kolom wajib di aplikasi FS | Jumlah dan persentase transaksi tidak lengkap, selisih subtotal tertulis vs hitungan, daftar informasi yang tidak tercatat; dari hasil assessing (data sebelum cleaning) |

## Pemeriksaan SMART

| No | Specific | Measurable | Achievable | Relevant | Time-bound |
|---|---|---|---|---|---|
| P1 | Rekap empat ukuran penjualan | Jumlah, ekor, kg, Rp | Data asli tersedia (72 transaksi) | Kebutuhan memantau penjualan | Feb dan Jun 2026 |
| P2 | Harga per kg dan posisinya terhadap harga pasar | Rp/kg (rata-rata, median, min–maks), jumlah transaksi di luar batas IQR | Dihitung dari uang masuk ÷ berat; transaksi tanpa berat dikecualikan; harga pasar dari FishInfo Jatim | Acuan harga jual | Feb dan Jun 2026 |
| P3 | Perubahan lima ukuran penjualan antarperiode | Selisih dan % | Data asli dua periode | Kebutuhan memantau tren antarperiode, termasuk menjelang Idul Fitri (Project Plan) | Feb 2026 → Jun 2026 |
| P4 | Berat transaksi dan ekor per kg | kg, ekor/kg | Data asli; transaksi tanpa berat dikecualikan | Persiapan ukuran ikan yang dijual | Feb dan Jun 2026 |
| P5 | Stok keluar dari kolam penjualan dan titik stok habis | ekor dan kg kumulatif per transaksi; urutan transaksi saat stok tercatat habis | Data asli (72 transaksi sesuai urutan baris di buku; titik habis = transaksi terakhir Juni); level stok sintetis hanya ilustrasi | Kebutuhan memantau inventaris: stok dan perubahannya akibat transaksi (Project Plan) | Feb dan Jun 2026 |
| P6 | Kelengkapan dan akurasi buku penjualan | Jumlah dan % transaksi tidak lengkap; selisih subtotal (ekor, kg); daftar informasi tidak tercatat | Hasil assessing data asli (72 transaksi) | Masalah utama Use Case (pencatatan manual) dan kolom wajib di aplikasi FS | Feb dan Jun 2026 |

## Catatan
- P1–P6 dijawab dengan **data asli**. Data sintetis berlabel hanya dipakai sebagai **ilustrasi level stok** di P5, bukan kondisi kolam yang sebenarnya.
- Data pembanding harga (FishInfo Jatim) **tidak digabung** dengan data UMKM.
- P3 adalah **perbandingan dua periode**, tanpa klaim tren atau prediksi. Tahun Baru dan bulan lain tidak ada datanya.

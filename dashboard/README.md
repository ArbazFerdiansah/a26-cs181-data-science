# Dasbor Penjualan Gurami Mang Ujang

Dashboard Streamlit untuk pemilik usaha: ringkasan buku penjualan 2026, pemantauan stok dan penjualan, perkiraan kebutuhan stok, serta unggah data transaksi. Tautannya dipasang di menu admin web toko.

## Halaman

| Halaman | Isi | Label data |
|---|---|---|
| Buku penjualan 2026 | Bagian "Temuan utama dan saran" yang tertutup di awal (tiap temuan satu kalimat dan satu saran untuk pemilik; angka lengkap ada di tab); pilihan bulan; uang masuk, jumlah transaksi, belanja umum per transaksi, berat dan jumlah ikan terjual, harga rata-rata per kg; tab Ringkasan (perubahan Februari ke Juni), Harga (sebaran harga per transaksi, batas wajar IQR, pasar Jombang), Pembelian (ukuran pembelian dan ekor per kg dibanding ukuran 3–4 ekor/kg), Stok keluar (kumulatif per transaksi, tulisan "habis", titik habis), Pencatatan (kelengkapan isian, selisih subtotal tulisan tangan). Setiap transaksi dirujuk ke halaman dan baris buku | Data asli; harga pasar = data publik |
| Pantau stok dan penjualan | Rentang 30 hari/90 hari/1 tahun/semua atau tanggal bebas, dalam ekor atau kg; stok di akhir rentang dibanding batas menipis, terjual, pendapatan, hari stok kosong; tab Stok (stok harian dan neraca stok awal, masuk, terjual, mati, koreksi, stok akhir), Penjualan (satu grafik untuk terjual, pendapatan, atau jumlah transaksi, per hari/minggu/bulan sesuai panjang rentang; periode terpotong dan tanpa stok tidak masuk rata-rata; jumlah transaksi per cara pengambilan), Musim (penjualan per bulan, satu garis per tahun) | Data contoh (sintetis) |
| Perkiraan kebutuhan | Status stok (cukup atau kurang, dan kapan habis), sisa stok di akhir tiap minggu selama 4 minggu, simulasi rencana panen, dalam ekor atau kg; dihitung dari keluaran langsung model 7/14/21/28 hari, beserta akurasinya | Hasil model, data contoh |
| Tentang data | Sumber, rentang tanggal, dan batasan data; unggah CSV transaksi | Data unggahan (belum diverifikasi) |

Data asli dan data contoh tidak pernah digabung dalam satu angka atau grafik.

Tab dan pilihan bulan di halaman Buku tersimpan di alamat, jadi tautan bisa langsung membuka bagian tertentu, misalnya `/?tab=Harga` atau `/?periode=Juni+2026&tab=Stok+keluar`. Halaman Pantau dan Perkiraan juga, misalnya `/pantau?rentang=1+tahun&satuan=kg&tab=Penjualan&ukuran=Pendapatan` atau `/perkiraan?satuan=kg`. Halaman Buku adalah halaman utama, jadi alamatnya `/`, bukan `/buku`.

## Sumber data (dibaca langsung dari repo, tanpa salinan)

| Dipakai untuk | File |
|---|---|
| Buku penjualan 2026 | `data/processed/penjualan_bersih.csv` (indikator dicocokkan dengan `data/processed/indikator_analisis.csv`); keterangan judul halaman pertama dari `data/raw/buku_ketik_ulang.csv` |
| Harga pasar | `data/external/fishinfo_harga_gurami_ringkasan.csv` |
| Pendapatan harian dan cara pengambilan (data contoh) | `data/sintetis/transaksi.csv`, hanya kolom tanggal, status, berat, ekor, total, cara pengambilan |
| Neraca stok (data contoh) | `data/sintetis/mutasi_stok.csv` |
| Stok dan penjualan harian (data contoh) | `models/dashboard/riwayat_harian_penjualan_stok_sintetis.csv` (ekspor notebook model) |
| Batas stok menipis | `data/sintetis/produk_toko.csv` |
| Model dan evaluasinya | `models/model_permintaan_ikan.joblib`, `models/dashboard/evaluasi_model_permintaan_7_14_21_28_hari.csv` |

Model Random Forest dan file di `models/dashboard/` adalah hasil `notebooks/Capstone Project Asah 2026 Model Prediksi.ipynb` (notebook model permintaan yang dikerjakan Emilio) dan dipakai dashboard tanpa diubah; `models/prediksi_stok_web.json` dibuat oleh `dashboard/ekspor_prediksi_web.py`. Isi tiap file ada di `models/README.md` dan arti kolomnya di `docs/kamus_data.md` bagian 10. Path Google Drive di `metadata_model_permintaan.json` berasal dari saat notebook dijalankan di Colab dan tidak dipakai dashboard.

## Menjalankan di komputer

Dari root repo, dengan Python 3.11–3.13:

```
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

## Pengujian

```
pip install pytest
python -m pytest dashboard/tests
```

Test memeriksa bahwa angka dasbor sama dengan sumbernya: indikator buku sama dengan `indikator_analisis.csv`, stok keluar per bulan, titik habis, tiga tulisan "habis", dan kelengkapan pencatatan sama dengan hasil notebook analisis, batas wajar IQR menghasilkan penanda yang sama dengan `harga_di_luar_iqr`, riwayat harian sama dengan transaksi selesai, salinan harga pasar sama dengan sumber FishInfo, stok akhir sama dengan saldo mutasi, neraca stok di rentang mana pun cocok dengan stok harian dan transaksi selesai, proyeksi model sama dengan ekspor notebook, perkiraan di halaman sama dengan keluaran langsung model dan MAE-nya sama dengan file evaluasi, file hasil prediksi untuk web sama dengan halaman Perkiraan, tidak ada kolom nama pembeli, dan unggahan berformat angka Indonesia terbaca benar.

## Hasil prediksi untuk web admin

`python dashboard/ekspor_prediksi_web.py` (dari root repo) menulis `models/prediksi_stok_web.json` dengan fungsi yang sama dengan halaman Perkiraan. File ini diserahkan ke tim Full Stack untuk kartu "Perkiraan stok" di web admin; web tidak menjalankan model. Data contoh sudah final, jadi file cukup dibuat sekali. Arti field ada di `docs/kamus_data.md` bagian 10.6.

## Deploy

Dilakukan dengan menggunakan Streamlit Community Cloud, entrypoint `dashboard/app.py`, Python 3.13. Tema ada di `.streamlit/config.toml` di root repo: `[theme.light]` dan `[theme.dark]` memakai warna sistem desain web toko, bawaannya mengikuti pengaturan perangkat, dan pemilik bisa memilih System, Light, atau Dark lewat menu ⋮. Grafik memakai `theme="streamlit"` sehingga teks, sumbu, dan garis bantu ikut berganti tanpa memuat ulang; warna data dipilih agar kontrasnya minimal 3:1 di kedua mode. Dasbor tidak memakai secret.

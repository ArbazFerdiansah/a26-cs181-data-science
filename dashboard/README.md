# Dasbor Penjualan Gurami Mang Ujang

Dasbor Streamlit untuk pemilik usaha: ringkasan buku penjualan 2026, pemantauan stok dan penjualan, perkiraan kebutuhan stok, serta unggah data transaksi. Tautannya dipasang di menu admin web toko.

## Halaman

| Halaman | Isi | Label data |
|---|---|---|
| Buku penjualan 2026 | Uang masuk, berat dan jumlah ikan terjual, harga rata-rata per kg, harga dibanding pasar Jombang, ukuran pembelian dalam persen transaksi per bulan | Data asli; harga pasar = data publik |
| Pantau stok dan penjualan | Rentang 30 hari/90 hari/1 tahun/semua atau tanggal bebas; stok di akhir rentang dibanding batas menipis, terjual, pendapatan, hari stok kosong, stok harian, penjualan mingguan (minggu tidak penuh dan minggu tanpa stok tidak masuk rata-rata) | Data contoh (sintetis) |
| Perkiraan kebutuhan | Status stok (cukup atau kurang, dan kapan habis), sisa stok di akhir tiap minggu selama 4 minggu, simulasi rencana panen, dalam ekor atau kg; dihitung dari keluaran langsung model 7/14/21/28 hari, beserta akurasinya | Hasil model, data contoh |
| Tentang data | Sumber, rentang tanggal, dan batasan data; unggah CSV transaksi | Data unggahan (belum diverifikasi) |

Data asli dan data contoh tidak pernah digabung dalam satu angka atau grafik.

## Sumber data (dibaca langsung dari repo, tanpa salinan)

| Dipakai untuk | File |
|---|---|
| Buku penjualan 2026 | `data/processed/penjualan_bersih.csv` (indikator dicocokkan dengan `data/processed/indikator_analisis.csv`) |
| Harga pasar | `data/external/fishinfo_harga_gurami_ringkasan.csv` |
| Pendapatan harian (data contoh) | `data/sintetis/transaksi.csv`, hanya kolom tanggal, status, berat, ekor, total |
| Stok dan penjualan harian (data contoh) | `models/dashboard/riwayat_harian_penjualan_stok_sintetis.csv` (ekspor notebook model) |
| Batas stok menipis | `data/sintetis/produk_toko.csv` |
| Model dan evaluasinya | `models/model_permintaan_ikan.joblib`, `models/dashboard/evaluasi_model_permintaan_7_14_21_28_hari.csv` |

Model Random Forest dan seluruh file di `models/` adalah hasil notebook model permintaan yang dikerjakan Emilio, disalin tanpa diubah. Path Google Drive di `metadata_model_permintaan.json` berasal dari saat notebook dijalankan di Colab dan tidak dipakai dasbor.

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

Test memeriksa bahwa angka dasbor sama dengan sumbernya: indikator buku sama dengan `indikator_analisis.csv`, riwayat harian sama dengan transaksi selesai, salinan harga pasar sama dengan sumber FishInfo, stok akhir sama dengan saldo mutasi, proyeksi model sama dengan ekspor notebook, perkiraan di halaman sama dengan keluaran langsung model dan MAE-nya sama dengan file evaluasi, tidak ada kolom nama pembeli, dan unggahan berformat angka Indonesia terbaca benar.

## Deploy

Streamlit Community Cloud, entrypoint `dashboard/app.py`, Python 3.13. Tema ada di `.streamlit/config.toml` di root repo. Dasbor tidak memakai secret.

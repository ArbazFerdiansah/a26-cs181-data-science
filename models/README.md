# Folder `models/`

Model prediksi permintaan dan file keluarannya. Semua file di folder ini dibuat oleh `notebooks/Capstone Project Asah 2026 Model Prediksi.ipynb` (kecuali `prediksi_stok_web.json`, dibuat oleh `dashboard/ekspor_prediksi_web.py`) dari data demo web (`data/sintetis/`), jadi semuanya **data contoh (sintetis)**, bukan catatan asli UMKM. Dasbor membaca file ini langsung dari repositori.

| File | Isi | Dibaca dasbor |
|---|---|---|
| `model_permintaan_ikan.joblib` | Paket model: dua Random Forest (kg dan ekor), daftar 28 fitur, horizon 7/14/21/28 hari, dan keterangan model. Tautan unduhnya di README bagian 11 | Ya, halaman Perkiraan |
| `dashboard/evaluasi_model_permintaan_7_14_21_28_hari.csv` | MAE, RMSE, bias, WAPE, dan R² tiga model (Random Forest 28 fitur, Random Forest 8 fitur, baseline 28 hari) untuk kg dan ekor di setiap horizon, pada data uji | Ya, angka ± di halaman Perkiraan |
| `dashboard/riwayat_harian_penjualan_stok_sintetis.csv` | Riwayat harian stok, penjualan, jumlah transaksi, dan panen yang dipakai untuk membuat fitur | Ya, halaman Pantau dan Perkiraan |
| `dashboard/forecast_harian_simulasi.csv` | Proyeksi rekursif harian 6 bulan dari tanggal acuan 23 Des 2026, tanpa rencana panen | Tidak |
| `dashboard/forecast_permintaan_stok_harga_fleksibel.csv` | Ringkasan bulanan proyeksi di atas, ditambah skenario harga dan omzet | Tidak; dipakai test untuk memastikan fitur dan model di dasbor menghasilkan angka yang sama dengan notebook |
| `dashboard/ringkasan_penjualan_musiman_sintetis.csv` | Rata-rata penjualan harian di hari biasa, sekitar Idul Fitri, dan menjelang Tahun Baru | Tidak |
| `dashboard/benchmark_harga_external.csv` | Salinan harga gurami FishInfo Kab. Jombang (Februari dan Juni 2026) | Tidak; dipakai test untuk memastikan salinannya sama dengan `data/external/` |
| `prediksi_stok_web.json` | Hasil prediksi stok untuk web admin tim Full Stack: stok pada tanggal acuan, perkiraan terjual 28 hari dan MAE-nya, tanggal habis, kekurangan, dan rincian per minggu. Dibuat oleh `dashboard/ekspor_prediksi_web.py`, bukan oleh notebook | Tidak; isinya sama dengan halaman Perkiraan (dijaga test) |
| `dashboard/metadata_model_permintaan.json` | Keterangan model dan file keluaran. Path file di dalamnya berasal dari saat notebook dijalankan di Colab dan tidak dipakai dasbor | Tidak |

Nama folder `dashboard/` mengikuti kode notebook model. Arti kolom setiap file ada di `docs/kamus_data.md` bagian 10.

**Menjalankan ulang.** Menjalankan notebook model menulis ulang semua file di sini. Modelnya sama persis (`random_state = 42`), tetapi beberapa angka CSV bisa berbeda di digit ke-15 dan path di metadata berubah. Hasil jalankan ulang tidak perlu di-commit kecuali modelnya memang diubah. Jika model diubah, jalankan `python -m pytest dashboard/tests` untuk memastikan dasbor masih cocok.

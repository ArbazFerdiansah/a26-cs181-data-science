# Kontrak API Prediksi dan Koneksi Backend Kanvaz

Paket menyediakan dua jalur integrasi:

1. **Streamlit membaca API backend Kanvaz** untuk memperbarui transaksi dan riwayat stok.
2. **Aplikasi web Kanvaz memanggil API prediksi** yang disediakan proyek Data Science.

## A. Streamlit memanggil API backend Kanvaz

Pada halaman **Data & Sumber → Koneksi API backend Kanvaz**, isi URL endpoint sesuai dokumentasi backend. Koneksi mendukung metode `GET` dan `POST`, autentikasi tanpa token, `Bearer token`, atau `X-API-Key`, serta JSON response yang dibungkus dengan key umum seperti `data`, `items`, `results`, `records`, `rows`, `transactions`, atau `history`.

Jika array data ada pada lokasi berbeda, isi path JSON, misalnya `data.items` atau `result.records`. Contoh konfigurasi deployment ada di `.streamlit/secrets.toml.example`.

### Skema data transaksi yang dipetakan

Dashboard mengenali padanan nama kolom umum untuk:

- tanggal/periode: `tanggal`, `tanggal_transaksi`, `date`, `created_at`, `periode`, `bulan`;
- jumlah ikan: `jumlah_ekor`, `ekor`, `fish_count`, `quantity_fish`;
- berat: `berat_kg`, `weight_kg`, `berat`, `weight`;
- uang masuk: `uang_masuk_rp`, `total_sales`, `revenue`, `amount`, `grand_total`.

Setelah data berhasil diambil, tekan **Terapkan data API** agar hasilnya digunakan pada halaman Hasil Buku 2026.

### Skema data riwayat harian yang dipetakan

Kolom saldo `tanggal`, `stok_kg`, dan `stok_ekor` wajib tersedia. Kolom arus seperti `penjualan_kg`, `penjualan_ekor`, `jumlah_transaksi`, `panen_kg`, dan `panen_ekor` dikenali melalui alias umum; jika tidak ada, nilainya diasumsikan nol. Model membutuhkan minimal 28 hari riwayat berurutan dengan saldo stok valid.

Setelah data tervalidasi, tekan **Terapkan data API** agar hasilnya digunakan pada Pemantauan Usaha dan Estimasi Permintaan.

## B. API prediksi untuk aplikasi web Kanvaz

Jalankan service dari root proyek:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

Endpoint:

- `GET /health` — health check.
- `POST /api/v1/forecast` — hasil prediksi permintaan, proyeksi stok, kekurangan stok, dan skenario omzet.
- `GET /docs` — dokumentasi OpenAPI interaktif.

### Request

```json
{
  "durasi": 30,
  "satuan": "hari",
  "interval": "mingguan",
  "history": [
    {
      "tanggal": "2026-12-01",
      "stok_kg": 23.0,
      "stok_ekor": 86,
      "penjualan_kg": 1.5,
      "penjualan_ekor": 6,
      "jumlah_transaksi": 2,
      "panen_kg": 0,
      "panen_ekor": 0
    }
  ],
  "rencana_panen": [
    {"tanggal": "2026-12-20", "kg": 25, "ekor": 95}
  ]
}
```

`history` pada request nyata harus berisi minimal 28 hari. Record di atas hanya contoh bentuk satu objek.

Header autentikasi opsional untuk development; disarankan diwajibkan pada deployment publik dengan mengatur `KANVAZ_FORECAST_API_KEY`:

```http
X-API-Key: <secret>
```

CORS default mengizinkan `https://admin.kanvaz.web.id` dan `http://localhost:3000`. Tetapkan ulang `CORS_ORIGINS` sesuai origin produksi yang benar. API key dan token tidak boleh disimpan di frontend/browser atau repository.

### Bentuk response

Response memuat `status`, `label_data`, `anchor_date`, `model`, `target`, `summary`, `daily`, dan `warning`. Data harga/omzet dihitung dari skenario harga tetap yang berasal dari asumsi UMKM; bukan hasil model ML dan bukan laba bersih.

## Catatan keamanan dan validasi

- Gunakan HTTPS untuk endpoint di luar localhost.
- Simpan token pada secrets/environment variable, bukan source code.
- Batasi CORS, aktifkan autentikasi, rate limiting, dan log akses pada gateway/backend.
- Jangan tampilkan saldo stok simulasi sebagai stok aktual.
- Model Random Forest yang disertakan dilatih dengan data sintetis. Validasi ulang menggunakan data primer aktual sebelum hasil menjadi dasar keputusan operasional.

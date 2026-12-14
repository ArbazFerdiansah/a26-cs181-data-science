# Dashboard Streamlit — Gurami Konsumsi Mang Ujang

Dashboard Data Science untuk memantau ringkasan penjualan, kondisi stok dari riwayat harian, dan estimasi permintaan gurami. Struktur dan gaya antarmuka mengikuti prototipe HTML yang diberikan: empat halaman utama, filter, kartu KPI, grafik, detail evaluasi, unggah CSV, dan ekspor hasil.

## 1. Fitur dashboard

1. **Hasil Buku 2026** — KPI transaksi, uang masuk, berat/ekor, kelengkapan pencatatan, distribusi berat pembelian, dan pembanding harga pasar.
2. **Pemantauan Usaha** — grafik harian stok, penjualan, panen, transaksi, filter rentang tanggal, dan batas minimum stok.
3. **Estimasi Ekor dan Berat** — kalkulator konversi berbasis koefisien yang ditampilkan pada prototipe, informasi evaluasi Huber dari prototipe, serta Random Forest untuk prediksi permintaan kg/ekor, simulasi stok, rencana panen, skenario harga, dan unduhan CSV.
4. **Data & Sumber** — unggah CSV transaksi/riwayat harian, unduh template, dan pemeriksaan sumber data.

## 2. Menjalankan secara lokal

Disarankan Python 3.11 karena artefak model disimpan dengan scikit-learn 1.6.1.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Dashboard akan berjalan pada `http://localhost:8501`.

## 3. Batas data yang wajib dipertahankan

- **Data primer UMKM:** notebook menyatakan ada 72 transaksi buku penjualan dari Februari dan Juni 2026. Rekap agregat yang ditampilkan disimpan pada `data/dashboard/ringkasan_penjualan_primer.csv`, karena berkas yang diberikan pada percakapan ini tidak menyertakan file mentah `penjualan_asli.csv`. Dashboard tidak merekayasa ulang baris transaksi yang tidak tersedia.
- **Data produk:** acuan harga normal Rp38.000/kg dan asumsi harga musim ramai Rp45.000–50.000/kg berasal dari jawaban UMKM dalam notebook.
- **Benchmark eksternal:** data FishInfo Jatim terpisah dari data primer; pada paket yang diberikan hanya tersedia dua periode ringkasan dan masing-masing empat observasi mingguan.
- **Riwayat stok, penjualan harian, panen, dan evaluasi model:** file dalam folder `data/dashboard/` berlabel sintetis. Gunakan sebagai demo dan jangan menyebutnya sebagai stok aktual UMKM. Riwayat simulasi berakhir pada 23 Desember 2026; tanggal acuan ini lebih maju daripada tanggal penyusunan paket (13 Desember 2026), sehingga perlu diverifikasi sebelum dipakai sebagai kondisi saat ini.
- **Model forecast:** `models/model_permintaan_ikan.joblib` berisi dua RandomForestRegressor untuk target permintaan kg dan ekor. Model dilatih dengan data sintetis. Evaluasi kronologis pada notebook juga menggunakan data sintetis, sehingga belum membuktikan kinerja operasional di UMKM.
- **Kalkulator ekor/berat:** koefisien konversi dan angka evaluasi Huber direproduksi dari JavaScript/teks pada prototipe HTML. File model HuberRegressor terpisah tidak disertakan, jadi kalkulator memakai persamaan yang tersedia di prototipe; model `.joblib` yang diunggah tetap Random Forest untuk forecast.
- **Harga dan omzet:** skenario harga statis, bukan keluaran ML. Estimasi omzet adalah omzet kotor, bukan laba.
- **Tanggal transaksi:** catatan primer tidak memiliki tanggal per transaksi. Analisis primer hanya dapat dibandingkan per bulan sampai tanggal transaksi dikumpulkan.

Pada saat menambah data nyata, dashboard menampilkan label sumber yang dipilih, tetapi model prediksi tetap perlu dievaluasi ulang pada data operasional sebelum dijadikan dasar keputusan bisnis.

## 4. Format unggah CSV

### Transaksi UMKM

Template: `templates/template_transaksi_umkm.csv`

Kolom minimum:

- `periode` dengan format `YYYY-MM`, atau `tanggal`/`tanggal_transaksi` yang dapat dikonversi ke periode.
- `jumlah_ekor`
- `berat_kg`
- `uang_masuk_rp`

Kolom opsional: `id_penjualan`, `harga_per_kg_rp`, `cara_pengambilan`, `sumber_data`, dan `ref_sumber`. Kolom angka yang kosong tetap dihitung sebagai data tidak lengkap; dashboard tidak mengisi nilai yang hilang secara otomatis. Harga per kg akan dihitung dari uang masuk dibagi berat hanya untuk tampilan analisis jika nilai harga belum diisi.

### Riwayat harian untuk pemantauan/prediksi

Template: `templates/template_riwayat_harian.csv`

Wajib memuat `tanggal`, `stok_kg`, `stok_ekor`, `penjualan_kg`, `penjualan_ekor`, `jumlah_transaksi`, `panen_kg`, dan `panen_ekor`. Data harus berisi minimal 28 hari yang berurutan dan saldo stok yang valid. Stok akan di-forward-fill pada tanggal tanpa mutasi; arus penjualan/panen pada tanggal tanpa catatan diisi nol.

### Rencana panen

Template: `templates/template_rencana_panen.csv`. Dalam halaman Estimasi Ekor dan Berat, rencana panen dapat dimasukkan melalui tabel interaktif, satu baris per tanggal.

**Catatan:** unggahan tersimpan di `session_state` selama sesi Streamlit, bukan database permanen. Untuk multi-user/produksi, hubungkan unggahan ke API/database backend.

### Koneksi API backend

Pada halaman Data & Sumber tersedia konektor REST untuk mengambil transaksi dan riwayat operasional langsung dari backend Kanvaz. Konektor mendukung GET/POST, Bearer token/X-API-Key, path JSON seperti `data.items`, dan pemetaan alias field umum. URL endpoint tidak ditanam permanen di kode; atur melalui Streamlit Secrets menggunakan contoh `.streamlit/secrets.toml.example` agar alamat route/token bisa disesuaikan dengan dokumentasi API deployment.

Untuk transaksi, konektor membutuhkan tanggal/periode dan minimal salah satu metrik jumlah ekor, berat, atau uang masuk. Untuk riwayat harian, model memerlukan tanggal, saldo stok kg/ekor, dan sekurang-kurangnya 28 hari valid.

## 5. Integrasi ke web Kanvaz

Alamat `https://admin.kanvaz.web.id/dashboard` belum dapat diperiksa dari lingkungan ini, sehingga paket tidak mengubah kode maupun routing web tersebut. Komponen integrasi siap diberikan kepada tim Full-stack:

### Opsi A — embed Streamlit di halaman dashboard

1. Deploy folder ini ke Streamlit Community Cloud atau server internal.
2. Tambahkan environment variable frontend `NEXT_PUBLIC_STREAMLIT_DASHBOARD_URL` berisi URL hasil deploy.
3. Salin `integration/StreamlitDashboard.tsx` ke proyek Next.js/React dan render pada route dashboard admin.
4. Jika aplikasi memakai autentikasi, pastikan akses Streamlit juga dilindungi. Iframe publik tidak otomatis mewarisi sesi/login Kanvaz.

Contoh penggunaan:

```tsx
import StreamlitDashboard from "./StreamlitDashboard";

export default function DashboardPage() {
  return <StreamlitDashboard />;
}
```

### Opsi B — web memanggil endpoint prediksi secara native

Service FastAPI opsional tersedia di `api.py`. Contoh proxy server-side untuk Next.js tersedia di `integration/next-forecast-proxy.ts`; tempatkan file tersebut sebagai `app/api/gurami-forecast/route.ts` pada proyek Kanvaz. Atur `GURAMI_FORECAST_API_URL` dan `GURAMI_FORECAST_API_KEY` sebagai environment variable server-side. Jangan mengirim API key melalui browser atau memakai prefix `NEXT_PUBLIC_`.

Service FastAPI dijalankan dengan:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

Endpoint:

- `GET /health`
- `POST /api/v1/forecast`
- Dokumentasi: `/docs`
- Header `X-API-Key` diwajibkan ketika `KANVAZ_FORECAST_API_KEY` diatur.

Default CORS sudah mencakup `https://admin.kanvaz.web.id` dan `http://localhost:3000`. Atur ulang `CORS_ORIGINS` ke origin frontend yang benar untuk environment produksi. Contoh konfigurasi secrets ada pada `.streamlit/secrets.toml.example`. Terapkan autentikasi, rate limit, dan validasi payload sebelum service dibuka ke jaringan publik. Format request/response dijelaskan dalam `integration/api-contract.md`.

### Mana yang sebaiknya dipakai?

- **Embed** paling cepat untuk menampilkan antarmuka Streamlit di halaman admin.
- **API** lebih fleksibel bila tim Full-stack ingin membangun tampilan native di Kanvaz dan hanya memakai hasil prediksi dari service Data Science.
- Keduanya dapat dipakai bersamaan: iframe untuk analisis internal dan API untuk menampilkan ringkasan prediksi pada komponen web.

## 6. Checklist sebelum deploy produksi

- [ ] Ganti data simulasi dengan riwayat operasional yang sudah diverifikasi.
- [ ] Mulai menyimpan tanggal setiap transaksi serta mutasi stok, panen, kematian ikan, dan harga aktual.
- [ ] Evaluasi ulang model dengan split kronologis/rolling-origin pada data nyata.
- [ ] Update kalender Idul Fitri di `forecast_engine.py` setiap tahun berdasarkan tanggal resmi.
- [ ] Simpan data upload ke backend/database, bukan hanya session Streamlit.
- [ ] Lindungi Streamlit/API dengan autentikasi; batasi CORS ke origin web yang tepat.
- [ ] Pastikan tim Full-stack melakukan uji akses, responsif, dan hak akses pada route admin.

---

**Entry point Streamlit:** `app.py`  
**Forecast engine:** `forecast_engine.py`  
**Opsional API:** `api.py`

## 7. Deploy dengan Docker (opsional)

```bash
docker build -t gurami-dashboard .
docker run --rm -p 8501:8501 gurami-dashboard
```

Bila API dibutuhkan, jalankan sebagai service/container terpisah dengan command `uvicorn api:app --host 0.0.0.0 --port 8000` dan atur `CORS_ORIGINS`.

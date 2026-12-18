# Panduan Label Intent – Data Chatbot Tim AI Engineer

Panduan ini dipakai untuk memberi label pada dataset intent (`data/sintetis/chatbot/`) dan untuk menulis kalimat uji manual (`kalimat_uji_manual.csv`). Format disepakati dengan tim AI Engineer. Seluruh kalimat adalah **data sintetis** (`sumber_data = sintetis`): UMKM tidak bisa memberikan contoh chat WhatsApp pelanggan karena privasi pelanggan (jawaban UMKM 5 Des 2026, `docs/catatan_gathering.md` bagian 7), sehingga gaya bahasa pelanggan di dataset ini adalah **asumsi**, bukan tiruan chat asli.

## 1. Label

| Label | Dipakai jika pesan pelanggan… | Arah alur di chatbot |
|---|---|---|
| `tanya_produk` | menanyakan informasi produk atau toko: harga per kg, ukuran (ekor per kg), stok dan kapan tersedia, cara pengambilan (lokasi, COD, antar), ongkir, pembersihan ikan, lokasi, jam buka, minimal pembelian, apakah harga bisa ditawar (tanpa menyebut jumlah beli), termasuk produk yang **tidak dijual** | dijawab sistem RAG |
| `pemesanan` | menyatakan mau membeli, memberi rincian pesanan (berat, ekor, waktu, cara ambil, alamat), mengubah atau membatalkan pesanan, menanyakan status pesanannya dengan nada netral, menawar harga dengan menyebut jumlah beli, atau menanyakan cara memesan | alur pemesanan (WhatsApp pemilik) |
| `keluhan` | menyampaikan ketidakpuasan atau masalah yang **sudah terjadi**: ikan mati, lemas, atau tidak segar, ukuran atau berat tidak sesuai, pengiriman telat, ongkir tidak sesuai kesepakatan, chat lama tidak dibalas, pesanan salah atau kurang | diteruskan ke pemilik usaha |
| `lain_lain` | salam, terima kasih, pujian, basa-basi, pertanyaan di luar usaha (resep, otomotif, cuaca, tugas sekolah, dan sebagainya), teks acak atau angka saja | balasan umum atau penolakan sopan |

## 2. Aturan prioritas

Jika satu pesan memuat lebih dari satu maksud, pakai label dengan prioritas tertinggi:

**`keluhan` > `pemesanan` > `tanya_produk` > `lain_lain`**

Keluhan didahulukan karena diteruskan ke pemilik usaha. Salam di awal pesan diabaikan jika ada maksud lain ("Assalamualaikum, guramenya masih ada?" = `tanya_produk`).

## 3. Kasus batas

Aturan kasus batas di bawah disepakati dengan tim AI Engineer.

| Contoh pesan | Label | Alasan |
|---|---|---|
| "ada bibit gurami?", "jual lele juga?", "ada gurame bakar?" | `tanya_produk` | Tetap pertanyaan produk; RAG menjawab bahwa produk itu tidak dijual (UMKM hanya menjual gurami konsumsi, tidak menjual bibit, tidak ada gurami olahan; jawaban 5 Des) |
| "bisa dibersihin? ada biayanya?" | `tanya_produk` | Pertanyaan layanan. Biaya membersihkan tidak disebut UMKM, jadi chatbot tidak boleh menyebut angka |
| "bisa COD ke Diwek?" | `tanya_produk` | Pertanyaan layanan, belum ada pesanan |
| "pesan 2 kg COD ke Diwek ya" | `pemesanan` | Ada rincian pesanan |
| "cara pesannya gimana?" | `pemesanan` | Menanyakan cara memesan masuk alur pemesanan. Balasannya berisi cara memesan dan tautan WhatsApp pemilik (sebutkan berat, cara ambil, alamat), bukan langsung "pesanan dicatat" |
| "harganya bisa nego ga?" | `tanya_produk` | Menanyakan kebijakan tawar tanpa jumlah beli. Dijawab RAG dari fakta "harga bisa ditawar langsung dengan pemilik lewat WhatsApp" |
| "5 kilo bisa kurang?" | `pemesanan` | Menawar dengan jumlah beli; diteruskan ke pemilik |
| "harga sekilo berapa?" | `tanya_produk` | Hanya bertanya harga |
| "kemarin ikannya kecil, sekarang mau pesan lagi 2 kg" | `keluhan` | Dua maksud; keluhan diutamakan |
| "pesanan saya sudah dikirim belum?" | `pemesanan` | Menanyakan status pesanan dengan nada netral |
| "kok belum nyampe, udah 3 jam" | `keluhan` | Menanyakan status dengan nada kesal; masalah yang sudah terjadi |
| "ikannya enak, keluarga suka" | `lain_lain` | Pujian, tidak ada pertanyaan atau pesanan |
| "resep gurame bakar gimana?", "cara budidaya gurame?" | `lain_lain` | Topik gurami, tetapi bukan tentang produk atau usaha |
| "asdfgh", "12345" | `lain_lain` | Teks acak atau angka saja |

Batasan balasan chatbot: chatbot tidak pernah memberi potongan harga sendiri. Semua tawar-menawar diputuskan pemilik lewat WhatsApp.

## 4. Cara menulis kalimat uji manual

File: `data/sintetis/chatbot/kalimat_uji_manual.csv` (UTF-8, pemisah koma). Kolomnya sama dengan dataset intent:

| Kolom | Isi |
|---|---|
| `id_teks` | `MN001`, `MN002`, dan seterusnya (unik) |
| `teks` | kalimat pelanggan, ditulis apa adanya (boleh huruf kecil, singkatan, typo); jika ada koma, apit dengan tanda kutip |
| `intent` | salah satu dari empat label di bagian 1 |
| `id_kelompok` | sama dengan `id_teks` (setiap kalimat manual adalah kelompoknya sendiri) |
| `cara_buat` | `tulis_manual` (kalimat ditulis manual oleh tim DS, bukan dari templat) |
| `sumber_data` | `sintetis` |
| `catatan` | alasan label jika kalimatnya termasuk kasus batas; boleh kosong |

Aturan:
- File berisi 60 kalimat (15 per intent). Data uji selalu 40 kalimat per intent: sisanya diisi generator dari kerangka kalimat uji.
- Jangan memakai nama, nomor telepon, atau alamat orang sungguhan.
- Jangan menyalin atau sekadar mengubah sedikit kalimat dari `intent_latih.csv`. Generator (`src/buat_data_intent.py`) berhenti dengan pesan jika ada kalimat manual yang sama atau sangat mirip (kemiripan trigram karakter 0,50 atau lebih) dengan data latih, lalu menampilkan kalimat latih yang paling mirip. Kalimat yang ditolak ditulis ulang.
- Tulis dengan gaya yang berbeda-beda (pendek dan panjang, formal dan santai) supaya data uji tidak hanya mengikuti pola kerangka.
- Setelah file diisi, jalankan dari root repo: `python src/buat_data_intent.py --seed 2026`.

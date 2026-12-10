# Panduan Label Intent – Data Chatbot Tim AI Engineer

Panduan ini dipakai untuk memberi label pada dataset intent (`data/sintetis/chatbot/`) dan untuk menulis kalimat uji manual (`kalimat_uji_manual.csv`). Format disetujui tim AI Engineer pada 5 Desember 2026. Seluruh kalimat adalah **data sintetis** (`sumber_data = sintetis`): UMKM tidak bisa memberikan contoh chat WhatsApp pelanggan karena privasi pelanggan (jawaban UMKM 5 Des 2026, `docs/catatan_gathering.md` bagian 8), sehingga gaya bahasa pelanggan di dataset ini adalah **asumsi**, bukan tiruan chat asli.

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

Aturan kasus batas di bawah sudah dikonfirmasi tim AI Engineer (5 Des 2026).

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
| `cara_buat` | `tulis_manual` (artinya kalimat ditulis sendiri oleh Arbaz; kalimat dari orang atau alat lain tidak boleh diberi nilai ini) |
| `sumber_data` | `sintetis` |
| `catatan` | alasan label jika kalimatnya termasuk kasus batas; boleh kosong |

Aturan:
- File awalnya hanya berisi baris judul kolom. Semua baris di dalamnya harus ditulis sendiri oleh Arbaz (60 kalimat, 15 per intent, dimasukkan 5 Des 2026 tanpa diubah).
- Target ±15 kalimat per intent. Data uji selalu 40 kalimat per intent: sisanya diisi generator dari kerangka kalimat uji.
- Jangan memakai nama, nomor telepon, atau alamat orang sungguhan.
- Jangan menyalin atau sekadar mengubah sedikit kalimat dari `intent_latih.csv`. Generator (`src/buat_data_intent.py`) berhenti dengan pesan jika ada kalimat manual yang sama atau sangat mirip (kemiripan trigram karakter 0,50 atau lebih) dengan data latih, lalu menampilkan kalimat latih yang paling mirip. Kalimat yang ditolak ditulis ulang oleh Arbaz, tidak diubah oleh orang lain atau alat.
- Tulis dengan gaya yang berbeda-beda (pendek dan panjang, formal dan santai) supaya data uji tidak hanya mengikuti pola kerangka.
- Setelah file diisi, jalankan dari root repo: `python src/buat_data_intent.py --seed 2026`.

### Contoh format (BUKAN kalimat uji)

Baris di bawah hanya **contoh format** yang disiapkan saat menulis panduan ini. Contoh ini **tidak ditulis Arbaz**, jadi tidak boleh dimasukkan ke `kalimat_uji_manual.csv` dan tidak boleh diberi `cara_buat = tulis_manual`. Jangan disalin atau diubah sedikit; tulis kalimat sendiri.

```
id_teks,teks,intent,id_kelompok,cara_buat,sumber_data,catatan
MN001,stok gurami hari ini ready ga mas? yg sedang aja,tanya_produk,MN001,tulis_manual,sintetis,
MN002,"Permisi, kalau beli disana bisa sekalian dibersihin sisiknya?",tanya_produk,MN002,tulis_manual,sintetis,pertanyaan layanan pembersihan
MN003,ada jual bibit gurami juga gak kak,tanya_produk,MN003,tulis_manual,sintetis,produk tidak dijual tetap tanya_produk
MN004,"Mas aku pesen 2 kilo ya, ambil sabtu sore",pemesanan,MN004,tulis_manual,sintetis,
MN005,"fix ya mas 3 kilo, anter ke rumah di peterongan habis maghrib",pemesanan,MN005,tulis_manual,sintetis,
MN006,harganya masih bisa turun ga mas kalo borong 5 kilo,pemesanan,MN006,tulis_manual,sintetis,tawar harga untuk pembelian
MN007,Mas ikan yang kemarin dateng udah lemes semua,keluhan,MN007,tulis_manual,sintetis,
MN008,"kok timbangannya kurang ya, pesen 2 kg pas ditimbang ulang cuma 1,7",keluhan,MN008,tulis_manual,sintetis,
MN009,udh chat dari pagi blm dibales2 min,keluhan,MN009,tulis_manual,sintetis,
MN010,"makasih banyak mas, ikannya enak",lain_lain,MN010,tulis_manual,sintetis,pujian
MN011,mas tau bengkel motor deket situ ga,lain_lain,MN011,tulis_manual,sintetis,di luar usaha
MN012,resep gurame asam manis gimana ya,lain_lain,MN012,tulis_manual,sintetis,topik gurami tetapi bukan tentang usaha
```

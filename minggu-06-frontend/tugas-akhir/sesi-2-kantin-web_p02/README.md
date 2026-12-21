# Sesi 2 — Web Kantin Sekolah

Waktu: **60 menit**. Boleh memakai AI dan internet. Pahami kode yang kamu kumpulkan, karena trainer akan menanyaimu.

Penilaian dan peringkat: skenario yang lulus paling banyak menang. Kalau jumlahnya sama, yang **waktu commit terakhirnya lebih awal** menang. Hasil akhir wajib sudah di-push ke GitHub sebelum batas waktu yang diumumkan trainer.

**Penting: sesi ini dikerjakan di branch milikmu sendiri, bernama `kantin-web-pXX` (contoh: `kantin-web-p03`). Jangan push ke `main`.**

## Ceritanya

Minggu lalu kamu membuat API kantin SD Harapan. Sekarang tim backend sudah menyalakan API itu, dan Mas Bayu memberimu tugas dari tim frontend: **buat web pemesanan kantin**. Siswa melihat menu, memilih jumlah, lalu memesan. Bu Siti, pengelola kantin, bisa membatalkan pesanan dan menambah menu baru. Web hanya boleh bicara dengan API, tidak boleh menyentuh database.

## Cara mulai

**Terminal 1: nyalakan API kantin.** Server ini menyimpan data di memori, jadi tidak perlu MySQL. Matikan (`Ctrl+C`) lalu nyalakan lagi untuk mengembalikan data ke keadaan awal.

```text
cd ~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-2-kantin-web/server-kantin
```

```text
node server.js
```

**Yang harus muncul di layar:** `Server Kantin jalan di http://localhost:8000`. Biarkan terminal ini menyala.

**Terminal 2: buat branch dan folder kerjamu** (ganti `p00` dengan ID-mu, huruf kecil):

```text
cd ~/seti-isd-materi
```

```text
git switch main
```

```text
git pull
```

```text
git switch -c kantin-web-p00
```

```text
cd minggu-06-frontend/tugas-akhir/sesi-2-kantin-web
```

```text
cp -r kantin-web kantin-web-p00
```

```text
cd kantin-web-p00
```

```text
cp .env.example .env
```

```text
npm install
```

```text
code .
```

Di VS Code, buka **Terminal 3** dan jalankan `npm run dev`, lalu buka alamat yang muncul (biasanya `http://localhost:5173`). Folder `kantin-web` (tanpa ID) adalah kerangka asli: **jangan diubah**. Kerjakan hanya di folder yang ada ID-mu.

Kerangka berisi `src/api.js` (fungsi `request` sudah jadi, fungsi endpoint kamu tulis sendiri) dan `src/App.jsx` yang masih kosong.

## Data awal

| id | name | category | price | stock |
| --- | --- | --- | --- | --- |
| 1 | Nasi Goreng | makanan | 12000 | 20 |
| 2 | Mi Ayam | makanan | 10000 | 15 |
| 3 | Roti Bakar | makanan | 8000 | 0 |
| 4 | Es Teh | minuman | 3000 | 50 |
| 5 | Jus Jeruk | minuman | 7000 | 10 |
| 6 | Air Mineral | minuman | 4000 | 30 |

## API yang tersedia

Semua balasan error berbentuk `{"detail": "..."}`. Khusus `422` (data tidak sesuai aturan), `detail` berupa daftar. Fungsi `request` di `api.js` sudah mengubah keduanya menjadi satu teks pesan.

| Method | Path | Fungsi | Sukses |
| --- | --- | --- | --- |
| `GET` | `/v1/menus?category=` | Daftar menu. `category` boleh `makanan` atau `minuman`; tanpa `category` berarti semua | `200` |
| `POST` | `/v1/menus` | Tambah menu. Body: `{"name": "Teh Manis", "category": "minuman", "price": 4000, "stock": 25}` | `201` |
| `POST` | `/v1/orders` | Buat pesanan. Body: `{"menu_id": 4, "qty": 2}` | `201` |
| `GET` | `/v1/orders` | Daftar pesanan | `200` |
| `POST` | `/v1/orders/{id}/batal` | Batalkan pesanan, stok kembali | `200` |

Aturan API (sudah dijaga server, web hanya perlu menampilkan pesannya): `price` kelipatan 500 antara 1000 dan 50000, `qty` 1 sampai 10, nama menu tidak boleh kembar, subtotal 50000 ke atas dapat diskon 10% (`total` di balasan sudah dihitung server). Angka harus dikirim sebagai **angka**, bukan teks.

## Yang harus dibuat

**Menu**

1. Daftar menu dari API tampil: nama, harga, dan stok tiap menu.
2. Harga berformat rupiah dengan titik ribuan, tanpa spasi: `Rp12.000`.
3. Stok `0` tampil **Habis** dan tombol Pesan tidak bisa diklik.
4. Ada pilihan kategori **Semua / Makanan / Minuman**. Memilihnya mengambil ulang menu dari API dengan `category` yang sesuai (pilihan Semua tidak mengirim `category`).
5. Saat data sedang diambil, tampil tulisan memuat. Kalau daftar kosong, tampil **Belum ada menu.** Kalau API tidak bisa dihubungi, tampil kotak pesan error yang jelas, bukan halaman putih.

**Pesan**

6. Tiap menu punya kolom jumlah (bawaan 1) dan tombol **Pesan**. Klik Pesan mengirim pesanan.
7. Pesanan berhasil: tampil pesan sukses berisi **total dari balasan API** dalam format rupiah, dan stok di daftar menu langsung ikut berkurang.
8. Pesanan gagal (misalnya stok tidak cukup): tampil pesan dari API, stok tidak berubah.
9. Selama pesanan dikirim, tombol Pesan tidak boleh bisa diklik lagi, supaya klik dua kali tidak membuat dua pesanan.
10. Setelah halaman dimuat ulang, data harus tetap sesuai server (stok yang berkurang tidak kembali).

**Bonus**

11. Daftar pesanan tampil, lengkap dengan statusnya (`baru` atau `batal`), dan ikut diperbarui setiap ada pesanan baru.
12. Pesanan berstatus `baru` punya tombol **Batal**. Setelah dibatalkan, statusnya berubah, stok menu bertambah lagi, dan tombolnya hilang atau tidak bisa diklik.
13. Formulir tambah menu (nama, kategori, harga, stok). Berhasil: menu baru muncul di daftar dan formulir kosong lagi. Gagal (nama kembar, harga tidak valid, dan sebagainya): pesan dari API tampil dan daftar tidak berubah.

**Kode**

14. `npm run build` harus berhasil.
15. Pemanggilan `fetch(` hanya ada di `src/api.js`. Alamat `localhost:8000` tidak ditulis di file lain.

## Nama elemen yang wajib dipakai

Penilaian otomatis mencari elemen lewat atribut `data-testid`. Pakai **persis** nama ini. `<id>` diganti id dari API (contoh: `menu-4-pesan`).

| `data-testid` | Elemen |
| --- | --- |
| `filter-kategori` | `<select>` dengan nilai opsi `""` (Semua), `makanan`, `minuman` |
| `memuat` | Tulisan memuat. Hanya ada saat menu sedang diambil |
| `kosong` | Tulisan Belum ada menu. Hanya ada kalau daftar kosong |
| `error` | Kotak pesan error (memuat data maupun aksi). Hanya ada saat ada error, dan hilang saat aksi berikutnya dimulai |
| `pesanan-sukses` | Pesan sukses setelah pesan berhasil, memuat total dalam rupiah |
| `menu-<id>` | Satu menu di daftar |
| `menu-<id>-nama` | Nama menu |
| `menu-<id>-harga` | Harga, contoh `Rp12.000` |
| `menu-<id>-stok` | Stok, berisi angkanya (contoh `Stok: 20`) atau kata `Habis` |
| `menu-<id>-qty` | `<input type="number">` jumlah pesanan |
| `menu-<id>-pesan` | Tombol Pesan |
| `daftar-pesanan` | Pembungkus daftar pesanan |
| `pesanan-<id>` | Satu pesanan, memuat total dalam rupiah |
| `pesanan-<id>-status` | Status pesanan, isinya `baru` atau `batal` |
| `pesanan-<id>-batal` | Tombol Batal |
| `form-nama`, `form-harga`, `form-stok` | Kolom isian formulir tambah menu |
| `form-kategori` | `<select>` kategori di formulir (`makanan` atau `minuman`) |
| `form-simpan` | Tombol Simpan formulir |

## Memeriksa pekerjaanmu

Tidak ada alat cek otomatis. Kamu sendiri yang memastikan web-mu sesuai aturan di atas, sambil membuka **DevTools → Network** untuk melihat request yang dikirim. Penilaian memakai banyak skenario yang tidak diperlihatkan, jadi coba sebanyak mungkin kasus: yang berhasil, yang gagal, API dimatikan, dan klik cepat dua kali.

Setiap kali kamu memesan, membatalkan, atau menambah menu, data di server ikut berubah. Untuk mengembalikan data ke keadaan awal, matikan server di Terminal 1 (`Ctrl+C`) lalu nyalakan lagi dengan `node server.js`.

## Menyimpan dan mengumpulkan

Dari folder `kantin-web-p00` (ganti `p00` dengan ID-mu). Jangan lupa `.env` tidak boleh ikut ke Git.

```text
git status
```

```text
git add .
```

```text
git commit -m "Kantin web: <ringkasan pekerjaanmu>"
```

```text
git push -u origin kantin-web-p00
```

Boleh push berkali-kali selama waktu sesi. Yang dinilai adalah isi terakhir di branch-mu, dan waktu commit terakhir dipakai untuk menentukan peringkat.

## File yang kamu kerjakan

| File | Tugasmu |
| --- | --- |
| `src/api.js` | Tulis fungsi endpoint. `request` sudah jadi |
| `src/App.jsx` | Bangun halaman. Boleh dipecah ke `src/components/` |
| `src/index.css` | Boleh diubah, tampilan tidak dinilai |
| `.env` | Sudah ada isinya dari `.env.example`. Jangan di-push |
| `server-kantin/` | Jangan diubah |

## Checkpoint Tugas

Centang setiap baris setelah kamu mencobanya. Mulai dari data awal; jika data sudah berubah, matikan lalu nyalakan kembali server. Jangan restart server saat menguji data setelah halaman dimuat ulang.

| Checklist | Yang dicek | Cara cek dan hasil yang diharapkan |
| --- | --- | --- |
| ✔️ | Persiapan | Jalankan API dan web. API memberi pesan bahwa server berjalan dan halaman Kantin Sekolah terbuka. |
| ✔️ | Menu dan harga | Enam menu awal tampil dengan nama, stok, dan harga seperti `Rp12.000` tanpa spasi. |
| ✔️ | Filter kategori | Pilih Semua, Makanan, lalu Minuman. Daftar sesuai pilihan; Semua meminta `/v1/menus` tanpa `category`. |
| ✔️ | Stok habis | Roti Bakar bertuliskan **Habis** dan tombol Pesan tidak bisa diklik. |
| ✔️ | Loading, kosong, dan error | Loading terlihat saat menu diminta; daftar kosong menampilkan `Belum ada menu.`; API mati menampilkan pesan error, bukan halaman putih. |
| ✔️ | Pesanan berhasil | Jumlah awal adalah 1. Pesan Es Teh sebanyak 2: total dari API tampil sebagai `Rp6.000`, stok turun dari 50 menjadi 48, dan pesanan `baru` muncul. |
| ✔️ | Diskon | Pesan Mi Ayam sebanyak 5. Subtotal Rp50.000 mendapat diskon 10%, sehingga totalnya `Rp45.000`. |
| ✔️ | Pesanan gagal | Coba jumlah 0 atau 11 dan pesan saat stok tidak cukup. Error API tampil dan stok tidak berubah. |
| ✔️ | Cegah klik ganda | Klik Pesan dua kali dengan cepat. Hanya satu pesanan yang berhasil dibuat. |
| ✔️ | Data setelah reload | Muat ulang halaman tanpa mematikan API. Stok dan pesanan tetap sesuai data server. |
| ✔️ | Pembatalan | Batalkan pesanan `baru`. Status berubah menjadi `batal`, stok kembali, dan tombol Batal hilang. |
| ✔️ | Tambah menu | Menu valid muncul dan formulir kosong. Nama duplikat atau harga tidak valid seperti `11250` menampilkan error API dan tidak mengubah daftar. |
| ✔️ | API tidak tersedia | Matikan API lalu muat ulang halaman; pesan error terlihat. Menyalakan ulang API mengembalikan data ke keadaan awal. |
| ✔️ | `data-testid` dan kode | Nama `data-testid` persis seperti tabel di atas, `fetch()` hanya ada di `src/api.js`, dan alamat `localhost:8000` tidak ditulis di file lain. |
| ✔️ | Build | Jalankan `npm run build` dari folder frontend. Build harus berhasil tanpa error. |

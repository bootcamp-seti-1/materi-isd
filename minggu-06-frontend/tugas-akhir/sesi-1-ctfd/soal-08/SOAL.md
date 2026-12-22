# Soal 8 — Total yang Hilang

**Tingkat:** Hard · **Poin:** 300
**Folder:** `~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-08`

**Cerita.** Halaman keranjang Sakura Tasks menghitung total harga tiga barang yang diambil dari API. Totalnya selalu tercetak `0`. Dimas mengganti `forEach` dengan `Promise.all`, totalnya tidak lagi `0`, tetapi tetap salah. Kamu diminta menemukan kedua hal itu.

**Bahan.** File `muat.js`. Harga barang 1, 2, 3 adalah 10000, 20000, 30000, dan server menjawab barang 3 paling cepat, barang 1 paling lambat.

**Langkah awal.** Ketik di terminal Ubuntu, satu per satu:

```text
cd ~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-08
```

```text
node muat.js
```

Lihat hasilnya dulu. Lalu, di `muat.js`, ganti **hanya** baris `[1, 2, 3].forEach(async (id) => {` menjadi:

```js
await Promise.all([1, 2, 3].map(async (id) => {
```

dan baris penutupnya `});` (tepat di atas `console.log("TOTAL:", total);`) menjadi `}));`. Baris `total += await ambilHarga(id);` **jangan diubah**.

**Perintah:**

```text
node muat.js
```

**Pertanyaan.** Berapa total yang **seharusnya** benar untuk ketiga barang itu? Lalu, berapa nilai `TOTAL` yang tercetak setelah perubahan di atas?

**Cara menjawab.** Tulis total yang seharusnya, lalu total yang tercetak, dipisah koma tanpa spasi. Contoh bentuknya: `100,50`. Kirim jawabannya ke CTFd.

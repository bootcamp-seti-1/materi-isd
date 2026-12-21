# Soal 6 — Halaman Ketiga

**Tingkat:** Medium · **Poin:** 200
**Folder:** `~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-06`

**Cerita.** Web Sakura Tasks menampilkan 2 tugas per halaman, dan Bu Wati hanya melihat tugas yang sedang dikerjakan. Ia membuka **halaman ke-3** (halaman pertama bernomor 1) dan melihat tugas yang menurutnya tidak masuk akal. Kamu diminta memastikan apa yang sebenarnya dikirim dan diterima.

**Langkah awal: nyalakan server soal.** Buka terminal Ubuntu (Terminal 1), lalu ketik satu per satu:

```text
cd ~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/server-soal
```

```text
node server.js
```

**Yang harus muncul di layar:** `Server soal jalan di http://localhost:8100`. Biarkan Terminal 1 menyala. Ketik perintah `curl` di terminal lain (Terminal 2).

Data server disimpan di memori. Kalau datanya sudah berubah karena soal lain, matikan server dengan `Ctrl+C` lalu jalankan lagi perintah di atas.

**Perintah.** Ganti `...` dengan nilai `offset` yang benar untuk halaman ke-3:

```text
curl "http://localhost:8100/v1/tasks?status=doing&limit=2&offset=..."
```

Kalau mau lebih rapi: tambahkan `| python3 -m json.tool` di ujung perintah.

**Pertanyaan.** Berapa `offset` yang harus dikirim untuk halaman ke-3 dengan `limit=2`? Dan `id` tugas apa saja yang muncul (urut seperti di balasan)?

**Cara menjawab.** Tulis `offset`, lalu id-id tugas, semuanya dipisah koma tanpa spasi. Contoh bentuknya: `4,20,21`. Kirim jawabannya ke CTFd.

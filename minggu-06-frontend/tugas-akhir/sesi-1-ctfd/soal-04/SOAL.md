# Soal 4 — Gerbang CORS

**Tingkat:** Easy · **Poin:** 100
**Folder:** `~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-04`

**Cerita.** Web Sakura Tasks dijalankan Vite di `http://localhost:5173`. Tim backend bilang API sudah "dibuka untuk web", tetapi browser tetap memblokir dengan pesan CORS. `curl` tidak memblokir apa pun, jadi kamu harus membaca sendiri izin yang dikirim server.

**Langkah awal: nyalakan server soal.** Buka terminal Ubuntu (Terminal 1), lalu ketik satu per satu:

```text
cd ~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/server-soal
```

```text
node server.js
```

**Yang harus muncul di layar:** `Server soal jalan di http://localhost:8100`. Biarkan Terminal 1 menyala. Ketik perintah `curl` di terminal lain (Terminal 2).

Data server disimpan di memori. Kalau datanya sudah berubah karena soal lain, matikan server dengan `Ctrl+C` lalu jalankan lagi perintah di atas.

**Perintah:**

```text
curl -i -H "Origin: http://localhost:5173" "http://localhost:8100/v1/tasks?limit=1"
```

**Pertanyaan.** Jalankan perintah di atas. Apa isi header `access-control-allow-origin` pada balasannya? Dengan isi itu, apakah browser akan mengizinkan web di `http://localhost:5173` membaca balasan ini (jawab `ya` atau `tidak`)?

**Cara menjawab.** Tulis isi header persis seperti tampil, lalu `ya` atau `tidak`, dipisah koma tanpa spasi. Contoh bentuknya: `http://contoh.test,ya`. Kirim jawabannya ke CTFd.

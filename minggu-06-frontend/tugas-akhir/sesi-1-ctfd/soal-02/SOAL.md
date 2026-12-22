# Soal 2 — Hapus Tanpa Jawaban

**Tingkat:** Easy · **Poin:** 100
**Folder:** `~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-02`

**Cerita.** Dimas menulis tombol Hapus di web, tetapi setelah tugas terhapus, tampilannya malah error. Ia curiga ada yang aneh dengan balasan server untuk `DELETE`.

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
curl -i -X DELETE http://localhost:8100/v1/tasks/1
```

**Pertanyaan.** Jalankan perintah di atas. Berapa status code balasannya, dan berapa karakter isi body-nya (bagian di bawah baris kosong setelah header)?

**Cara menjawab.** Tulis status code, lalu jumlah karakter body, dipisah koma tanpa spasi. Contoh bentuknya: `200,15`. Kirim jawabannya ke CTFd.

# Soal 10 — PIN di Dalam Bundle

**Tingkat:** Hard · **Poin:** 300
**Folder:** `~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-10`

**Cerita.** Mas Bayu menaruh PIN admin di file `.env` supaya "aman", lalu menjalankan `npm run build`. Seorang pengguna iseng membuka DevTools dan membaca PIN itu dari file JavaScript yang diunduh browser. Kamu diminta membuktikannya.

**Bahan.** Hasil build di folder `dist/assets` (satu file JavaScript yang sudah dipadatkan) dan `.env.example`, yang menunjukkan nama-nama variabel di `.env` (isinya sengaja dikosongkan).

**Langkah awal.** Ketik di terminal Ubuntu, satu per satu:

```text
cd ~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-10
```

**Perintah.** Buka file di `dist/assets` lewat VS Code, atau cari dengan `grep`, misalnya:

```text
grep -o "pin[A-Za-z]*:\"[^\"]*\"" dist/assets/*.js
```

**Pertanyaan.** Berapa PIN admin yang bisa dibaca di dalam file build? Lalu, dari empat variabel di `.env.example`, satu variabel nilainya **tidak** ikut masuk ke file build. Apa nama variabel itu?

**Cara menjawab.** Tulis PIN, lalu nama variabel persis seperti di `.env.example`, dipisah koma tanpa spasi. Contoh bentuknya: `0000,VITE_CONTOH`. Kirim jawabannya ke CTFd.

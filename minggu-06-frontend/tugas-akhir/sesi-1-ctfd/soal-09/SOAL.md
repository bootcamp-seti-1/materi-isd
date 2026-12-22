# Soal 9 — Request Terakhir

**Tingkat:** Hard · **Poin:** 300
**Folder:** `~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-09`

**Cerita.** Pengguna mengeluh: setelah berganti filter lalu klik Berikutnya beberapa kali, daftarnya "melompat". Kamu diminta menemukan persis request apa yang dikirim web pada klik terakhir.

**Bahan.** File `simulasi.js`, tiruan halaman daftar tugas. Setiap request tidak dikirim ke server, hanya dicatat di array `catatan`. Ada tiga aksi: `bukaHalaman()`, `klikBerikutnya()`, dan `pilihFilter(nilai)`.

**Langkah awal.** Ketik di terminal Ubuntu, satu per satu:

```text
cd ~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-09
```

Buka `simulasi.js` di VS Code dan tulis skenario di bagian `TODO` (semua aksi dipanggil dengan `await`).

**Perintah:**

```text
node simulasi.js
```

**Pertanyaan.** Jalankan skenario ini berurutan: (1) buka halaman, (2) klik Berikutnya, (3) pilih filter `doing`, (4) klik Berikutnya, (5) klik Berikutnya. Apa `query string` (bagian setelah tanda `?`) dari request **terakhir**?

**Cara menjawab.** Tulis query string persis seperti tercatat, termasuk urutan parameternya. Contoh bentuknya: `limit=9&offset=99&status=contoh`. Kirim jawabannya ke CTFd.

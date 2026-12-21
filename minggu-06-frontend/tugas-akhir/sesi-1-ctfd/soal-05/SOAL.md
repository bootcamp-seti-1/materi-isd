# Soal 5 — Layar yang Tidak Berubah

**Tingkat:** Medium · **Poin:** 200
**Folder:** `~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-05`

**Cerita.** Di web Sakura Tasks, tombol Selesai kadang membuat tampilan berubah dan kadang tidak. Mas Bayu membuat tiruan kecil cara React memutuskan menggambar ulang, supaya kamu bisa melihat penyebabnya tanpa menjalankan React.

**Bahan.** File `state.js`. Baca komentarnya: React tidak menggambar ulang kalau state yang baru adalah objek atau array yang **sama persis** dengan yang lama. `layar` adalah salinan data saat gambar ulang terakhir.

**Langkah awal.** Ketik di terminal Ubuntu, satu per satu:

```text
cd ~/seti-isd-materi/minggu-06-frontend/tugas-akhir/sesi-1-ctfd/soal-05
```

```text
node state.js
```

Pelajari hasilnya dulu. Lalu, di `state.js`, **ubah Aksi B** supaya memakai cara yang sama dengan Aksi A. Ganti baris `tugas.set(daftar.map(...))` di Aksi B menjadi dua baris ini:

```js
daftar[1].status = "done";
tugas.set(daftar);
```

**Perintah:**

```text
node state.js
```

**Pertanyaan.** Setelah Aksi B diubah seperti di atas, berapa nilai `renderUlang`? Lalu, menurut `layar`, apa status tugas 1 dan status tugas 2?

**Cara menjawab.** Tulis `renderUlang`, status tugas 1, lalu status tugas 2, dipisah koma tanpa spasi. Contoh bentuknya: `5,doing,doing`. Kirim jawabannya ke CTFd.

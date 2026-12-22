# Soal 4 — Jejak di Log

**Tingkat:** Easy · **Poin:** 100
**Folder:** `~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-04`

**Cerita.** Klien melapor ada satu halaman yang sempat gagal total (status 500), dan banyak permintaan yang tidak ketemu (404).

**Bahan.** `api.log`.

**Langkah awal.** Ketik di terminal Ubuntu, satu per satu:

```text
cd ~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-04
```

```text
head -5 api.log
```

Pakai `grep` untuk menyaring. `grep -c` menghitung jumlah baris yang cocok.

**Pertanyaan.** Apa `request_id` permintaan yang berstatus `500`, dan berapa **permintaan** yang berstatus `404`?

**Cara menjawab.** `request_id`, lalu jumlah, dipisah koma tanpa spasi. Contoh bentuknya: `0a1b2c3d,7`. Kirim jawabannya ke CTFd.

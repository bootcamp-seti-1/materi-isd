# Soal 9 — Tugas yang Hilang

**Tingkat:** Hard · **Poin:** 300
**Folder:** `~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-09`

**Cerita.** Klien marah: tugas nomor **14** hilang dan mereka tidak merasa menghapusnya. Kamu hanya punya log server.

**Bahan.** `api.log` (ratusan baris).

**Langkah awal.** Ketik di terminal Ubuntu, satu per satu:

```text
cd ~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-09
```

```text
grep -c . api.log
```

Hati-hati: tidak semua percobaan menghapus berhasil, dan `grep "id=14"` juga menangkap `id=140` dan `id=141`.

**Pertanyaan.** Apa `request_id` permintaan yang **benar-benar menghapus** tugas 14, dan berapa kali sesudahnya tugas 14 diminta lagi lewat `GET` dan dibalas `404`?

**Cara menjawab.** `request_id`, lalu jumlah, dipisah koma tanpa spasi. Contoh bentuknya: `0a1b2c3d,7`. Kirim jawabannya ke CTFd.

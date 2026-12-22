# Soal 8 — Siapa yang Merusak Diskon?

**Tingkat:** Hard · **Poin:** 300
**Folder:** `~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-08`

**Cerita.** Diskon "belanja 100.000" dulu bekerja di versi `v1.0`, sekarang tidak. Ada lebih dari seratus commit sejak itu, dan pesan commitnya terlihat tidak berbahaya semua.

**Bahan.** `riwayat.bundle`, yaitu repo Git dalam satu berkas.

**Langkah awal.** Ketik di terminal Ubuntu, satu per satu:

```text
cd ~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-08
```

```text
git clone riwayat.bundle repo
```

```text
cd repo
```

```text
uv run --with pytest pytest -q
```

Cari commit **pertama** yang rusak dengan `git bisect`.

**Pertanyaan.** Apa nomor tiket (bentuknya `SKR-000`) pada pesan commit pertama yang merusak tes?

**Cara menjawab.** Nomor tiket saja. Contoh bentuknya: `SKR-000`. Kirim jawabannya ke CTFd.

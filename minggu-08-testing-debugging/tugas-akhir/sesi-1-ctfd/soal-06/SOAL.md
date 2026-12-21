# Soal 6 — Sudut yang Gelap

**Tingkat:** Medium · **Poin:** 200
**Folder:** `~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-06`

**Cerita.** Sebelum rilis, Mas Bayu ingin tahu baris mana di modul antrean klinik yang **tidak pernah dijalankan** tes.

**Bahan.** `antrean.py` dan `test_antrean.py`.

**Langkah awal.** Ketik di terminal Ubuntu, satu per satu:

```text
cd ~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-06
```

```text
uv run --with pytest --with pytest-cov pytest --cov=antrean --cov-report=term-missing
```

**Pertanyaan.** Nomor baris berapa saja yang muncul di kolom `Missing`?

**Cara menjawab.** Nomor baris urut dari kecil, dipisah koma tanpa spasi. Contoh bentuknya: `3,9,11`. Kirim jawabannya ke CTFd.

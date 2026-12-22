# Soal 10 — Tes yang Saling Ganggu

**Tingkat:** Hard · **Poin:** 300
**Folder:** `~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-10`

**Cerita.** Ada satu tes yang **lulus kalau dijalankan sendiri**, tetapi **gagal kalau dijalankan bersama**. Rina sudah dua jam menatap tes yang gagal dan tidak menemukan salahnya.

**Bahan.** `keranjang.py` dan `test_keranjang.py`.

**Langkah awal.** Ketik di terminal Ubuntu, satu per satu:

```text
cd ~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-10
```

```text
uv run --with pytest pytest -q
```

```text
uv run --with pytest pytest -q test_keranjang.py::test_dua_barang_dengan_ongkir
```

**Pertanyaan.** Tes mana yang sebenarnya **penyebab** kegagalan, dan variabel global apa yang ia rusak?

**Cara menjawab.** Nama fungsi tes penyebab, lalu nama variabel, dipisah koma tanpa spasi. Contoh bentuknya: `test_contoh,NAMA_VARIABEL`. Kirim jawabannya ke CTFd.

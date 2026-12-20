# Sesi 2 — Jaga Sakura Tasks sebelum rilis v1.0

Waktu: **60 menit**. Boleh memakai AI dan internet. Pahami kode yang kamu kumpulkan, karena trainer akan menanyaimu.

**Penting: sesi ini dikerjakan di repo `seti-isd-materi`, di branch milikmu sendiri bernama `testing-pXX`. Jangan push ke `main`.**

## Ceritanya

Sakura Tasks dari sprint kemarin akan dirilis `v1.0` besok. Malam ini seorang developer "merapikan" API-nya, lalu pergi tanpa menulis satu tes pun. Sekarang beberapa fitur yang kemarin lolos presentasi berperilaku salah.

Mas Bayu memberimu tiga tugas:

1. **Perbaiki** semua bug yang kamu temukan.
2. **Tulis tes** yang akan berteriak kalau bug itu, atau bug lain, muncul lagi.
3. **Pasang log**, supaya kejadian bisa ditelusuri.

Folder `sakura-api` adalah salinan API sprint. Ada **bug yang berbeda** dari yang kamu perbaiki di Hari 2.

## Cara mulai

**Ketik di terminal** (ganti `p00` dengan ID-mu):

```text
sudo service mysql start
```

```text
cd ~/seti-isd-materi
```

```text
git switch main
```

```text
git pull
```

```text
git switch -c testing-p00
```

```text
cd minggu-08-testing-debugging/tugas-akhir/sesi-2-sakura-test
```

```text
cp -r sakura-api sakura-api-p00
```

```text
cd sakura-api-p00
```

```text
cp .env.test.example .env.test
```

Buka `.env.test`, isi user dan password MySQL-mu. `DB_NAME` tetap `sakura_test` (database dari Hari 1). **Isinya dihapus dan diisi ulang di setiap tes.**

```text
uv run --env-file .env.test pytest
```

**Yang harus muncul di layar:** `1 passed`. Lalu `code .` untuk membuka folder.

Menjalankan server untuk mencoba lewat `/docs`:

```text
uv run --env-file .env.test fastapi dev main.py
```

## Aturan yang benar

Aturan lengkap ada di repo sprint, folder `tugas/rabu/` dan `tugas/kamis/`. Kalau kode berbeda dengan aturan itu, **kodenya yang salah**. Ringkasnya:

| Fitur | Aturan |
| --- | --- |
| Daftar tugas | Filter `status` dan `priority`; `limit` 1 sampai 100; `offset` = jumlah tugas yang dilewati |
| Tempat sampah | Tugas di sampah hilang dari daftar, detail (`404`), ringkasan proyek, statistik, dan ekspor |
| Riwayat | `buat`, `ubah`, `hapus` dicatat; hanya kolom yang nilainya **benar-benar berubah** |
| Komentar | Tugas harus ada (`404`); urut **terlama di atas** |
| Label | Ada satu id label tidak dikenal: `400`, label lama tidak berubah |
| Statistik | `persen` **dibulatkan** |
| Impor CSV | **Semua atau tidak sama sekali**; ada kesalahan: `422` |

Data awal sama dengan `db/seed.sql`: 3 proyek dan 8 tugas.

Cari judul (`q`), filter proyek, dan urutan (`sort`) **tidak** termasuk penilaian.

## Tugas tes

- Tulis tes di folder `tests/` (berkas `test_*.py`, boleh banyak berkas).
- Pakai fixture `client` dari `tests/conftest.py`. Data kembali ke awal di setiap tes. `conftest.py` **jangan diubah**.
- Tes **hanya lewat API** (`client.get`, `client.post`, dan seterusnya). Jangan mengimpor atau mengganti fungsi dari `routers/`.

Tesmu dinilai dengan cara ini: dijalankan pada versi API yang **benar** (tes yang gagal di sana tidak dihitung), lalu pada beberapa versi yang **sengaja dirusak**. Makin banyak versi rusak yang membuat tesmu gagal, makin tinggi nilainya. Jadi periksa status code **dan** isi balasan serta keadaan sesudahnya.

## Tugas logging

Pakai modul `logging`. Pesan harus **persis**:

| Kejadian | Logger | Level | Pesan |
| --- | --- | --- | --- |
| Tugas dibuat | `sakura.tasks` | INFO | `tugas dibuat id=%s project=%s` |
| Tugas tidak ditemukan | `sakura.tasks` | WARNING | `tugas tidak ditemukan id=%s` |
| Masuk sampah | `sakura.tasks` | INFO | `tugas dipindah ke sampah id=%s` |
| Dipulihkan | `sakura.tasks` | INFO | `tugas dipulihkan id=%s` |
| Impor berhasil | `sakura.tasks` | INFO | `impor selesai jumlah=%s` |
| Impor ditolak | `sakura.tasks` | WARNING | `impor ditolak kesalahan=%s` |
| Setiap permintaan | `sakura.http` | INFO | `%s %s -> %s` (method, path, status) |

Setiap respons juga memuat header `X-Request-ID` sepanjang **8 karakter**, berbeda tiap permintaan. Atur supaya baris log **tampil di terminal** server.

## Nilai (80 poin)

| Bagian | Poin |
| --- | --- |
| Bug diperbaiki | 40 |
| Mutu tes (versi rusak yang tertangkap) | 30 |
| Logging | 10 |

Kalau total sama, yang **waktu commit terakhirnya lebih awal** menang.

## File yang boleh diubah

`routers/`, `schemas.py`, `main.py`, `tests/test_*.py`, dan berkas baru buatanmu. **Jangan diubah:** `db.py`, folder `db/`, dan `tests/conftest.py` (saat penilaian diganti dengan versi asli).

## Mengumpulkan

```text
cd ~/seti-isd-materi
```

```text
git branch
```

Pastikan tanda `*` ada di depan `testing-p00`, **bukan** `main`.

```text
git add minggu-08-testing-debugging/tugas-akhir/sesi-2-sakura-test/sakura-api-p00
```

```text
git status
```

`.env.test` **tidak** boleh ada di daftar.

```text
git commit -m "Sesi 2: perbaikan bug, tes, dan log Sakura Tasks"
```

```text
git push -u origin testing-p00
```

Boleh push berkali-kali selama waktu sesi. Sesudah selesai, kembali ke `main` dengan `git switch main`.

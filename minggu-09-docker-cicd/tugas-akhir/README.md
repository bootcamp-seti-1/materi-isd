# Tugas Akhir Minggu 9 — Aplikasimu Sendiri, Dikemas dengan Docker

Dikerjakan **sendiri-sendiri**. Bahannya cukup dari [Hari 1](../hari-1-hands-on.md).

## Tugasmu

Buat aplikasi sesuai **judulmu sendiri**, lalu jalankan dengan Docker.

## Ketentuan

| No | Wajib |
| --- | --- |
| 1 | **Backend (BE):** API dengan FastAPI |
| 2 | **Frontend (FE):** web dengan React, terhubung ke BE |
| 3 | **Database:** MySQL, datanya tidak hilang setelah aplikasi dimatikan |
| 4 | **1 sampai 3 fitur**, misalnya lihat daftar, tambah, hapus |
| 5 | **Docker:** `docker compose up --build` menyalakan database, BE, dan FE sekaligus |
| 6 | **Repo:** `tugas-akhir-namaaplikasi` (Private) di organization `bootcamp-seti-1`. Repo ini dipakai untuk **penilaian akhir** |

**Nilai tambah (tidak wajib):** pytest, minimal 2 tes yang lulus.

Tiga fitur sederhana yang jalan lebih baik daripada sepuluh fitur yang error.

Ganti `namaaplikasi` dengan nama aplikasimu: huruf kecil, tanpa spasi, pisahkan dengan tanda `-`. Contoh: aplikasi "Catatan Tugas" menjadi `tugas-akhir-catatan-tugas`.

## Susunan folder

```text
tugas-akhir-namaaplikasi/
  api/                 kode BE, Dockerfile, .dockerignore
  web/                 kode FE, Dockerfile, nginx.conf, .dockerignore
  db/schema.sql        perintah membuat tabel
  docker-compose.yml
  .env.example         contoh isi .env
  .gitignore           memuat .env, .venv, node_modules
  README.md
```

## Urutan kerja

1. Tulis dulu di kertas: apa saja fiturmu dan tabel apa yang dibutuhkan.
2. Buat BE dan database, coba lewat `http://localhost:8000/docs`.
3. Buat FE, pastikan datanya muncul dari BE.
4. Baru bungkus dengan Docker.
5. Kirim ke GitHub.

## Cara membuat Docker-nya

Caranya sama dengan Hari 1. Buka lembarnya, salin, lalu sesuaikan.

| Berkas | Contoh di Hari 1 | Yang perlu kamu sesuaikan |
| --- | --- | --- |
| `api/Dockerfile` dan `.dockerignore` | Bagian C3 | Nama file utama, kalau bukan `main.py` |
| `web/Dockerfile`, `nginx.conf`, `.dockerignore` | Bagian E2 | Biasanya tidak ada |
| `docker-compose.yml` dan `.env.example` | Bagian F2 dan F3 | Nama database dan isi `environment` sesuai kode BE-mu |

Dua hal yang **berbeda** dari Hari 1:

- **Database:** kamu tidak perlu `docker-init.sh`. Di layanan `db`, pada `volumes`, cukup pakai dua baris ini:

  ```yaml
        - db-data:/var/lib/mysql
        - ./db/schema.sql:/docker-entrypoint-initdb.d/schema.sql:ro
  ```

- **CORS:** di BE, izinkan `http://localhost:8080` (Bagian D1).

Ingat:

- Dari BE di dalam Docker, alamat database adalah `db`, bukan `localhost`.
- `schema.sql` hanya dijalankan saat database masih kosong. Kalau kamu mengubahnya: `docker compose down -v`, lalu `up --build`.
- Ada error? Lihat tabel di Hari 1 Bagian G3.

## Yang dikumpulkan

Alamat repo-mu. Buat repo kosong di organization (tanpa README), lalu dari folder proyek:

```bash
git init -b main
git add .
git commit -m "feat: tugas akhir docker"
git remote add origin git@github.com:bootcamp-seti-1/tugas-akhir-namaaplikasi.git
git push -u origin main
```

`README.md` di repo-mu berisi: nama dan ID-mu, judul, daftar fitur, dan cara menjalankan.

## Cek sebelum mengumpulkan

- [ ] `docker compose up --build` jalan, web terbuka di `http://localhost:8080`
- [ ] Semua fitur bisa dipakai lewat web
- [ ] Setelah `docker compose down` lalu `up`, datanya masih ada
- [ ] `.env`, `node_modules`, dan `.venv` tidak ada di GitHub

## Penilaian

Trainer meng-`clone` repo-mu, menjalankan `cp .env.example .env`, lalu `docker compose up --build`.

| Yang dinilai | Poin |
| --- | --- |
| BE jalan | 20 |
| FE jalan dan terhubung ke BE | 20 |
| Data tersimpan di MySQL dan tidak hilang | 20 |
| `docker compose up --build` menyalakan ketiganya | 20 |
| Repo rapi, tanpa `.env`, `node_modules`, `.venv` | 10 |
| README | 10 |
| Nilai tambah: pytest | +10 |

Nilai maksimal 100. Kompeten: **70** ke atas.

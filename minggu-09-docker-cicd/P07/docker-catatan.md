# Catatan Praktikum Docker — P07

## 1. Container Pertama: MySQL (Bagian B5)
- **Perintah B1:** `docker run --name sakura-db -e MYSQL_ROOT_PASSWORD=rahasia -e MYSQL_DATABASE=sakura_db -p 3307:3306 -d mysql:8.4`
  - `--name`: memberi nama container (`sakura-db`).
  - `-e`: mengatur variabel lingkungan root password dan nama database awal.
  - `-p 3307:3306`: memetakan port 3307 komputer host ke port 3306 container agar tidak bentrok dengan MySQL lokal.
  - `-d`: berjalan di latar belakang (*detached*).
- **Status & Efek `docker rm -f`:**
  - Saat berhenti (`docker stop`), `docker ps -a` berstatus `Exited` dan data tetap ada.
  - Saat container dihapus (`docker rm -f`), seluruh tabel dan 8 data tugas ikut hilang karena container bersifat fana (*ephemeral*); data persisten membutuhkan **volume**.

## 2. Ukuran Image API & Web (Bagian C4 & E3)
- `p07-api:latest` (`sakura-api:dev`): **400MB** (`python:3.12-slim` + `uv`).
- `p07-web:latest` (`sakura-web:dev`): **103MB** (jauh lebih kecil dari image `node:22-alpine` ratusan MB karena *multi-stage build* hanya menyalin folder `dist` ke `nginx:alpine`).

## 3. Eksperimen Volume & Cara Menjalankan Compose (Bagian F6 & F7)
- **Eksperimen Volume:** `docker compose down` mempertahankan data di volume `db-data`, sedangkan `docker compose down -v` menghapus volume sehingga database diinisialisasi ulang ke 8 tugas awal oleh `db/docker-init.sh`.
- **Cara Menjalankan Aplikasi:**
  1. `cp .env.example .env`
  2. Isi password pada `.env` (`MYSQL_ROOT_PASSWORD` dan `MYSQL_PASSWORD`)
  3. `docker compose up --build`
  - Web: `http://localhost:8080` | API: `http://localhost:8000`

## 4. Pemeriksaan Kebocoran Rahasia (Bagian G2)
- `docker compose exec api env` menampilkan `DB_PASSWORD` di runtime container yang berjalan.
- `docker history p07-api --no-trunc` bersih dari `DB_PASSWORD`, membuktikan rahasia tidak tertanam di layer image.

# Catatan Docker

## Cara menjalankan

1. Salin `.env.example` menjadi `.env`.
2. Ganti nilai `TODO_...` di `.env` dengan password yang kuat.
3. Jalankan `docker compose up --build`.

- Web: http://localhost:8080
- API: http://localhost:8000

## Hasil pengujian

- Ukuran image API: 400MB Usage / 97.4MB Content Size
- Ukuran image web: 103MB / 28.9MB
- Jumlah tugas yang tampil: 8
- Hasil uji data setelah `docker compose down` lalu `up -d`: Data Persist
- Hasil uji data setelah `docker compose down -v` lalu `up -d`: Data Reset
- Hasil pemeriksaan rahasia dengan `docker history`: Aman, tidak ada _secret_ yang bocor

## Penjelasan command

### Menyiapkan dan menjalankan

| Command | Penjelasan |
| --- | --- |
| `cp .env.example .env` | Membuat konfigurasi lokal dari contoh. Isi password di `.env`; jangan commit file ini. |
| `docker compose up --build` | Membangun image yang diperlukan, lalu menjalankan layanan database, API, dan web. Log ditampilkan di terminal. |
| `docker compose ps` | Melihat status layanan; tunggu database berstatus `healthy`. |
| `curl -s "http://localhost:8000/v1/tasks?limit=2"` | Mengirim permintaan ke API dan menampilkan paling banyak dua tugas dalam format JSON. |

### Memeriksa dan menghentikan

| Command | Penjelasan |
| --- | --- |
| `docker images` | Melihat image yang tersedia dan ukurannya. |
| `docker compose exec api env` | Menampilkan environment di container API; password ada di sini karena API perlu terhubung ke database. Jangan membagikan hasilnya. |
| `docker history <nama-image>` | Melihat lapisan dan instruksi pembentuk image; periksa agar password tidak tertanam di image. |
| `docker compose down` | Menghentikan dan menghapus container serta jaringan Compose; volume database tetap ada. |
| `docker compose down -v` | Seperti `down`, tetapi juga menghapus volume. **Data database akan hilang** dan inisialisasi berjalan lagi saat database dibuat ulang. |

### Instruksi di Dockerfile

| Instruksi | Penjelasan |
| --- | --- |
| `FROM` | Memilih image dasar untuk tahap build. |
| `WORKDIR` | Menentukan folder kerja di dalam image. |
| `COPY` | Menyalin file dari konteks build ke image, atau dari tahap build lain. |
| `RUN` | Menjalankan perintah saat image dibangun, misalnya memasang dependensi atau membangun web. |
| `ARG` / `ENV` | `ARG` menerima nilai saat build; `ENV` menetapkan environment dalam image/container. Nilai `VITE_API_URL` dipakai saat build web. |
| `EXPOSE` | Mendokumentasikan port yang digunakan aplikasi di dalam container; pemetaan ke komputer dilakukan lewat `ports` di Compose. |
| `CMD` | Menentukan perintah utama yang dijalankan ketika container dimulai. |

## Relasi Dockerfile dan file konfigurasi

Dockerfile membangun image dari **build context** (folder yang diberikan ke `docker build` atau `build.context` di Compose). `.dockerignore` menyaring file yang dikirim sebagai context; `COPY` hanya bisa mengambil file yang tidak diabaikan dan berada di dalam context.

| File | Bergantung pada / digunakan oleh | Dampak jika diubah |
| --- | --- | --- |
| `api/Dockerfile` | `docker-compose.yml` membangun API dari context `./api`. Saat build, Docker membaca `api/pyproject.toml` dan `api/uv.lock`, lalu menyalin kode API. | Build ulang image API. Perubahan dependency biasanya membuat lapisan instalasi dependency dijalankan lagi. |
| `api/.dockerignore` | Penyaringan context `./api` sebelum instruksi `COPY` dijalankan. | File yang cocok tidak akan tersedia untuk `COPY`; `.env` dan file lokal tidak ikut terkirim ke build. |
| `api/db.py`, `api/main.py` | `db.py` membaca konfigurasi database dari environment Compose. `main.py` mengizinkan origin frontend lewat daftar `allow_origins`, termasuk `http://localhost:8080`. | Perubahan kode memerlukan rebuild image API. Untuk mengizinkan origin frontend baru, ubah daftar di `main.py` lalu rebuild API. |
| `web/Dockerfile` | Compose membangun web dari context `./web`. Build memakai `package.json`, `package-lock.json`, source web, dan `nginx.conf`. | Build ulang image web. Perubahan dependency/source/nginx perlu masuk ke build baru. |
| `web/.dockerignore` | Penyaringan context `./web`; misalnya `node_modules`, `dist`, dan `.env` tidak dikirim ke build. | Mengatur file lokal apa yang boleh dipakai instruksi `COPY`. |
| `web/src/api.js` | Membaca `VITE_API_URL` yang dimasukkan sebagai build argument oleh Compose. Vite menanam nilainya ke berkas JavaScript hasil build. | Jika alamat API berubah, build ulang image web dengan nilai `VITE_API_URL` yang baru. |
| `web/nginx.conf` | Disalin Dockerfile web ke konfigurasi nginx pada image final. | Build ulang image web agar nginx memakai konfigurasi baru. |
| `.env.example` dan `.env` | Compose memakai variabel di `.env` untuk mengganti `${MYSQL_...}` pada `docker-compose.yml`. `.env.example` hanya template; Compose tidak otomatis membaca file itu. | Salin template ke `.env`, lalu isi nilai lokal. Jangan commit `.env` atau membagikan password. |
| `docker-compose.yml` | Menghubungkan tiga layanan: MySQL, API, dan web; mengatur build, environment, port, jaringan, healthcheck, volume, dan urutan kesiapan. | Jalankan ulang Compose agar perubahan konfigurasi diterapkan. Perubahan build args juga perlu rebuild layanan terkait. |
| `db/docker-init.sh` | Dipasang ke folder inisialisasi image MySQL dan dijalankan saat volume database masih kosong. Skrip membaca `db/schema.sql`, `db/seed.sql`, dan `db/migrations/*.sql` yang dipasang read-only. | Mengubah skrip atau SQL tidak otomatis mengubah database yang sudah ada. Untuk menginisialisasi ulang, hapus volume dengan `docker compose down -v` (data akan hilang). |
| `db-data` | Volume bernama yang dipasang ke `/var/lib/mysql` pada layanan `db`. | Menjaga data tetap ada ketika container dihentikan/dihapus; `down -v` juga menghapus volume. |

```mermaid
flowchart TD
  env[".env (disalin dari .env.example)"] --> compose["docker-compose.yml"]
  compose -->|build context ./api| apiDocker["api/Dockerfile"]
  apiIgnore["api/.dockerignore"] -. menyaring . . .-> apiDocker
  apiDocker --> apiImage["Image API"]
  compose -->|build context ./web| webDocker["web/Dockerfile"]
  webIgnore["web/.dockerignore"] -. menyaring . . .-> webDocker
  webDocker -->|COPY| nginx["web/nginx.conf"]
  webDocker --> webImage["Image web"]
  compose -->|environment DB_*| apiRun["Container API"]
  apiCode["api/db.py dan api/main.py"] --> apiRun
  apiCode -->|allow_origins mengizinkan localhost:8080| webRun["Container web"]
  compose -->|VITE_API_URL saat build| webImage
  webCode["web/src dan package*.json"] --> webDocker
  webImage --> webRun["Container web"]
  compose --> mysql["Container MySQL"]
  init["db/docker-init.sh"] --> sql["schema.sql, seed.sql, migrations/*.sql"]
  sql --> mysql
  volume["Volume db-data"] <--> mysql
  apiRun -->|DB_HOST=db lewat jaringan Compose| mysql
  webRun -->|browser meminta API di localhost:8000| apiRun
```

## Alternatif dengan CLI flags

Compose adalah cara praktis untuk mengelola seluruh stack; beberapa konfigurasi bisa diberikan langsung lewat opsi CLI. Flag ini berlaku untuk perintah tersebut saja dan tidak mengubah file konfigurasi.

| Kebutuhan | Alternatif CLI |
| --- | --- |
| Memilih file Compose atau file environment | `docker compose -f docker-compose.yml --env-file .env up` |
| Membangun image dan menjalankan stack di latar belakang | `docker compose up --build -d` |
| Memilih Dockerfile secara eksplisit | `docker build -f api/Dockerfile -t p10-api:dev api` (`-f` memilih Dockerfile; argumen terakhir adalah build context). |
| Memberi nilai API URL saat membangun web secara langsung | Dari folder proyek: `docker build -t p10-web:dev --build-arg VITE_API_URL=http://localhost:8000 ./web` |
| Memetakan port container ke host tanpa Compose | `docker run --rm -p 8080:80 p10-web:dev` (`-p host:container`) |
| Mengirim environment ke container tanpa menulis tiap `-e` | `docker run --rm --env-file api/.env -p 8000:8000 p10-api:dev` (file harus berisi semua variabel yang diperlukan API). |

`docker run -e` hanya memberi nilai ke container; ia **tidak** membuat database, jaringan, volume, atau urutan tunggu seperti konfigurasi Compose. Agar API berjalan mandiri, kamu juga perlu membuat jaringan dan container database, memberi alias host `db`, memasang data/inisialisasi database, serta mengatur semua variabel DB. CORS untuk `localhost:8080` tetap diatur melalui daftar `allow_origins` pada `api/main.py`, bukan environment. Karena itu, CLI cocok untuk uji satu container; Compose lebih sederhana untuk stack lengkap.

Untuk menggantikan jaringan dan volume Compose secara manual, Docker menyediakan `docker network create <nama>` lalu `docker run --network <nama> ...` untuk menghubungkan container, serta `docker volume create <nama>` lalu `docker run --mount source=<nama>,target=/var/lib/mysql ...` untuk menyimpan data database. Placeholder `<nama>` harus diganti dengan nama pilihanmu. `--env-file`/`-e`, `-p`, `--network`, dan `--mount` adalah opsi runtime; sedangkan `--build-arg` dan `-f` adalah opsi build. Hindari menaruh password asli langsung di argumen `-e` karena bisa terlihat di riwayat shell atau daftar proses.

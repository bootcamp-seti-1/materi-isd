# Hari 1 — Hands-on: Docker dari container pertama sampai Docker Compose

Ikuti langkahnya berurutan, ketik persis, dan cocokkan hasilmu di setiap titik cek. Penjelasan disampaikan trainer sambil mengetik.

Langkah yang judulnya memuat kata **Percobaan** atau **Eksperimen** (C5 dan F6) hanya untuk melihat sendiri cara kerja Docker. Isinya tidak dipakai di bagian berikutnya dan tidak di-commit.

**Minggu 9** (Docker, Deployment, dan CI/CD Dasar) · Hari 1 dari 3 · Selasa 22 Desember 2026 · sekitar 2 jam

## Hasil akhir yang dikejar hari ini

```text
seti-isd-materi/minggu-09-docker-cicd/P03/   (ganti P03 dengan ID-mu)
  api/
    Dockerfile        resep image API
    .dockerignore     berkas yang tidak ikut ke image
    db.py             port database bisa diatur lewat DB_PORT
    main.py           CORS mengizinkan localhost:8080
  web/
    Dockerfile        dua tahap: build React, sajikan dengan nginx
    nginx.conf
    .dockerignore
  db/docker-init.sh   mengisi database baru di container
  docker-compose.yml  db, api, web dalam satu berkas
  .env.example        contoh variabel (boleh di-commit)
  docker-catatan.md   catatan pribadi hasil percobaan
```

Semua pekerjaan ada di dalam folder ID-mu, di branch `docker-<id>` (mis. `docker-p03`). **Jangan push ke `main`.**

## Cerita singkat

Aplikasi Sakura Tasks sudah punya tes dan log. Tapi saat Mas Bayu mencoba memasangnya di komputer klien, hasilnya berantakan: versi Python berbeda, MySQL belum terpasang, `.env` salah, dan web tidak bisa menemukan API. "Di laptop saya jalan," kata seorang developer. Mas Bayu menjawab dengan satu kalimat: *"Bukan laptopmu yang akan dipakai klien."*

Hari ini kamu mengemas seluruh aplikasi (database, API, web) supaya **berjalan sama di mana pun, dengan satu perintah**. Besok (Hari 2) kamu memasang penjaga otomatis (CI/CD). Hari 3 adalah tugas akhir.

## Persiapan

- [ ] Docker sudah terpasang dan `docker run --rm hello-world` berhasil (Hari 0)
- [ ] Konsep image, container, Dockerfile, dan beda container dengan mesin virtual sudah dibaca (slide Hari 0)
- [ ] Repo `seti-isd-materi` ada di `~/seti-isd-materi` di dalam Ubuntu (WSL)
- [ ] Repo sprint Minggu 7 ada di `~/sakura-tasks-sprint` (berisi `api`, `web`, `db`); sumber salinan aplikasimu
- [ ] Port **8000** (API), **8080** (web), dan **3307** (MySQL latihan) tidak dipakai program lain

## Peta tiga hari

| Hari | Tanggal | Isi |
| --- | --- | --- |
| 1 | Sel 22 Des | A Cek kesiapan dan siapkan folder (10), B Container pertama (20), C Dockerfile API (25), D API ke database (15), E Dockerfile web (20), F Docker Compose (30), G Rahasia dan masalah umum (5) |
| 2 | Rab 23 Des | H CI: tes otomatis di GitHub (45), I CI untuk web dan build image (25), J CD dasar: rilis image dan penyebaran (30) |
| 3 | Kam 24 Des | Tugas akhir: sesi 1 kuis CTFd (60), sesi 2 praktik (60) |

## Aturan main

- Hari ini padat dan **dikerjakan sendiri-sendiri** di folder ID-mu (mis. `P03`) di dalam repo `seti-isd-materi`. Kerjakan sampai titik cek tiap bagian, lalu lanjut. Catatan singkat hasil percobaanmu (B, C, F) ditulis di `docker-catatan.md` di folder itu.
- Semua pekerjaan ada di **satu branch milikmu**, `docker-<id>` (mis. `docker-p03`). Simpan dengan **commit** di akhir bagian D, E, dan F (perintahnya ada di sana) dan `git push`. **Jangan push ke `main`** dan tidak perlu membuka PR.
- Rahasia (password, token) **tidak pernah** ditulis di Dockerfile, Compose, atau workflow. Gunakan variabel lingkungan, `.env` (diabaikan Git), dan *secrets* GitHub.

## Cara membaca lembar ini

| Label | Artinya |
| --- | --- |
| **Ketik di terminal** | Perintah yang kamu jalankan |
| **File:** / **Isi file:** | Berkas yang dibuat atau diubah beserta isinya |
| **Yang harus muncul di layar:** | Hasil yang benar; bila berbeda, buka Troubleshooting |
| **Dibahas trainer** | Dijelaskan di kelas |
| **Titik cek** | Daftar centang sebelum lanjut |

## Kamus mini

| Istilah | Artinya |
| --- | --- |
| **Image** | Cetak biru read-only berisi aplikasi dan semua yang dibutuhkannya |
| **Container** | Image yang sedang berjalan; proses terisolasi |
| **Dockerfile** | Resep tertulis untuk membuat image |
| **Registry** | Tempat menyimpan image (Docker Hub, `ghcr.io`) |
| **Volume** | Penyimpanan yang bertahan walau container dihapus |
| **Network** | Jaringan virtual yang menghubungkan container |
| **Compose** | Berkas YAML yang mendefinisikan banyak container sebagai satu aplikasi |
| **CI** | Continuous Integration: tes dan build otomatis pada setiap perubahan |
| **CD** | Continuous Delivery/Deployment: rilis otomatis atau semi-otomatis |
| **Workflow** | Berkas YAML di `.github/workflows/` yang mendefinisikan CI/CD di GitHub |
| **Runner** | Mesin sementara milik GitHub yang menjalankan workflow |

---

## Bagian A — Cek kesiapan dan siapkan folder (10 menit)

Konsep (image, container, Dockerfile, beda container dan mesin virtual) dan pemasangan Docker sudah dibahas di Hari 0. Hari ini langsung praktik; cukup pastikan tiga hal berikut.

### A1 — Docker menyala dan port kosong

**Ketik di terminal Ubuntu (WSL):**

```text
docker ps
```

**Yang harus muncul di layar:** tabel dengan judul kolom (boleh kosong). Bila muncul `Cannot connect to the Docker daemon`, jalankan `sudo service docker start`. Masalah lain: lihat tabel di `hari-0-instalasi-docker.md`.

```text
ss -ltn | grep -E ':(8000|8080|3307)\b' || echo "port bebas"
```

**Yang harus muncul di layar:** `port bebas`. Bila ada baris lain, hentikan program yang memakai port itu.

### A2 — Menyiapkan folder kerjamu

Repo `seti-isd-materi` dipakai bersama, jadi pekerjaanmu harus rapi di **folder dan branch milikmu**. Ganti `p03` / `P03` di bawah dengan ID-mu (huruf kecil untuk branch, huruf besar untuk folder).

**Ketik di terminal Ubuntu (WSL):**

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
git switch -c docker-p03
```

```text
mkdir -p minggu-09-docker-cicd/P03
```

Salin aplikasi dari repo sprint (kode lengkapnya ada di branch `beforeMain`). `rsync` melewati folder berat yang tidak perlu:

```text
git -C ~/sakura-tasks-sprint switch beforeMain
```

```text
rsync -a --exclude .venv --exclude node_modules --exclude __pycache__ --exclude .env ~/sakura-tasks-sprint/api ~/sakura-tasks-sprint/web ~/sakura-tasks-sprint/db minggu-09-docker-cicd/P03/
```

```text
cd minggu-09-docker-cicd/P03
```

```text
ls
```

**Yang harus muncul di layar:** folder `api`, `web`, `db`. Bila `rsync: command not found`, jalankan `sudo apt install -y rsync` lalu ulangi. Bila `git switch beforeMain` menolak karena ada perubahan yang belum disimpan, panggil trainer.

Simpan sebagai titik awal, supaya perubahan berikutnya mudah dilihat:

```text
git add .
```

```text
git commit -m "chore: salin Sakura Tasks ke P03"
```

```text
git push -u origin docker-p03
```

`git status` harus bersih dan `git log --oneline -1` menampilkan commit barumu. Mulai sekarang, **semua perintah dijalankan dari folder `~/seti-isd-materi/minggu-09-docker-cicd/P03`** kecuali disebut lain.

### Titik cek A

- [ ] `docker ps` menjawab tanpa error dan tanpa `sudo`
- [ ] Folder `P03`-ku (ID-ku) berisi `api`, `web`, `db` dan sudah di-commit di branch `docker-<id>`
- [ ] Port 8000, 8080, 3307 bebas

---

## Bagian B — Container pertama: MySQL (20 menit)

### B1 — Menjalankan database tanpa memasangnya

Ingat dari Hari 0: satu container menjalankan satu proses utama, jadi database mendapat container sendiri.

**Ketik di terminal:**

```text
docker run --name sakura-db -e MYSQL_ROOT_PASSWORD=rahasia -e MYSQL_DATABASE=sakura_db -p 3307:3306 -d mysql:8.4
```

| Bagian | Artinya |
| --- | --- |
| `--name sakura-db` | Nama container (supaya mudah dirujuk) |
| `-e VARIABEL=nilai` | Variabel lingkungan untuk proses di dalam container |
| `-p 3307:3306` | Sambungkan **port 3307 di komputermu** ke **port 3306 di dalam container**. Memakai 3307 supaya tidak bentrok dengan MySQL lokalmu |
| `-d` | Berjalan di latar belakang (*detached*) |
| `mysql:8.4` | Image: nama `mysql`, versi (tag) `8.4`. Diunduh otomatis dari Docker Hub |

**Yang harus muncul di layar:** baris `Unable to find image 'mysql:8.4' locally` dan proses unduh (beberapa menit untuk pertama kali), lalu satu baris panjang berisi **ID container**.

### B2 — Melihat dan memeriksa

```text
docker ps
```

**Yang harus muncul di layar:** satu baris container `sakura-db` dengan `STATUS` `Up ...` dan `PORTS` `0.0.0.0:3307->3306/tcp`.

```text
docker logs sakura-db
```

Tunggu sampai ada baris `ready for connections` (sekitar 20–40 detik). Bila belum ada, ulangi perintah setelah beberapa detik.

### B3 — Masuk ke dalamnya

```text
docker exec -it sakura-db mysql -uroot -prahasia sakura_db -e "SHOW TABLES"
```

**Yang harus muncul di layar:** kosong (belum ada tabel). Sekarang isi dengan skema, data awal, dan migrasi dari folder P03-mu:

```text
cd ~/seti-isd-materi/minggu-09-docker-cicd/P03
```

```text
docker exec -i sakura-db mysql -uroot -prahasia sakura_db < db/schema.sql
```

```text
docker exec -i sakura-db mysql -uroot -prahasia sakura_db < db/seed.sql
```

Tabel komentar, label, aktivitas, dan kolom penghapusan lunak hadir lewat **migrasi** (Minggu 7), jadi jalankan juga semuanya berurutan:

```text
for f in db/migrations/*.sql; do docker exec -i sakura-db mysql -uroot -prahasia sakura_db < "$f"; done
```

```text
docker exec -it sakura-db mysql -uroot -prahasia sakura_db -e "SELECT COUNT(*) AS jumlah FROM tasks"
```

**Yang harus muncul di layar:** `jumlah` bernilai `8`. Bedakan `-i` (menerima masukan dari pipa `<`) dan `-it` (terminal interaktif).

### B4 — Hidup dan mati container

```text
docker stop sakura-db
```

```text
docker ps -a
```

**Yang harus muncul di layar:** `sakura-db` dengan `STATUS` `Exited`. Datanya **masih ada** selama container tidak dihapus:

```text
docker start sakura-db
```

```text
docker exec -it sakura-db mysql -uroot -prahasia sakura_db -e "SELECT COUNT(*) FROM tasks"
```

Sekarang **hapus** containernya dan lihat apa yang terjadi pada datanya. Kita akan membuatnya lagi dari nol, jadi tidak ada yang rusak permanen:

```text
docker rm -f sakura-db
```

Buat container baru dengan perintah yang sama persis seperti B1:

```text
docker run --name sakura-db -e MYSQL_ROOT_PASSWORD=rahasia -e MYSQL_DATABASE=sakura_db -p 3307:3306 -d mysql:8.4
```

Tunggu sampai `docker logs sakura-db` menampilkan `ready for connections` (sekitar 20–40 detik), lalu:

```text
docker exec -it sakura-db mysql -uroot -prahasia sakura_db -e "SHOW TABLES"
```

**Yang harus muncul di layar:** kosong. **Tabelnya hilang**, padahal nama containernya sama. Itu pelajaran penting: **container itu fana**. Data yang harus bertahan butuh **volume** (Bagian F).

**Pulihkan isinya** karena container ini kita pakai lagi di Bagian D. Dari folder `P03`, jalankan tiga perintah ini (sama seperti di B3):

```text
docker exec -i sakura-db mysql -uroot -prahasia sakura_db < db/schema.sql
```

```text
docker exec -i sakura-db mysql -uroot -prahasia sakura_db < db/seed.sql
```

```text
for f in db/migrations/*.sql; do docker exec -i sakura-db mysql -uroot -prahasia sakura_db < "$f"; done
```

```text
docker exec -it sakura-db mysql -uroot -prahasia sakura_db -e "SELECT COUNT(*) AS jumlah FROM tasks"
```

**Yang harus muncul di layar:** `jumlah` bernilai `8` lagi. Container sudah pulih dan siap dipakai di Bagian D.

### B5 — Catatan

Buat `docker-catatan.md` (di folder `P03`-mu) dan tulis: (1) perintah B1 beserta arti tiap bagian dengan kata-katamu sendiri, (2) hasil `docker ps` dan `docker ps -a` yang kamu lihat, (3) apa yang terjadi pada data setelah `docker rm -f`.

### Titik cek B

- [ ] Container `sakura-db` berjalan (setelah dibuat ulang di B4) dan `jumlah` tugas bernilai 8
- [ ] Aku bisa membedakan `docker stop`, `docker rm`, dan `docker rm -f`
- [ ] Aku melihat sendiri data hilang bersama container
- [ ] Catatan B5 tertulis

---

## Bagian C — Dockerfile untuk API (25 menit)

### C1 — Dockerfile: resep image

Dockerfile adalah daftar instruksi **berurutan**. Tiap instruksi membuat satu **lapisan** (*layer*) yang disimpan dan bisa dipakai ulang (*cache*).

| Instruksi | Fungsi |
| --- | --- |
| `FROM` | Image dasar (titik awal) |
| `WORKDIR` | Folder kerja di dalam image |
| `COPY` | Menyalin berkas dari komputermu ke image |
| `RUN` | Menjalankan perintah saat **membangun** image |
| `ENV` | Mengatur variabel lingkungan |
| `EXPOSE` | Mendokumentasikan port yang dipakai aplikasi |
| `CMD` | Perintah yang dijalankan saat **container mulai** |

### C2 — Simpan pekerjaan di akhir tiap bagian

Kamu tidak perlu memikirkan Git sekarang. Di **akhir bagian D, E, dan F** nanti ada langkah "Kirim pekerjaanmu" berisi perintah `git add`, `git commit`, dan `git push` yang tinggal diketik. Sampai di sana, fokus ke Dockerfile.

### C3 — Menulis `api/Dockerfile`

**Ketik di terminal:**

```text
cd ~/seti-isd-materi/minggu-09-docker-cicd/P03
```

```text
code api/Dockerfile api/.dockerignore
```

**File:** `api/Dockerfile`

**Isi file:**

```dockerfile
FROM python:3.12-slim

# uv: pemasang paket yang sama dengan yang kita pakai di komputer
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# 1) Salin hanya berkas dependensi lebih dulu, supaya lapisan ini ter-cache
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# 2) Baru salin kode (sering berubah)
COPY . .

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

EXPOSE 8000

CMD ["fastapi", "run", "main.py", "--host", "0.0.0.0", "--port", "8000"]
```

| Baris | Kenapa begitu |
| --- | --- |
| `python:3.12-slim` | Versi Python **sama** untuk semua orang; varian `slim` jauh lebih kecil dari yang lengkap |
| `COPY pyproject.toml uv.lock ./` lalu `RUN uv sync` **sebelum** `COPY . .` | Dependensi jarang berubah, kode sering. Dengan urutan ini, mengubah satu baris kode **tidak** mengulang unduhan paket |
| `--frozen` | Memakai versi persis dari `uv.lock`; gagal bila tidak sinkron |
| `--no-dev` | Tidak memasang pytest dan kawan-kawannya di image rilis |
| `--no-install-project` | Hanya memasang dependensi; proyeknya (kode kita) disalin lewat `COPY . .` |
| `PYTHONUNBUFFERED=1` | Log langsung tampil, tidak tertahan di penyangga |
| `--host 0.0.0.0` | **Wajib** di container: bila hanya mendengarkan `127.0.0.1`, program di luar container tidak bisa mengaksesnya |
| `fastapi run` | Mode produksi (tanpa *auto-reload*), berbeda dengan `fastapi dev` |

**File:** `api/.dockerignore`

**Isi file:**

```text
.venv
__pycache__
*.pyc
.pytest_cache
.coverage
htmlcov
tests
.env
.env.*
!.env.example
*.log
```

`.dockerignore` mencegah berkas-berkas ini **ikut disalin** ke image. Terutama `.env`: tanpa ini, passwordmu ikut terkemas di dalam image dan bocor bila image dibagikan.

### C4 — Membangun dan menjalankan

```text
cd api
```

```text
docker build -t sakura-api:dev .
```

**Yang harus muncul di layar:** langkah-langkah bernomor (`[1/5] FROM ...`), lalu `naming to docker.io/library/sakura-api:dev`. `-t sakura-api:dev` memberi nama dan tag; titik `.` adalah **konteks build** (folder yang disalin).

Jalankan **tanpa** database dulu untuk melihat apa yang terjadi:

```text
docker run --rm -p 8000:8000 sakura-api:dev
```

**Yang harus muncul di layar:** error `KeyError: 'DB_USER'`. Itu **benar**: kita tidak memberi variabel lingkungan, dan `.env` sengaja tidak ikut ke image. Hentikan dengan `Ctrl+C` bila perlu. Cara memberi konfigurasi ada di Bagian D.

Periksa ukuran:

```text
docker images sakura-api
```

Catat ukurannya di catatan B5.

### C5 — Percobaan: lihat efek cache

> **Ini percobaan, bukan bagian aplikasi.** Tujuannya hanya melihat sendiri cara kerja cache build. Perubahan di langkah ini **tidak** dipakai di bagian berikutnya dan **tidak boleh di-commit**. Kalau waktumu mepet, boleh dilewati; bagian D tidak bergantung padanya.

**Percobaan 1 — ubah kode, dependensi tetap di-cache.**

1. Buka `api/main.py`, tambahkan satu baris komentar di mana saja, misalnya `# coba cache`. Simpan.
2. Bangun ulang:

```text
docker build -t sakura-api:dev .
```

**Yang harus muncul di layar:** langkah `uv sync` bertuliskan `CACHED` (tidak dijalankan ulang), dan hanya `COPY . .` yang diproses lagi. Bangunnya selesai dalam hitungan detik.

**Percobaan 2 — ubah dependensi, cache tidak terpakai.**

1. Buka `api/pyproject.toml`, tambahkan satu baris kosong di akhir file. Simpan. Jangan ubah versi paket.
2. Bangun ulang dengan perintah yang sama.

**Yang harus muncul di layar:** langkah `uv sync` **tidak** bertuliskan `CACHED`; paket dipasang ulang dan bangunnya lebih lama.

**Kenapa begitu:** Docker membangun image per baris Dockerfile dan memakai ulang hasil baris selama masukannya tidak berubah. Begitu satu baris berubah, semua baris di bawahnya diulang. Karena itu `COPY pyproject.toml uv.lock` + `uv sync` ditaruh **sebelum** `COPY . .`: kode sering berubah, dependensi jarang.

**Bersihkan:** hapus komentar dan baris kosong yang tadi kamu tambahkan di `main.py` dan `pyproject.toml`, lalu pastikan tidak ada yang tersisa:

```text
git status
```

**Yang harus muncul di layar:** `main.py` dan `pyproject.toml` tidak tercantum sebagai berubah.

### Titik cek C

- [ ] `docker build` berhasil dan image `sakura-api:dev` ada di `docker images`
- [ ] Aku bisa menjelaskan kenapa `COPY pyproject.toml uv.lock` ditulis sebelum `COPY . .`
- [ ] Aku mengerti kenapa `--host 0.0.0.0` wajib dan kenapa `.env` ada di `.dockerignore`
- [ ] Aku melihat langkah `CACHED` pada build kedua

---

## Bagian D — Menghubungkan API ke database di container (15 menit)

### D1 — Dua ubahan kecil pada `api/`

**Port database yang bisa diatur.** Selama ini `db.py` selalu memakai port 3306. Container kita memakai 3307 di komputermu. Di `api/db.py`, tambahkan satu baris di `DB_CONFIG`:

```python
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "127.0.0.1"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ["DB_USER"],
    "password": os.environ["DB_PASSWORD"],
    "database": os.environ.get("DB_NAME", "sakura_db"),
}
```

**Izinkan web di port 8080.** Web nanti disajikan dari `http://localhost:8080` (bukan 5173), dan API hanya menerima permintaan dari alamat yang terdaftar di CORS. Di `api/main.py`, pada `allow_origins=[...]` di `CORSMiddleware`, **tambahkan satu baris** `"http://localhost:8080",` di dalam daftarnya. Hasilnya:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://localhost:8080",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Hanya itu perubahannya di `main.py`; tidak perlu `import` baru. Kalau lupa, web di port 8080 tampil tetapi daftar tugasnya kosong dan Console browser berisi error `CORS`.

### D2 — Memberi konfigurasi ke container

Image `sakura-api:dev` dibangun di Bagian C, **sebelum** kamu mengubah `db.py` dan `main.py`, jadi isinya masih kode lama. Bangun ulang dulu (dari folder `api/`):

```text
docker build -t sakura-api:dev .
```

Pastikan `sakura-db` masih berjalan dan berisi 8 tugas (`docker ps`; bila belum ada, ulangi B1 dan B3), lalu:

```text
docker run --rm -p 8000:8000 --add-host=host.docker.internal:host-gateway -e DB_HOST=host.docker.internal -e DB_PORT=3307 -e DB_USER=root -e DB_PASSWORD=rahasia -e DB_NAME=sakura_db sakura-api:dev
```

| Bagian | Artinya |
| --- | --- |
| `host.docker.internal` | Nama khusus untuk "komputer induk" dari dalam container. Database kita ada di port 3307 komputer induk |
| `--add-host=host.docker.internal:host-gateway` | Membuat nama itu berfungsi di Linux/WSL juga (di Docker Desktop sudah otomatis) |
| `-e ...` | Variabel yang tadinya dibaca dari `.env` |

Di terminal lain:

```text
curl -s http://localhost:8000/v1/tasks?limit=2
```

**Yang harus muncul di layar:** JSON dua tugas dari database di container. API (di dalam container) berbicara ke database (di dalam container lain) lewat komputer induk. Cara ini **canggung**; Compose (Bagian F) menggantinya dengan jaringan yang rapi. Hentikan API dengan `Ctrl+C`.

### D3 — Kirim pekerjaanmu

```text
cd ..
```

```text
git add api/Dockerfile api/.dockerignore api/db.py api/main.py
```

```text
git commit -m "feat(api): tambah Dockerfile dan konfigurasi port DB serta asal CORS"
```

```text
git push -u origin docker-p03
```

Tidak perlu PR. Pastikan `git log --oneline -1` menampilkan commit barumu dan commit itu muncul di GitHub pada branch `docker-<id>`.

### Titik cek D

- [ ] API di container menjawab `curl` dari database di container
- [ ] `db.py` membaca `DB_PORT` dan `main.py` mengizinkan `http://localhost:8080` di CORS
- [ ] Commit `feat(api)` sudah di-push ke branch `docker-<id>`
- [ ] Aku bisa menjelaskan kenapa container tidak bisa memakai `localhost` untuk menjangkau database di container lain

---

## Bagian E — Dockerfile untuk web (20 menit)

### E1 — Kenapa dua tahap?

Web React butuh **Node dan ratusan paket** untuk **membangun** (`npm run build`), tetapi hasilnya hanya berupa **berkas statis** (HTML, JS, CSS) yang tidak butuh Node sama sekali. Image yang membawa Node ke produksi besar dan penuh hal yang tidak diperlukan. Solusinya *multi-stage build*: tahap pertama membangun, tahap kedua hanya membawa **hasilnya** ke server web kecil (nginx).

### E2 — Menulis berkasnya

```text
code web/Dockerfile web/nginx.conf web/.dockerignore
```

**File:** `web/Dockerfile`

**Isi file:**

```dockerfile
# Tahap 1: membangun
FROM node:22-alpine AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Vite menanam nilai ini ke dalam hasil build (bukan dibaca saat container jalan)
ARG VITE_API_URL=http://localhost:8000
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

# Tahap 2: menyajikan
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
```

| Bagian | Artinya |
| --- | --- |
| `AS build` | Memberi nama pada tahap pertama agar bisa dirujuk |
| `npm ci` | Memasang persis sesuai `package-lock.json` (lebih ketat dan cepat dari `npm install`; cocok untuk build) |
| `ARG VITE_API_URL` | Nilai yang diberikan **saat build**. Variabel `VITE_*` ditanam ke dalam JavaScript hasil build, jadi mengubahnya setelah image jadi **tidak berpengaruh** |
| `COPY --from=build` | Mengambil hanya folder `dist` dari tahap 1; Node dan `node_modules` tidak ikut |

**File:** `web/nginx.conf`

**Isi file:**

```text
server {
  listen 80;
  root /usr/share/nginx/html;
  index index.html;

  location / {
    try_files $uri $uri/ /index.html;
  }
}
```

`try_files ... /index.html` membuat alamat apa pun jatuh ke `index.html`, yang dibutuhkan aplikasi React dengan *routing* di sisi klien.

**File:** `web/.dockerignore`

**Isi file:**

```text
node_modules
dist
.env
.env.*
!.env.example
*.log
```

### E3 — Bangun dan jalankan

```text
cd web
```

```text
docker build -t sakura-web:dev --build-arg VITE_API_URL=http://localhost:8000 .
```

```text
docker run --rm -p 8080:80 sakura-web:dev
```

Buka `http://localhost:8080` di browser.

**Yang harus muncul di layar:** halaman Sakura Tasks tampil. Daftar tugas **belum muncul** bila API belum berjalan atau CORS belum mengizinkan `http://localhost:8080`; itu akan beres di Compose (Bagian F). Hentikan dengan `Ctrl+C`.

Bandingkan ukuran dua image. Keduanya sudah ada di komputermu: `sakura-web` adalah hasil akhir build, dan `node:22-alpine` adalah image tahap 1 yang diunduh otomatis saat build.

```text
docker images sakura-web
```

```text
docker images node
```

**Yang harus muncul di layar:** dua baris dengan kolom `SIZE`. Ukuran `sakura-web` **lebih kecil** daripada `node:22-alpine` (kira-kira puluhan MB berbanding ratusan MB; angka pastinya bisa berbeda di tiap komputer).

**Kenapa begitu:** tahap 1 butuh Node untuk membangun web, tetapi tahap 2 hanya mengambil folder `dist` hasil build, sehingga Node dan `node_modules` **tidak ikut** ke image akhir. Catat kedua ukuran itu di `docker-catatan.md`.

### E4 — Kirim pekerjaanmu

```text
cd ..
```

```text
git add web/Dockerfile web/nginx.conf web/.dockerignore
```

```text
git commit -m "feat(web): tambah Dockerfile dua tahap dengan nginx"
```

```text
git push -u origin docker-p03
```

### Titik cek E

- [ ] `docker build` untuk web berhasil dan halaman muncul di `localhost:8080`
- [ ] Aku bisa menjelaskan apa itu multi-stage build dan kenapa image akhir kecil
- [ ] Aku mengerti kenapa `VITE_API_URL` harus diberikan saat **build**
- [ ] Commit `feat(web)` sudah di-push

---

## Bagian F — Docker Compose (30 menit)

### F1 — Kenapa Compose?

Menjalankan tiga container dengan tiga perintah `docker run` panjang, lengkap dengan jaringan dan variabel, rawan salah dan susah diingat. Compose menulis semuanya sekali dalam satu berkas, lalu `docker compose up` menjalankan semuanya. Compose juga membuat **jaringan sendiri**: container saling menemukan lewat **nama layanan** (mis. `db`), tidak perlu `host.docker.internal`.

### F2 — Berkas rahasia lokal dan berkas contoh

Compose otomatis membaca berkas `.env` di **akar folder P03** untuk mengisi variabel `${...}` di `docker-compose.yml`.

**File:** `.env.example` (akar folder P03; berkas **contoh** yang boleh di-commit)

**Isi file:**

```text
MYSQL_ROOT_PASSWORD=ganti_dengan_password_root
MYSQL_DATABASE=sakura_db
MYSQL_USER=sakura
MYSQL_PASSWORD=ganti_dengan_password_aplikasi
```

Buat `.env` di akar folder P03 dari contoh ini (`cp .env.example .env`), isi password yang kuat, dan pastikan **`.env` sudah diabaikan Git** (`.gitignore` di akar repo sudah memuat `.env`).

### F3 — Inisialisasi database dan `docker-compose.yml`

Image MySQL menjalankan berkas di `/docker-entrypoint-initdb.d/` **sekali**, saat database baru dibuat. Skema kita tersebar: `schema.sql`, `seed.sql`, lalu migrasi bernomor (urutan sama dengan `db/reset.sh`). Satu skrip kecil menjalankan semuanya berurutan.

**File:** `db/docker-init.sh`

**Isi file:**

```bash
#!/bin/bash
# Dijalankan otomatis oleh image MySQL SEKALI saat database baru dibuat.
# Urutan sama dengan db/reset.sh: skema, data awal, lalu migrasi bernomor.
for berkas in /sakura-db/schema.sql /sakura-db/seed.sql /sakura-db/migrations/*.sql; do
  [ -e "$berkas" ] || continue
  echo "docker-init: $berkas"
  mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE" < "$berkas" || exit 1
done
```

Migrasi baru di masa depan otomatis ikut (asal berada di `db/migrations/` dengan nomor berurutan).

**File:** `docker-compose.yml` (akar folder P03)

**Isi file:**

```yaml
services:
  db:
    image: mysql:8.4
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}
      MYSQL_DATABASE: ${MYSQL_DATABASE}
      MYSQL_USER: ${MYSQL_USER}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD}
    volumes:
      - db-data:/var/lib/mysql
      - ./db:/sakura-db:ro
      - ./db/docker-init.sh:/docker-entrypoint-initdb.d/01-init.sh:ro
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "127.0.0.1", "-uroot", "-p${MYSQL_ROOT_PASSWORD}"]
      interval: 5s
      timeout: 5s
      retries: 20

  api:
    build: ./api
    environment:
      DB_HOST: db
      DB_USER: ${MYSQL_USER}
      DB_PASSWORD: ${MYSQL_PASSWORD}
      DB_NAME: ${MYSQL_DATABASE}
      LOG_LEVEL: INFO
    ports:
      - "8000:8000"
    depends_on:
      db:
        condition: service_healthy

  web:
    build:
      context: ./web
      args:
        VITE_API_URL: http://localhost:8000
    ports:
      - "8080:80"
    depends_on:
      - api

volumes:
  db-data:
```

| Bagian | Artinya |
| --- | --- |
| `services:` | Daftar container: `db`, `api`, `web` |
| `image:` / `build:` | Pakai image jadi (`mysql:8.4`) atau bangun dari folder (`./api`) |
| `${MYSQL_ROOT_PASSWORD}` | Diambil dari berkas `.env` di akar folder P03 |
| `volumes: db-data:/var/lib/mysql` | Menyimpan data MySQL di **volume bernama** `db-data` sehingga **bertahan** walau container dihapus |
| `./db:/sakura-db:ro` dan `docker-init.sh` ke `/docker-entrypoint-initdb.d/` | Skrip di folder itu dijalankan **sekali** saat database baru dibuat, dan membaca skema serta migrasi dari `/sakura-db`. `:ro` = hanya baca |
| `healthcheck` | Cara Docker memeriksa apakah database **benar-benar siap**, bukan sekadar sudah menyala |
| `DB_HOST: db` | **Nama layanan** `db` menjadi nama host di jaringan Compose |
| `depends_on ... service_healthy` | API baru dimulai **setelah** database sehat |
| `ports: "8000:8000"` | Membuka port ke komputermu (kiri komputer, kanan container) |

Perhatikan: API tidak memakai `root`, tetapi akun `MYSQL_USER` yang dibuat otomatis dan hanya berhak atas `MYSQL_DATABASE`. Prinsip hak akses minimum.

### F4 — Menjalankan

Matikan dulu container latihan lama agar port tidak bentrok:

```text
docker rm -f sakura-db
```

Lalu dari akar folder P03:

```text
docker compose up --build
```

**Yang harus muncul di layar:** Compose membuat jaringan dan volume, membangun `api` dan `web`, menjalankan `db`; lalu log berwarna dari tiga layanan. Tunggu sampai `db` menampilkan `ready for connections` dan `api` menampilkan `Application startup complete`. Pada percobaan pertama, pembangunan bisa 3–6 menit.

Di terminal lain:

```text
docker compose ps
```

**Yang harus muncul di layar:** tiga layanan, `db` berstatus `healthy`.

```text
curl -s http://localhost:8000/v1/tasks?limit=2
```

Buka `http://localhost:8080`. **Yang harus muncul di layar:** web Sakura Tasks dengan **8 tugas dari database di container** (halaman 1 berisi 5, halaman 2 berisi 3). Tambahkan satu tugas dan pastikan muncul.

### F5 — Perintah Compose sehari-hari

| Perintah | Fungsi |
| --- | --- |
| `docker compose up -d` | Jalankan semua di latar belakang |
| `docker compose logs -f api` | Ikuti log layanan `api` |
| `docker compose exec db mysql -u root -p` | Masuk ke database (akan meminta password) |
| `docker compose ps` | Status semua layanan |
| `docker compose build api` | Bangun ulang satu layanan |
| `docker compose down` | Hentikan dan hapus container (**data di volume tetap ada**) |
| `docker compose down -v` | Hentikan, hapus container **dan volume** (**data hilang**) |

### F6 — Eksperimen: data bertahan atau hilang?

1. Tambah tugas bernama `Uji volume` lewat web.
2. `docker compose down`, lalu `docker compose up -d`. **Tugas `Uji volume` masih ada**: itu fungsi volume.
3. `docker compose down -v`, lalu `docker compose up -d`. **Tugas itu hilang** dan data kembali ke 8 tugas awal, karena volume dihapus dan skrip inisialisasi berjalan lagi pada database yang baru.

Catat pengamatanmu di `docker-catatan.md`.

### F7 — Kirim pekerjaanmu

Tambahkan juga ringkasan **cara menjalankan** di `docker-catatan.md`: tiga perintah (`cp .env.example .env`, isi password, `docker compose up --build`) dan alamat web dan API. Lalu:

```text
git add docker-compose.yml db/docker-init.sh .env.example docker-catatan.md
```

```text
git commit -m "feat: tambah docker-compose untuk db, api, dan web"
```

```text
git push -u origin docker-p03
```

Sebelum push, **jalankan** `docker compose up --build` dan pastikan 8 tugas tampil di `localhost:8080`.

### Titik cek F

- [ ] `docker compose up --build` menjalankan db, api, dan web, dan web menampilkan 8 tugas
- [ ] Aku bisa menjelaskan fungsi `healthcheck` dan `depends_on: service_healthy`
- [ ] Aku melihat sendiri beda `down` dan `down -v` terhadap data
- [ ] `.env` tidak muncul di `git status`; `.env.example` ikut ter-commit
- [ ] Commit compose sudah di-push

---

## Bagian G — Variabel, kebocoran rahasia, dan masalah umum (5 menit)

### G1 — Tiga tempat nilai konfigurasi

| Tempat | Dipakai untuk | Terlihat di |
| --- | --- | --- |
| `.env` (akar folder P03) | Rahasia dan nilai per mesin | Hanya komputermu (diabaikan Git) |
| `environment:` di Compose | Menyambungkan nilai ke layanan | Repo (tanpa nilai rahasia, hanya `${NAMA}`) |
| `ARG` di Dockerfile | Nilai **saat build** (mis. `VITE_API_URL`) | Tertanam di image hasil build |

Prinsip: **rahasia tidak boleh tertanam di image.** Siapa pun yang memegang image bisa membacanya dengan `docker history` atau menjalankan `docker run ... env`.

### G2 — Latihan: cari kebocoran

Jalankan:

```text
docker compose exec api env
```

**Yang harus muncul di layar:** daftar variabel di dalam container API, termasuk `DB_PASSWORD`. Itu wajar: container butuh nilainya. Tetapi periksa bahwa nilai itu **tidak** ada di dalam image:

```text
docker history p03-api
```

(Nama image mengikuti nama folder dan layanan, mis. `p03-api`; sesuaikan dengan ID-mu, lihat `docker images`.) Cari tulisan `DB_PASSWORD` atau passwordmu di kolom `CREATED BY`; **tidak boleh ada**. Catat hasilnya.

### G3 — Troubleshooting umum Compose

| Gejala | Penyebab | Perbaikan |
| --- | --- | --- |
| `port is already allocated` | Port 8000, 8080, atau 3307 terpakai | `docker ps` (matikan container lama) atau `ss -ltnp \| grep 8000` |
| `api` mati dengan `KeyError: 'DB_USER'` | `.env` akar folder P03 tidak ada atau variabel tidak terisi | `cp .env.example .env` dan isi; `docker compose config` menampilkan hasil substitusi |
| `api` mati dengan `Can't connect to MySQL server on 'db'` | Database belum siap, atau `DB_HOST` bukan `db` | Pastikan `depends_on ... service_healthy`; `docker compose logs db` |
| Database tidak berisi tabel | Skrip inisialisasi hanya jalan pada volume **kosong** | `docker compose down -v` lalu `up` |
| Web menampilkan daftar kosong dan Console berisi `CORS` | `allow_origins` di `api/main.py` tidak memuat `http://localhost:8080` | Tambahkan alamat itu (langkah D1), lalu `docker compose up --build` |
| Web masih memanggil alamat lama setelah mengubah `VITE_API_URL` | Nilainya tertanam saat build | `docker compose build web` atau `up --build` |
| `Access denied for user 'sakura'` | Password di `.env` diubah setelah volume dibuat | `docker compose down -v` (data hilang) lalu `up` |

### Titik cek G

- [ ] Aku memastikan password tidak tertanam di image
- [ ] Aku bisa membaca tabel troubleshooting untuk mencari penyebab Compose gagal

---

## Jika ada masalah

| Gejala | Penyebab paling umum | Perbaikan |
| --- | --- | --- |
| Masalah Docker (`permission denied`, `Cannot connect to the Docker daemon`) | Instalasi atau daemon | Lihat tabel di `hari-0-instalasi-docker.md` |
| `docker build` lambat atau gagal mengunduh | Jaringan atau registry | Ulangi; periksa koneksi; tanya trainer bila terus gagal |
| `COPY failed: file not found` | Berkas ada di luar **konteks build** atau terkena `.dockerignore` | Periksa folder konteks dan isi `.dockerignore` |
| `uv sync --frozen` gagal: lockfile tidak sinkron | `pyproject.toml` diubah tanpa menjalankan `uv lock` | `cd api && uv lock`, commit `uv.lock` |
| `npm ci` gagal: `package-lock.json` tidak sinkron | `package.json` diubah tanpa `npm install` | `npm install`, commit `package-lock.json` |
| Container API langsung berhenti | Variabel lingkungan hilang | `docker compose logs api`; periksa `.env` dan `docker compose config` |
| Web tampil, daftar kosong | CORS atau `VITE_API_URL` salah | Lihat G3 |

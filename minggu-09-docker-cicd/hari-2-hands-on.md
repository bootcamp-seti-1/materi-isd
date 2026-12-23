# Hari 2 — Hands-on: CI/CD di komputermu, dari pipeline sampai rollback

Ikuti langkahnya berurutan, ketik persis, dan cocokkan hasilmu di setiap titik cek. Penjelasan disampaikan trainer sambil mengetik.

**Minggu 9** (Docker, Deployment, dan CI/CD Dasar) · Hari 2 dari 3 · Rabu 23 Desember 2026

Kemarin aplikasi berjalan di Docker dengan satu perintah. Hari ini kita menambah dua hal: **penjaga otomatis** (tes, lint, dan build dijalankan berurutan oleh satu skrip, dan berhenti begitu ada yang merah) dan **rilis bertanda versi** (image diberi nomor versi, disimpan di gudang image, lalu disebarkan dan bisa dikembalikan ke versi lama tanpa kehilangan data). Semuanya berjalan di komputermu sendiri. Cara GitHub menjalankan hal yang sama secara otomatis didemonstrasikan trainer di akhir (J8). Besok (Hari 3) adalah tugas akhir.

## Hasil akhir yang dikejar hari ini

```text
minggu-09-docker-cicd/P03/
  api/tests/test_dasar.py       tes pertamamu (dua tes validasi tugas)
  ci.sh                         pipeline CI: tes, lint, build, uji asap
  rilis.sh                      rilis: CI hijau, lalu image bertanda versi ke registry
  docker-compose.deploy.yml     Compose yang memakai image jadi dari registry
  .env.example                  kini memuat VERSI
  deploy.md                     catatanmu: cara rilis, sebar, dan rollback
```

> **`P03` dan `p03` di lembar ini hanya contoh.** Ganti dengan **ID-mu** di semua perintah dan berkas, sama seperti Hari 1. Contoh untuk ID `P09`: folder `P09`, branch `docker-p09`, nama proyek `p09ci`, image `p09-api` dan `p09-web`. Huruf besar untuk nama folder, huruf kecil untuk nama branch, proyek, dan image (Docker mewajibkan huruf kecil).

## Persiapan sebelum mulai

- [ ] Kamu berada di branch `docker-<id>` dan `docker compose up --build` dari folder `P03` menjalankan aplikasi (hasil Hari 1)
- [ ] Aturan main sama dengan Hari 1: semua di branch `docker-<id>`, commit conventional per bagian, **jangan push ke `main`**
- [ ] Matikan aplikasi Hari 1 supaya port 8000 dan 8080 kosong. Dari folder `P03`:

```text
cd ~/seti-isd-materi/minggu-09-docker-cicd/P03
```

```text
docker compose down
```

- [ ] Tambahkan satu baris `VERSI=0.1.0` di **akhir** berkas `.env` **dan** `.env.example` (keduanya di folder `P03`). Baris ini dipakai di Bagian J.
- [ ] Port **5000** (untuk registry di Bagian I) harus kosong

---

## Bagian H — CI: pipeline yang berhenti saat merah (40 menit)

### H1 — Kenapa CI?

Tes yang hanya dijalankan "kalau ingat" akan dilupakan. *Continuous Integration* menjalankan tes **otomatis dan selalu sama** pada setiap perubahan: bila lulus, aman dilanjutkan; bila gagal, perubahan itu **tidak boleh** dirilis. CI menjawab dua hal yang tidak dijawab oleh "di laptop saya jalan": *apakah semua langkah lulus dari awal, bukan hanya yang kebetulan kita jalankan?* dan *apakah semua orang menjalankan langkah yang sama?*

```text
tes API  ->  lint web  ->  build web  ->  bangun image  ->  jalankan semua dan cek API
   hijau       hijau        hijau           hijau                  hijau
        satu saja merah  =>  berhenti di situ, jangan dilanjutkan
```

Itulah sebuah **pipeline**: langkah berurutan, dan kegagalan menghentikan semuanya.

### H2 — Menulis tes pertamamu

Pipeline butuh sesuatu untuk dijaga. Kita buat satu berkas tes **baru** yang sederhana, milikmu sendiri. Dari folder `P03`:

```text
cd api
```

Pastikan pytest ada di proyek ini. Perintah ini aman dijalankan walau pytest sudah terpasang (tidak ada yang berubah); kalau belum ada, pytest dipasang dan dicatat di `pyproject.toml` dan `uv.lock`:

```text
uv add --dev pytest httpx pytest-cov
```

Beritahu pytest di mana kode API berada, supaya `from schemas import ...` bisa ditemukan. Periksa dulu apakah pengaturannya sudah ada:

```text
grep -n "pytest.ini_options" pyproject.toml
```

Bila **ada keluaran** (satu baris), pengaturan sudah ada: lewati. Bila **kosong**, buka `pyproject.toml` dan tambahkan di baris **paling bawah** (jangan menambah bila sudah ada, karena bagian yang dobel membuat berkas rusak):

```toml
[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]
```

Buat folder tes bila belum ada, lalu berkas barunya (pastikan kamu masih di folder `api`, bukan di dalam `tests`):

```text
mkdir -p tests
```

```text
code tests/test_dasar.py
```

**File:** `api/tests/test_dasar.py`

**Isi file:**

```python
import pytest
from pydantic import ValidationError

from schemas import TaskCreate


def test_tugas_baru_punya_nilai_bawaan():
    tugas = TaskCreate(project_id=1, title="Belajar CI")
    assert tugas.status == "todo"
    assert tugas.priority == 2


def test_judul_terlalu_pendek_ditolak():
    with pytest.raises(ValidationError):
        TaskCreate(project_id=1, title="ab")
```

| Bagian | Penjelasan |
| --- | --- |
| `from schemas import TaskCreate` | Memakai aturan validasi tugas yang sudah ada di `api/schemas.py`; tidak butuh database. Bisa ditemukan karena `pythonpath = ["."]` memasukkan folder `api` ke jalur impor |
| `def test_...` | pytest menjalankan setiap fungsi berawalan `test_` di berkas berawalan `test_` |
| `assert ...` | Bila ungkapan ini salah, tes **gagal** (merah) |
| `pytest.raises(ValidationError)` | Tes lulus bila kode di dalamnya **melempar** galat itu; judul `"ab"` (kurang dari 3 huruf) memang harus ditolak |

Jalankan:

```text
uv run pytest -q
```

**Yang harus muncul di layar:** `12 passed` (10 tes bawaan hasil salinan Hari 1 ditambah 2 tesmu). Bila folder tesmu tadinya kosong, `2 passed`. Yang penting tidak ada `failed`.

Simpan:

```text
cd ..
```

```text
git add api/tests/test_dasar.py api/pyproject.toml api/uv.lock
```

```text
git commit -m "test: tambah tes dasar untuk validasi tugas"
```

### H3 — Menulis `ci.sh`

**Ketik di terminal:**

```text
cd ~/seti-isd-materi/minggu-09-docker-cicd/P03
```

```text
code ci.sh
```

**File:** `ci.sh` (di akar folder P03)

**Isi file:**

```bash
#!/bin/bash
# CI lokal: langkah berurutan, berhenti begitu ada yang merah.
set -e
cd "$(dirname "$0")"
[ -f .env ] || cp .env.example .env

echo "== 1/5 Tes API =="
(cd api && uv run pytest -q)

echo "== 2/5 Lint web =="
(cd web && npm ci --silent && npm run lint -- src)

echo "== 3/5 Build web =="
(cd web && npm run build)

echo "== 4/5 Bangun image =="
docker compose -p p03ci build

echo "== 5/5 Uji asap: jalankan semua, lalu cek API =="
trap 'docker compose -p p03ci down -v' EXIT
docker compose -p p03ci up -d --wait
for i in $(seq 1 30); do
  curl -sf "http://localhost:8000/v1/tasks?limit=1" > /dev/null && break
  [ "$i" = 30 ] && { echo "API tidak menjawab"; exit 1; }
  sleep 2
done

echo "CI HIJAU"
```

Beri izin dijalankan:

```text
chmod +x ci.sh
```

| Bagian | Penjelasan |
| --- | --- |
| `set -e` | **Inti pipeline**: skrip berhenti seketika begitu ada perintah yang gagal (kode keluar bukan 0) |
| `(cd api && ...)` | Tanda kurung menjalankan perintah di subshell, jadi `cd` tidak mengubah folder skrip |
| `uv run pytest -q` | Menjalankan semua tes API, termasuk `test_dasar.py` buatanmu. Tes ini memakai database palsu atau tidak memakai database sama sekali, jadi tidak butuh MySQL |
| `npm ci` | Memasang ulang persis sesuai `package-lock.json`, seperti mesin bersih |
| `npm run lint -- src` | Memeriksa kode di `src` saja (tanda `--` meneruskan `src` ke linter). Yang menggagalkan hanya *error*; *warning* tetap hijau |
| `docker compose -p p03ci ...` | `-p p03ci` memberi **nama proyek terpisah**, jadi uji asap tidak menyentuh container dan database latihanmu |
| `trap '... down -v' EXIT` | Apa pun hasilnya (hijau atau merah), container uji dan volumenya **dihapus** saat skrip selesai |
| `up -d --wait` | Menjalankan semua layanan dan menunggu sampai siap |
| Perulangan `curl -sf` | **Uji asap**: apakah API benar-benar menjawab. Mencoba sampai 30 kali tiap 2 detik |

### H4 — Menjalankan CI

```text
./ci.sh
```

**Yang harus muncul di layar:** lima judul `== 1/5 ...` sampai `== 5/5 ...` berurutan; `12 passed` di langkah 1 (atau `2 passed` bila tes bawaan tidak ada); satu *warning* `set-state-in-effect` di `TrashPage.jsx` pada langkah 2 (itu **bukan** error, abaikan); lalu `CI HIJAU` di akhir. Pertama kali bisa 1–4 menit, berikutnya sekitar setengah menit karena cache.

Periksa bahwa container uji sudah hilang:

```text
docker ps -a
```

**Yang harus muncul di layar:** tidak ada container berawalan `p03ci-`.

### H5 — Percobaan: membuat CI merah

> **Ini percobaan, bukan bagian aplikasi.** Tujuannya melihat sendiri pipeline berhenti saat ada yang merah. Perubahan di langkah ini **dikembalikan** di akhir dan **tidak boleh di-commit**. Kalau waktu mepet, boleh dilewati.

1. Buka `api/tests/test_dasar.py`. Pada `assert tugas.status == "todo"`, ubah `"todo"` menjadi `"done"`. Simpan.
2. Jalankan lagi:

```text
./ci.sh
```

**Yang harus muncul di layar:** langkah 1 menampilkan `FAILED tests/test_dasar.py::test_tugas_baru_punya_nilai_bawaan` dan `1 failed`. Skrip **berhenti di situ**: judul `== 2/5` **tidak pernah muncul**. Periksa kode keluarnya:

```text
echo $?
```

**Yang harus muncul di layar:** `1` (bukan `0`). Kode bukan 0 itulah "merah" yang dibaca mesin; GitHub dan alat CI lain memakai sinyal yang sama.

3. **Kembalikan** perubahannya:

```text
git restore api/tests/test_dasar.py
```

```text
git status
```

**Yang harus muncul di layar:** `test_dasar.py` tidak tercantum sebagai berubah.

Pelajarannya: CI yang tidak pernah merah belum terbukti berguna. Kamu baru melihat ia **menjaga**.

### H6 — Dalam praktik (dibahas trainer)

Pada proyek tim sungguhan, pipeline ini dijalankan **otomatis oleh server** pada setiap *pull request* dan setiap push ke `main`. Di pengaturan repo, aturan **Require status checks to pass before merging** membuat PR yang merah **tidak bisa di-merge**. Konsepnya sama dengan yang kamu lakukan sekarang: **merah berarti jangan digabung.** Bedanya hanya siapa yang menjalankan dan kapan. Itu kita lihat di J8.

### H7 — Kirim pekerjaanmu

```text
git add ci.sh .env.example
```

```text
git commit -m "ci: tambah skrip CI lokal (tes, lint, build, uji asap)"
```

```text
git push -u origin HEAD
```

Tidak perlu PR. Pastikan `git log --oneline -1` menampilkan commit barumu. Berkas `.env` **tidak** ikut (cek dengan `git status`). Folder `web/dist` adalah hasil build dan juga tidak ikut, karena kamu menyebutkan berkas satu per satu di `git add`.

### Titik cek H

- [ ] `uv run pytest -q` lulus dan `test_dasar.py` sudah di-commit
- [ ] `./ci.sh` berjalan sampai `CI HIJAU` dan tidak ada container `p03ci-` yang tersisa
- [ ] Aku bisa menjelaskan fungsi `set -e` dan kenapa uji asap memakai nama proyek `p03ci`
- [ ] Aku melihat pipeline berhenti di langkah 1 saat tes sengaja dirusak, dan `echo $?` bernilai `1`
- [ ] `test_dasar.py` sudah dikembalikan (tidak muncul di `git status`)
- [ ] Commit `ci:` sudah di-push ke branch `docker-<id>`

---

## Bagian I — Versi dan registry (25 menit)

### I1 — Kenapa image perlu versi dan gudang?

Kemarin image dibangun dari kode di laptopmu. Untuk menyebarkan, image harus:

- punya **nomor versi tetap** (`0.1.0`), supaya bisa dikembalikan ke versi itu kapan saja. Tag `latest` selalu berubah, jadi tidak bisa dijadikan titik kembali;
- disimpan di **registry**, yaitu gudang image. Docker Hub dan `ghcr.io` milik GitHub adalah registry publik. Hari ini kita menjalankan registry sendiri di komputermu, cara kerjanya sama.

Nama lengkap image selalu berbentuk:

```text
alamat-registry / nama-image : versi
localhost:5000  / p03-api    : 0.1.0
```

### I2 — Menjalankan registry

Registry juga sebuah container:

```text
docker run -d -p 5000:5000 --name registry registry:2
```

**Yang harus muncul di layar:** unduhan image `registry:2` (kecil), lalu satu baris ID container. Bila muncul `The container name "/registry" is already in use`, hapus yang lama dengan `docker rm -f registry` lalu ulangi.

```text
curl http://localhost:5000/v2/_catalog
```

**Yang harus muncul di layar:** `{"repositories":[]}`. Registry hidup dan masih kosong.

### I3 — Menulis `rilis.sh`

```text
code rilis.sh
```

**File:** `rilis.sh` (di akar folder P03)

**Isi file:**

```bash
#!/bin/bash
# Rilis: jalankan CI dulu; hanya jika hijau, bangun image bertag versi dan kirim ke registry.
set -e
cd "$(dirname "$0")"
VERSI="$1"
[ -n "$VERSI" ] || { echo "Pemakaian: ./rilis.sh 0.1.0"; exit 1; }
REG=localhost:5000

curl -sf "http://$REG/v2/" > /dev/null || { echo "Registry belum jalan (lihat langkah I2)"; exit 1; }

./ci.sh

echo "== Rilis $VERSI =="
docker build -t "$REG/p03-api:$VERSI" api
docker build -t "$REG/p03-web:$VERSI" --build-arg VITE_API_URL=http://localhost:8000 web
docker push "$REG/p03-api:$VERSI"
docker push "$REG/p03-web:$VERSI"
echo "RILIS $VERSI SELESAI"
```

```text
chmod +x rilis.sh
```

| Bagian | Penjelasan |
| --- | --- |
| `VERSI="$1"` | Nomor versi diberikan saat menjalankan, mis. `./rilis.sh 0.1.0` |
| `./ci.sh` | **Gerbang rilis**: bila CI merah, `set -e` menghentikan skrip dan **tidak ada** yang terkirim ke registry |
| `-t "$REG/p03-api:$VERSI"` | Memberi nama image sekaligus alamat tujuan dan versinya |
| `--build-arg VITE_API_URL=...` | Alamat API ditanam saat build (ingat E2 Hari 1) |
| `docker push` | Mengirim image ke registry |

### I4 — Rilis pertama

```text
./rilis.sh 0.1.0
```

**Yang harus muncul di layar:** seluruh CI berjalan lebih dulu sampai `CI HIJAU`; lalu `== Rilis 0.1.0 ==`, proses build, deretan `Pushed`, dan `RILIS 0.1.0 SELESAI`. Periksa isi registry:

```text
curl http://localhost:5000/v2/_catalog
```

**Yang harus muncul di layar:** `{"repositories":["p03-api","p03-web"]}`.

```text
curl http://localhost:5000/v2/p03-api/tags/list
```

**Yang harus muncul di layar:** `{"name":"p03-api","tags":["0.1.0"]}`.

### I5 — Kirim pekerjaanmu

```text
git add rilis.sh
```

```text
git commit -m "ci: tambah skrip rilis image bertag versi ke registry"
```

```text
git push
```

### Titik cek I

- [ ] Registry berjalan dan `_catalog` menampilkan `p03-api` dan `p03-web`
- [ ] `tags/list` untuk `p03-api` memuat `0.1.0`
- [ ] Aku bisa menjelaskan kenapa rilis memanggil `./ci.sh` lebih dulu
- [ ] Aku bisa menjelaskan kenapa versi bernomor lebih baik daripada `latest`
- [ ] Commit `rilis.sh` sudah di-push

---

## Bagian J — CD: sebar, ubah, rilis ulang, rollback (35 menit)

### J1 — CI, Continuous Delivery, dan Continuous Deployment

| Istilah | Artinya | Contoh di sini |
| --- | --- | --- |
| **Continuous Integration** | Setiap perubahan dites dan dibangun otomatis | `ci.sh` |
| **Continuous Delivery** | Setiap perubahan yang lulus **siap** dirilis; keputusan merilis ada pada manusia | Kamu menjalankan `./rilis.sh 0.2.0` |
| **Continuous Deployment** | Setiap perubahan yang lulus **langsung** disebarkan tanpa campur tangan manusia | Belum kita pakai |

Kita memakai **Continuous Delivery**: manusia yang memutuskan kapan merilis dan versi berapa. Itu pilihan yang aman untuk pemula.

### J2 — Berkas penyebaran

Penyebaran memakai Compose, tetapi **mengambil image jadi** dari registry, bukan membangun dari kode. Ini yang dilakukan sebuah server: ia tidak punya kodemu, hanya mengambil image.

```text
code docker-compose.deploy.yml
```

**File:** `docker-compose.deploy.yml` (di akar folder P03)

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
    image: localhost:5000/p03-api:${VERSI}
    environment:
      DB_HOST: db
      DB_USER: ${MYSQL_USER}
      DB_PASSWORD: ${MYSQL_PASSWORD}
      DB_NAME: ${MYSQL_DATABASE}
    ports:
      - "8000:8000"
    depends_on:
      db:
        condition: service_healthy

  web:
    image: localhost:5000/p03-web:${VERSI}
    ports:
      - "8080:80"
    depends_on:
      - api

volumes:
  db-data:
```

Perbedaannya dengan `docker-compose.yml` Hari 1: `api` dan `web` memakai `image:` dari registry (bukan `build:`), dan versinya dipilih lewat variabel `VERSI` dari `.env`. Untuk menyebarkan versi lain, cukup mengganti satu nilai.

### J3 — Sebar versi 0.1.0

Kita memakai nama proyek `prod` untuk menirukan "server": containernya dan volume databasenya **terpisah** dari latihanmu kemarin.

```text
docker compose -p prod -f docker-compose.deploy.yml up -d --wait
```

**Yang harus muncul di layar:** Compose mengambil image dari `localhost:5000`, membuat jaringan dan volume, lalu `Healthy` untuk `db`, `api`, dan `web`. Pastikan versinya benar:

```text
docker ps
```

**Yang harus muncul di layar:** kolom `IMAGE` memuat `localhost:5000/p03-api:0.1.0` dan `localhost:5000/p03-web:0.1.0`.

Buka `http://localhost:8080`. **Yang harus muncul di layar:** web Sakura Tasks dengan 8 tugas. **Tambahkan satu tugas bernama `Data produksi`** lewat web. Tugas ini kita pakai untuk membuktikan bahwa data selamat.

Catat judul API versi ini:

```text
curl -s http://localhost:8000/openapi.json | grep -o '"title":"[^"]*"' | head -1
```

**Yang harus muncul di layar:** `"title":"Sakura Tasks API"`.

### J4 — Mengubah kode dan merilis 0.2.0

> **Perubahan kode di langkah ini hanya untuk percobaan.** Kita mengubah judul API supaya perbedaan versi terlihat jelas. Perubahan ini **dikembalikan** di J7 dan **tidak di-commit**.

1. Buka `api/main.py`. Pada baris `app = FastAPI(...)`, ubah `title="Sakura Tasks API"` menjadi `title="Sakura Tasks API (rilis 2)"`. Simpan.
2. Rilis versi baru:

```text
./rilis.sh 0.2.0
```

**Yang harus muncul di layar:** CI berjalan sampai `CI HIJAU`, lalu `RILIS 0.2.0 SELESAI`. Cek registry:

```text
curl http://localhost:5000/v2/p03-api/tags/list
```

**Yang harus muncul di layar:** `{"name":"p03-api","tags":["0.1.0","0.2.0"]}`. Kedua versi tersimpan berdampingan; yang lama tidak hilang.

### J5 — Sebar 0.2.0: data tetap ada

Buka `.env` dan ubah `VERSI=0.1.0` menjadi `VERSI=0.2.0`. Simpan. Lalu **jalankan perintah yang sama persis** seperti di J3 (tanpa `--wait`):

```text
docker compose -p prod -f docker-compose.deploy.yml up -d
```

**Yang harus muncul di layar:** `prod-api-1 Recreated` dan `prod-web-1 Recreated`, tetapi `prod-db-1 Running`: **database tidak disentuh**. Hanya bagian yang berubah yang diganti. Tunggu sekitar 5 detik sampai API siap, lalu:

```text
curl -s http://localhost:8000/openapi.json | grep -o '"title":"[^"]*"' | head -1
```

**Yang harus muncul di layar:** `"title":"Sakura Tasks API (rilis 2)"`. Lalu buka `http://localhost:8080`: tugas **`Data produksi` masih ada**.

Inilah jawaban untuk pertanyaan "kalau aplikasi sudah jalan dan berisi data, apakah mulai dari nol?": **tidak**. Kode berganti, data tetap, karena data hidup di volume `db-data`, terpisah dari container yang diganti.

### J6 — Rollback

Versi 0.2.0 ternyata bermasalah. Kembalikan ke 0.1.0: ubah `VERSI=0.2.0` kembali menjadi `VERSI=0.1.0` di `.env`, simpan, lalu:

```text
docker compose -p prod -f docker-compose.deploy.yml up -d
```

Tunggu sekitar 5 detik, lalu cek judul API:

```text
curl -s http://localhost:8000/openapi.json | grep -o '"title":"[^"]*"' | head -1
```

**Yang harus muncul di layar:** `"title":"Sakura Tasks API"` (judul lama kembali). Tugas `Data produksi` **tetap ada**. Rollback hanyalah mengganti satu nilai, karena setiap rilis punya tag tetap di registry.

### J7 — Bersihkan, dan hal yang tidak boleh dilakukan

Kembalikan perubahan kode J4 dan hentikan penyebaran uji:

```text
git restore api/main.py
```

```text
docker compose -p prod -f docker-compose.deploy.yml down
```

**Yang harus muncul di layar:** container `prod-` dihapus, tetapi **volume tidak** (`down` tanpa `-v`). Karena itu, bila kamu menjalankan `up -d` lagi, `Data produksi` masih ada.

> **Jangan** menambahkan `-v` pada penyebaran sungguhan. `docker compose down -v` menghapus volume, yaitu **seluruh data**. Di server nyata, perintah itu adalah bencana. Pada latihan ini aman karena datanya hanya milik kita.

**Dibahas trainer: bila struktur database yang berubah.** Mengganti image `api` tidak mengubah tabel. Skrip `docker-init.sh` hanya berjalan **sekali**, saat volume masih kosong, jadi ia tidak bisa dipakai untuk menambah tabel atau kolom di database yang sudah berisi. Untuk itu dipakai **migrasi**: berkas SQL bernomor baru (mis. `005-...sql`) yang dijalankan sekali ke database yang berjalan, setelah **backup** (`mysqldump`). Perhatikan juga bahwa rollback di J6 hanya mengembalikan **kode**; bila migrasi sudah mengubah tabel, kode lama bisa tidak cocok lagi. Karena itu migrasi dirancang agar tidak merusak kode versi sebelumnya.

### J8 — Bagaimana GitHub melakukannya otomatis (didemonstrasikan trainer)

Kamu baru saja menjalankan pipeline dengan tangan: `./ci.sh`. Server CI seperti **GitHub Actions** menjalankan skrip yang sama, tetapi otomatis setiap ada push atau pull request, di mesin yang bersih. Berkasnya bernama *workflow*, ditaruh di `.github/workflows/` pada repo, ditulis dalam YAML:

```yaml
name: CI
on:
  pull_request:          # saat PR dibuka: jalankan CI
  push:
    branches: [main]     # saat digabung ke main: jalankan CI
jobs:
  ci:
    runs-on: ubuntu-latest      # mesin bersih milik GitHub
    steps:
      - uses: actions/checkout@v4              # ambil kode
      - uses: astral-sh/setup-uv@v6            # pasang uv
      - uses: actions/setup-node@v4            # pasang Node
        with:
          node-version: 22
      - run: ./ci.sh                           # skrip yang sama dengan milikmu
```

| Yang kamu lakukan hari ini | Padanannya di GitHub Actions |
| --- | --- |
| Mengetik `./ci.sh` | `on: pull_request` / `push` memicu otomatis |
| Laptopmu | `runs-on: ubuntu-latest`, mesin bersih tiap kali |
| Berhenti saat merah (`set -e`) | Run bertanda merah; PR tidak bisa di-merge |
| `./rilis.sh 0.2.0` ke `localhost:5000` | Workflow rilis yang dipicu *tag* versi, mengirim image ke `ghcr.io` |
| Mengganti `VERSI` dan `up -d` | Langkah akhir yang masuk ke server lewat SSH lalu menjalankan `pull` dan `up -d` |

Praktik GitHub Actions dan penyebaran ke server sungguhan dilakukan di kesempatan berikutnya, saat setiap peserta sudah punya repo sendiri. Yang kamu pelajari hari ini adalah isinya; Actions hanya yang menjalankannya.

### J9 — Kirim pekerjaanmu

Tulis `deploy.md` di folder `P03`, dokumen singkat berisi: (1) **cara merilis** (`./rilis.sh <versi>`), (2) **cara menyebarkan** (`VERSI` di `.env`, lalu `docker compose -p prod -f docker-compose.deploy.yml up -d`), (3) **cara rollback**, dan (4) **hal yang tidak boleh dilakukan** (`down -v`). Lalu:

```text
git add docker-compose.deploy.yml deploy.md
```

```text
git commit -m "feat: tambah penyebaran dari registry dan catatan rilis"
```

```text
git push
```

Pastikan `git status` tidak menampilkan `api/main.py` (sudah dikembalikan) dan tidak ada `.env`.

### Titik cek J

- [ ] Aku menyebarkan `0.1.0`, lalu `0.2.0`, dan melihat judul API berubah
- [ ] Saat berganti versi, `prod-db-1` tetap `Running` dan tugas `Data produksi` masih ada
- [ ] Aku melakukan rollback ke `0.1.0` hanya dengan mengganti `VERSI`
- [ ] Aku bisa menjelaskan kenapa `down -v` berbahaya di server sungguhan
- [ ] `api/main.py` sudah dikembalikan dan commit penyebaran sudah di-push

---

## Jika ada masalah

| Gejala | Penyebab | Perbaikan |
| --- | --- | --- |
| `./ci.sh: Permission denied` | Belum diberi izin jalan | `chmod +x ci.sh` (dan `rilis.sh`) |
| `bad interpreter: /bin/bash^M` | Berkas tersimpan dengan akhir baris Windows | `sed -i 's/\r$//' ci.sh rilis.sh` |
| `ModuleNotFoundError: No module named 'schemas'` saat `uv run pytest` | `pyproject.toml` belum punya `[tool.pytest.ini_options]` dengan `pythonpath = ["."]` | Tambahkan bagian itu (lihat H2), lalu jalankan dari folder `api` |
| `uv: command not found` atau `npm: command not found` | Alat belum terpasang di terminal WSL | Pasang seperti di Minggu 7 dan 8 |
| Langkah 5 gagal: `port is already allocated` | Aplikasi Hari 1 atau program lain masih memakai 8000/8080 | `docker compose down` di `P03`; periksa `docker ps` |
| Langkah 5: `API tidak menjawab` | API gagal start | Jalankan `docker compose -p p03ci up` tanpa `-d` dan baca lognya |
| Langkah 2 merah dengan *error* | Ada kode web yang melanggar aturan lint | Baca baris yang disebut; *warning* tidak menggagalkan |
| `Registry belum jalan` | Container `registry` mati | `docker start registry`, atau ulangi I2 |
| `docker push` gagal `connection refused` | Registry belum jalan, atau alamat bukan `localhost:5000` | Pastikan `docker ps` memuat `registry` dan nama image diawali `localhost:5000/` |
| `manifest ... not found` saat `up -d` | `VERSI` menunjuk versi yang belum dirilis | `curl http://localhost:5000/v2/p03-api/tags/list`, lalu pilih versi yang ada |
| Judul API kosong tepat setelah `up -d` | API butuh beberapa detik untuk siap | Tunggu 5 detik, ulangi `curl` |
| Judul tidak berubah setelah ganti `VERSI` | `.env` belum disimpan, atau perintah `up -d` tidak dijalankan | Cek `docker ps` kolom `IMAGE` untuk melihat versi yang benar-benar jalan |
| `Access denied for user 'sakura'` pada penyebaran `prod` | Password di `.env` diubah setelah volume `prod_db-data` terbentuk | `docker compose -p prod -f docker-compose.deploy.yml down -v`, lalu `up -d` (data uji hilang, tidak masalah) |

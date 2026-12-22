# Hari 1 — Hands-on: menulis tes otomatis untuk Sakura Tasks hasil sprint

Ikuti langkahnya berurutan, ketik persis, dan cocokkan hasilmu di setiap titik cek. Penjelasan disampaikan trainer sambil mengetik.

**Minggu 8** (Testing, Debugging, dan Logging)

Sprint minggu lalu selesai: Sakura Tasks sekarang punya komentar, label, dashboard, riwayat, tempat sampah, dan CSV. Sehari setelah presentasi, klien melapor: **"Tugas sudah kami hapus, kok angka di dashboard tidak berkurang?"** Mas Bayu membuat aturan baru:

> "Setiap perubahan harus punya tes yang membuktikan ia bekerja, dan yang akan berteriak kalau suatu hari rusak."

Minggu ini kamu bekerja **di repo sprint `sakura-tasks-sprint`**, di branch milikmu sendiri.

## Hasil akhir yang dikejar hari ini

```text
sakura-tasks-sprint/  (branch minggu8-p00)
  db/reset.sh                   bisa dijalankan lagi
  api/tests/
    conftest.py                 persiapan bersama
    test_schemas.py             tes validasi
    test_tasks.py               tes API dengan database palsu
    integrasi/
      conftest.py               database uji dan pengamannya
      test_alur.py              tes dengan MySQL sungguhan
      test_sampah.py            tes yang menangkap bug dari klien
```

## Persiapan sebelum mulai

- [ ] Repo sprint `sakura-tasks-sprint` ada di komputermu (di lembar ini `~/sakura-tasks-sprint`; sesuaikan bila foldermu lain)
- [ ] Laptop terhubung internet (`uv` akan mengunduh paket)
- [ ] MySQL bisa dinyalakan dan akunmu `sakura_pXX` masih bisa masuk
- [ ] Aku tahu ID pesertaku, ditulis huruf kecil (contoh: `p01`)

## Peta Hari 1 (120 menit)

| Bagian | Isi | Menit | Hasilnya |
| --- | --- | --- | --- |
| A | Branch, `reset.sh`, dan pytest | 15 | pytest terpasang |
| B | Tes pertama | 10 | Kamu pernah melihat tes lulus dan gagal |
| C | Menguji validasi | 20 | `test_schemas.py` |
| D | Menguji API dengan database palsu | 30 | `test_tasks.py` |
| E | Database uji asli dan bug dari klien | 35 | Tes integrasi dengan `sakura_test` |
| F | Simpan ke Git dan GitHub | 5 | Pekerjaan ter-push |
| — | Cadangan | 5 | |

## Cara membaca lembar ini

| Label | Artinya |
| --- | --- |
| **File** | Nama file beserta lokasinya. "Baru" berarti kamu yang membuatnya |
| **Isi file** | Teks yang ditempel ke dalam file di VS Code, lalu disimpan dengan `Ctrl+S` |
| **Ketik di terminal** | Perintah yang diketik di terminal |
| **Yang harus muncul di layar** | Hanya dibaca. Jangan diketik |
| **Titik cek** | Cocokkan hasilmu sebelum lanjut |

---

## Bagian A — Branch, `reset.sh`, dan pytest (15 menit)

### A1 — Branch milikmu

**Ketik di terminal** (ganti `p00` dengan ID-mu di semua perintah):

```text
cd ~/sakura-tasks-sprint
```

```text
git fetch origin
```

```text
git switch -c minggu8-p00 origin/beforeMain
```

Semua peserta mulai dari `beforeMain`, yaitu hasil sprint yang sudah digabung. Aturan tim tetap berlaku: **tidak ada push ke `main`**.

### A2 — Perbaiki `db/reset.sh`

```text
sudo service mysql start
```

```text
bash db/reset.sh sakura_p00
```

**Yang harus muncul di layar:** `USER_DB: unbound variable`. Ini bug pertama minggu ini. Buka `db/reset.sh`, baca pesan error itu, lalu cari variabel `USER_DB` seharusnya diisi di mana. Perbaiki sampai perintah yang sama meminta password dan selesai dengan `jumlah_task` = 8.

Jalankan lagi. **Yang harus muncul di layar:** error kedua, `ERROR 1050 (42S01) ... Table 'comments' already exists`. Bacalah: tabel itu dibuat **dua kali**. Buka `db/schema.sql` dan `db/migrations/`, cari tabel mana saja yang dibuat di kedua tempat. Menurut aturan tim, perubahan database hidup di `db/migrations/`, jadi hapus blok `CREATE TABLE` yang ganda dari `schema.sql` (baris `DROP TABLE` **tetap**).

Kalau skripnya sudah jalan tanpa error, berarti sudah diperbaiki; lanjut.

**Dibahas trainer:** dua orang mengomentari baris yang sama dengan caranya masing-masing, dan hasil gabungannya tidak punya baris yang aktif. Git tidak menganggap itu konflik yang salah; hanya menjalankan skrip yang bisa menangkapnya.

### A3 — Pasang pytest

```text
cd api
```

```text
uv sync
```

```text
uv add --dev pytest httpx pytest-cov
```

```text
code ..
```

Buka `pyproject.toml` dan **tambahkan di bagian paling bawah**:

```toml
[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]
addopts = "-m 'not integration'"
markers = [
    "integration: tes yang memakai database MySQL sungguhan (sakura_test)",
]
```

| Baris | Fungsinya |
| --- | --- |
| `pythonpath = ["."]` | Supaya tes bisa `import schemas`, `import main` |
| `testpaths = ["tests"]` | pytest hanya mencari tes di folder `tests/` |
| `addopts` | Secara bawaan tes integrasi **tidak** ikut dijalankan |
| `markers` | Mendaftarkan tanda `integration` |

### Titik cek A

- [ ] `bash db/reset.sh sakura_p00` berhasil
- [ ] `api/pyproject.toml` punya `[dependency-groups]` dan `[tool.pytest.ini_options]`

---

## Bagian B — Tes pertama (15 menit)

Mulai dari sini semua perintah diketik di folder `api/`, dan semua nama berkas dihitung dari `api/`.

**Ketik di terminal:**

```text
mkdir tests
```

```text
code tests/test_schemas.py
```

**File:** `tests/test_schemas.py` (baru)

**Isi file:**

```python
from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from schemas import TaskCreate, TaskUpdate, cek_tanggal


def test_tanggal_hari_ini_diterima():
    hari_ini = date.today()                  # Arrange: siapkan

    hasil = cek_tanggal(hari_ini)            # Act: jalankan

    assert hasil == hari_ini                 # Assert: periksa
```

```text
uv run pytest
```

**Yang harus muncul di layar:** `1 passed`.

Aturan pytest: berkas bernama `test_*.py`, fungsi bernama `test_*`, dan tes lulus bila tidak ada error.

Sekarang **rusak kodenya dengan sengaja**. Di `schemas.py`, ubah `nilai < date.today()` menjadi `nilai <= date.today()`, simpan, lalu jalankan lagi.

**Yang harus muncul di layar:** `1 failed`, dengan baris `E   ValueError: due_date tidak boleh tanggal yang sudah lewat`.

**Kembalikan** menjadi `<`, jalankan lagi sampai `1 passed`.

**Dibahas trainer:** tes yang tidak pernah bisa gagal tidak menjaga apa pun. Cara memeriksa mutu tes: rusak kodenya, lalu lihat apakah tesnya menjerit.

### Titik cek B

- [ ] Aku pernah melihat tes yang sama gagal lalu lulus
- [ ] Aku bisa menunjuk bagian Arrange, Act, dan Assert

---

## Bagian C — Menguji validasi (25 menit)

Validasi di `schemas.py` adalah gerbang pertama API. Ia murni Python, jadi cepat dan mudah diuji.

**Tambahkan** di `tests/test_schemas.py`:

```python
def data_valid(**ganti):
    """Data minimal yang valid; tiap tes hanya mengganti bagian yang diuji."""
    data = {"project_id": 1, "title": "Cetak struk"}
    data.update(ganti)
    return data


def test_title_dibersihkan_dari_spasi_pinggir():
    task = TaskCreate(**data_valid(title="  Cetak struk  "))

    assert task.title == "Cetak struk"


@pytest.mark.parametrize("title", ["", "ab", "  ab  ", "a" * 151])
def test_title_tidak_valid_ditolak(title):
    with pytest.raises(ValidationError) as info:
        TaskCreate(**data_valid(title=title))

    assert info.value.errors()[0]["loc"] == ("title",)


@pytest.mark.parametrize("title", ["abc", "a" * 150])
def test_title_di_batas_diterima(title):
    assert TaskCreate(**data_valid(title=title)).title == title
```

| Alat | Artinya |
| --- | --- |
| `pytest.raises(ValidationError)` | Tes lulus **hanya jika** blok itu melempar error tersebut |
| `info.value.errors()[0]["loc"]` | Memeriksa **field mana** yang salah, bukan sekadar "ada error" |
| `parametrize` | Satu fungsi tes dijalankan untuk banyak data |

```text
uv run pytest -v
```

**Yang harus muncul di layar:** `8 passed`.

### C2 — Tantangan: lengkapi sendiri

Tambahkan tes untuk tiap baris di bawah. Petunjuk diberikan, jawaban tidak.

| # | Perilaku yang diuji | Petunjuk |
| --- | --- | --- |
| 1 | `priority` 0 dan 4 ditolak | `parametrize`, `pytest.raises` |
| 2 | `status="selesai"` ditolak | Pilihannya hanya `todo`, `doing`, `done` |
| 3 | Field tak dikenal (`warna="merah"`) ditolak | `extra="forbid"` |
| 4 | `due_date` kemarin ditolak, pesannya memuat `sudah lewat` | `str(info.value)` |
| 5 | `TaskUpdate()` kosong menghasilkan `{}` | `model_dump(exclude_unset=True)` |
| 6 | `TaskUpdate(status="done")` hanya memuat `status` | PATCH tidak menimpa field lain |
| 7 | `LabelCreate` dengan warna `merah` ditolak | Pola `#RRGGBB` |
| 8 | `CommentCreate` dengan isi hanya spasi ditolak | Spasi dibuang dulu |

**Uji rusak:** ubah `le=3` pada `priority` di `TaskCreate` menjadi `le=4`, jalankan tes. Kalau tidak ada yang gagal, tesmu belum cukup. Kembalikan.

### Titik cek C

- [ ] Minimal 14 tes lulus
- [ ] Aku sudah merusak `le=3` dan ada tes yang menangkapnya

---

## Bagian D — Menguji API dengan database palsu (35 menit)

Tes ini memanggil endpoint **tanpa server dan tanpa MySQL**. Fungsi database (`fetch_one`, `insert`, dan lainnya) diganti dengan fungsi buatan kita.

### D1 — Persiapan bersama

**File:** `tests/conftest.py` (baru)

**Isi file:**

```python
import os
from datetime import date, datetime

# Harus dijalankan SEBELUM `db` diimpor, karena db.py membaca variabel ini.
# Tes dengan database palsu tidak pernah membuka koneksi sungguhan.
os.environ.setdefault("DB_USER", "tidak-dipakai")
os.environ.setdefault("DB_PASSWORD", "tidak-dipakai")

import pytest


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    from main import app

    return TestClient(app)


@pytest.fixture
def buat_baris():
    """Pabrik baris tugas palsu, bentuknya sama dengan hasil SELECT."""

    def _buat(**ganti):
        data = {
            "id": 1,
            "project_id": 1,
            "title": "Desain halaman utama",
            "status": "done",
            "priority": 1,
            "due_date": date(2026, 11, 20),
            "created_at": datetime(2026, 11, 1, 9, 0, 0),
        }
        data.update(ganti)
        return data

    return _buat
```

`conftest.py` adalah berkas khusus pytest: **fixture** di dalamnya otomatis tersedia untuk semua tes. Cukup tulis namanya sebagai parameter fungsi tes.

### D2 — Ditemukan dan tidak ditemukan

**File:** `tests/test_tasks.py` (baru)

**Isi file:**

```python
def test_detail_task_ditemukan(client, monkeypatch, buat_baris):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): buat_baris())

    respons = client.get("/v1/tasks/1")

    assert respons.status_code == 200
    assert respons.json()["title"] == "Desain halaman utama"


def test_detail_task_tidak_ada_menghasilkan_404(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): None)

    respons = client.get("/v1/tasks/99")

    assert respons.status_code == 404
    assert respons.json()["detail"] == "Task 99 tidak ditemukan"
```

```text
uv run pytest tests/test_tasks.py -v
```

**Yang harus muncul di layar:** `2 passed`.

**Dibahas trainer:** `monkeypatch` mengganti sesuatu hanya selama satu tes. Yang diganti adalah nama **di modul yang memakainya** (`routers.tasks.fetch_one`), bukan `db.fetch_one`.

### D3 — Jawaban berurutan

`POST /v1/tasks` memanggil `fetch_one` **dua kali**: memeriksa project, lalu membaca tugas yang baru dibuat. Siapkan jawabannya berurutan.

**Tambahkan:**

```python
def test_buat_task_berhasil(client, monkeypatch, buat_baris):
    jawaban = iter([{"id": 1}, buat_baris(id=9, title="Uji arsitektur")])
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): next(jawaban))
    monkeypatch.setattr("routers.tasks.insert", lambda sql, params=(): 9)

    respons = client.post("/v1/tasks", json={"project_id": 1, "title": "Uji arsitektur"})

    assert respons.status_code == 201
    assert respons.json()["id"] == 9
```

### D4 — Mata-mata (*spy*)

Kadang yang ingin diperiksa adalah **apa yang dikirim ke database**.

`buat_task` juga menulis riwayat lewat `insert`, jadi satu pengganti `insert` sudah mencakup keduanya.

**Tambahkan:**

```python
def test_daftar_task_menyusun_filter(client, monkeypatch):
    tangkap = {}

    def fetch_all_palsu(sql, params=()):
        tangkap["sql"] = sql
        tangkap["params"] = params
        return []

    monkeypatch.setattr("routers.tasks.fetch_all", fetch_all_palsu)

    respons = client.get("/v1/tasks?status=done&priority=1")

    assert respons.status_code == 200
    assert "status = %s AND priority = %s" in tangkap["sql"]
    assert tangkap["params"] == ("done", 1, 10, 0)
```

### D5 — Tantangan: tombol hapus yang rusak

Hapus di Sakura Tasks bukan menghapus baris, tapi memindahkannya ke tempat sampah. Tulis sendiri tesnya:

| # | Perilaku yang diuji | Petunjuk |
| --- | --- | --- |
| 1 | `DELETE /v1/tasks/1` berhasil: status `204`, body kosong | Ganti `routers.tasks.execute` agar mengembalikan `1`, **dan** `routers.tasks.insert` (riwayat) |
| 2 | `DELETE /v1/tasks/99` tidak ada: status `404` | `execute` mengembalikan `0` |
| 3 | `POST` ke `project_id=999` menghasilkan `400` | `fetch_one` mengembalikan `None` |
| 4 | `POST` dengan judul `"ab"` menghasilkan `422` | Tidak perlu `monkeypatch` sama sekali |
| 5 | `PATCH` dengan `{"title": null}` menghasilkan `422` | `fetch_one` mengembalikan `buat_baris()` |
| 6 | `DELETE` berhasil mencatat riwayat `hapus` | Mata-mata pada `insert`, periksa parameternya |

**Uji rusak:** di `routers/tasks.py`, hapus dua baris `if jumlah == 0:` dan `raise ...` pada `hapus_task`. Tes nomor 2 harus gagal. Kembalikan.

### Titik cek D

- [ ] Semua tes lulus dengan `uv run pytest` (tidak perlu MySQL menyala)
- [ ] Tiap tes memeriksa status code **dan** isi balasan atau panggilan database (bila ada isinya)
- [ ] Aku bisa menjelaskan kenapa targetnya `routers.tasks.fetch_one`

---

## Bagian E — Database uji asli dan bug dari klien (35 menit)

Database palsu tidak tahu apakah **SQL-nya benar**. `WHERE statu = %s` (salah ketik) lolos semua tes di Bagian D, dan baru gagal saat dipakai.

**Aturan emas:** tes integrasi **menghapus dan mengisi ulang tabel**, jadi hanya boleh berjalan di database khusus `sakura_test`.

### E1 — Membuat `sakura_test`

**Ketik di terminal:**

```text
sudo service mysql start
```

```text
sudo mysql
```

Di prompt `mysql>` (ganti `sakura_p00` dengan user MySQL-mu):

```text
CREATE DATABASE IF NOT EXISTS sakura_test CHARACTER SET utf8mb4;
```

```text
GRANT ALL PRIVILEGES ON sakura_test.* TO 'sakura_p00'@'localhost';
```

```text
EXIT;
```

### E2 — `.env.test`

```text
code .env.test
```

**Isi file** (ganti user dan password):

```text
DB_HOST=127.0.0.1
DB_USER=sakura_p00
DB_PASSWORD=ganti_dengan_password
DB_NAME=sakura_test
```

Berkas ini **tidak boleh** ikut ke Git. Buka `.gitignore` di **akar** repo dan tambahkan dua baris:

```text
.env.test
*.log
```

### E3 — Fixture database uji

```text
mkdir tests/integrasi
```

**File:** `tests/integrasi/conftest.py` (baru)

**Isi file:**

```python
from pathlib import Path

import pytest

from db import DB_CONFIG, get_connection

# api/tests/integrasi/conftest.py -> akar repo -> db/
FOLDER_DB = Path(__file__).resolve().parents[3] / "db"


def jalankan_sql(berkas):
    # baris komentar dibuang dulu: komentar di berkas migrasi memuat titik koma
    baris = berkas.read_text(encoding="utf-8").splitlines()
    teks = "\n".join(b for b in baris if not b.strip().startswith("--"))
    conn = get_connection()
    try:
        cur = conn.cursor()
        for perintah in teks.split(";"):
            if perintah.strip():
                cur.execute(perintah)
        conn.commit()
    finally:
        conn.close()


@pytest.fixture
def db_uji():
    """Mengembalikan database uji ke kondisi awal sebelum tiap tes."""
    nama = DB_CONFIG["database"]
    if not nama.endswith("_test"):
        pytest.exit(f"Menolak berjalan: database '{nama}' bukan database uji.", returncode=2)
    migrasi = sorted((FOLDER_DB / "migrations").glob("*.sql"))
    for berkas in [FOLDER_DB / "schema.sql", FOLDER_DB / "seed.sql", *migrasi]:
        jalankan_sql(berkas)
    yield
```

### E4 — Tes integrasi

**File:** `tests/integrasi/test_alur.py` (baru)

**Isi file:**

```python
from datetime import date, timedelta

import pytest

pytestmark = pytest.mark.integration


def test_filter_priority_1_memberi_tiga_tugas(client, db_uji):
    respons = client.get("/v1/tasks?priority=1")

    assert [t["id"] for t in respons.json()] == [1, 2, 4]


def test_alur_buat_ubah_hapus(client, db_uji):
    besok = (date.today() + timedelta(days=1)).isoformat()

    buat = client.post("/v1/tasks", json={"project_id": 1, "title": "Uji alur", "due_date": besok})
    assert buat.status_code == 201
    id_baru = buat.json()["id"]

    ubah = client.patch(f"/v1/tasks/{id_baru}", json={"status": "done"})
    assert ubah.json()["status"] == "done"

    assert client.delete(f"/v1/tasks/{id_baru}").status_code == 204
    assert client.get(f"/v1/tasks/{id_baru}").status_code == 404
```

```text
uv run --env-file .env.test pytest -m integration -v
```

**Yang harus muncul di layar:** `2 passed`.

`besok` dihitung dari hari ini. **Jangan menulis tanggal tetap** pada body `POST` atau `PATCH`: tesnya akan gagal sendiri begitu tanggal itu lewat.

### E5 — Tangkap bug dari klien

Keluhannya: tugas yang dihapus masih dihitung. Menurut aturan sprint (`tugas/kamis/3-tempat-sampah-P09-P04.md`), tugas di sampah harus hilang di **semua** tempat. Buktikan dengan tes.

**File:** `tests/integrasi/test_sampah.py` (baru)

**Isi file:**

```python
import pytest

pytestmark = pytest.mark.integration


def test_tugas_di_sampah_tidak_dihitung_statistik(client, db_uji):
    client.delete("/v1/tasks/5")

    respons = client.get("/v1/statistik")

    assert respons.json()["status"]["todo"] == 4
```

```text
uv run --env-file .env.test pytest -m integration -v
```

**Yang harus muncul di layar:** tes ini **FAILED**, `assert 5 == 4`. Bug-nya nyata dan sudah kamu tangkap.

**Jangan perbaiki dulu.** Tulis dua tes lagi di berkas yang sama:

| # | Perilaku yang diharapkan | Petunjuk |
| --- | --- | --- |
| 1 | Setelah tugas 3 dihapus, `GET /v1/projects/1/ringkasan` menunjukkan `todo` 0 | Lihat E4 untuk bentuk tes |
| 2 | Setelah tugas 5 dihapus, `GET /v1/tasks/ekspor.csv` tidak memuat `Cetak struk` | `respons.text` berisi isi berkas |

Dua tes itu juga harus gagal. Perbaikannya besok.

### Titik cek E

- [ ] Dua tes di `test_alur.py` lulus
- [ ] Tiga tes di `test_sampah.py` **gagal** dengan alasan yang benar
- [ ] `.env.test` **tidak** muncul di `git status`
- [ ] Aku bisa menjelaskan kenapa tes database palsu tidak menangkap bug ini

---

## Bagian F — Simpan ke Git dan GitHub (5 menit)

**Ketik di terminal** (ganti `p00` dengan ID-mu):

```text
cd ~/sakura-tasks-sprint
```

```text
git add .gitignore db api
```

```text
git status
```

Pastikan `.env`, `.env.test`, dan `.venv` **tidak** ada di daftar.

```text
git commit -m "test(api): tambah tes validasi, API, integrasi, dan tes bug sampah"
```

```text
git push -u origin minggu8-p00
```

Tidak perlu pull request hari ini.

---

## Jika ada masalah

| Yang kamu lihat | Penyebab | Yang dilakukan |
| --- | --- | --- |
| `no tests ran` atau `collected 0 items` | Salah folder atau salah nama berkas | Jalankan dari `sakura-api-pXX`; nama berkas `test_*.py` |
| `ModuleNotFoundError: No module named 'schemas'` | `pythonpath` belum diatur | Cek Bagian A |
| `KeyError: 'DB_USER'` | `tests/conftest.py` belum ada | Cek D1 |
| Tes palsu menampilkan error koneksi MySQL | Ada panggilan database yang belum diganti | Baca traceback, tambah `monkeypatch` |
| `StopIteration` | `fetch_one` dipanggil lebih banyak dari jawabanmu | Tambah jawaban di `iter([...])` |
| `bukan database uji` | `.env.test` tidak dimuat atau `DB_NAME` salah | Pakai `--env-file .env.test` |
| `Access denied ... 'sakura_test'` | Hak akses belum diberikan | Ulangi `GRANT` di E1 |

### Jalur kejar

Tertinggal di satu bagian? Salin isi file dari lembar ini sesuai urutannya (`pyproject.toml` di A3, lalu `test_schemas.py`, `conftest.py`, `test_tasks.py`), lewati tantangan, lalu lanjut ke bagian yang sedang dikerjakan kelas. Tantangan bisa diselesaikan di rumah.

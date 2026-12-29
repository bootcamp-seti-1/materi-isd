# Selasa — Rilis Update Aplikasi

**29 Desember 2026** · dikerjakan di repo tugas akhirmu

## Cerita

Aplikasimu sudah tayang di `https://<ID>.sakuralab.tech` dengan versi `v1.0.0`. Atasanmu minta perbaikan. Kamu yang harus merilisnya, memantau prosesnya, dan memastikan versi baru benar-benar jalan.

Versi `v1.0.0` sudah disiapkan trainer. Kamu melanjutkan dari situ.

## Apa yang terjadi setelah push ke main?

**Server tidak berubah.** Push ke `main` hanya menyimpan kodemu di GitHub.

```
push ke main        -> kode tersimpan, belum ada yang tayang
publish release     -> tag v1.0.1 dibuat -> GitHub Actions jalan
job image, migrasi  -> membuat image dari kode pada tag itu
job deploy          -> server backup (kalau ada migrasi baru), jalankan migrasi,
                       lalu menyalakan versi baru
```

## Sebelum mulai

1. Jalankan `git pull`. Ada file `.github/workflows/release.yml` buatan trainer. **Jangan ubah file itu.**
2. Jalankan `docker compose up --build`, pastikan aplikasi jalan di laptop.

## Misi 1 — Ubah, tes, push

1. Ubah satu hal yang **kelihatan**, misalnya judul halaman atau teks tombol.
2. Tes di laptop.
3. Commit, lalu push ke `main`.
4. Buka `https://<ID>.sakuralab.tech`. Berubah atau belum? Kenapa?

## Misi 2 — Buat draft release

1. Buka repo di GitHub. Di sisi kanan, klik **Releases**.
2. Klik **Draft a new release**.
3. Klik **Choose a tag**, ketik `v1.0.1`, lalu pilih **Create new tag: v1.0.1 on publish**.
4. **Target**: pilih `main`.
5. **Release title**: `v1.0.1`.
6. Di kotak deskripsi, tulis apa yang berubah.
7. Klik **Save draft**.

Draft **belum** menjalankan apa pun. Periksa lagi: nomor versinya, target-nya, dan apakah kode terakhirmu sudah di-push.

8. Buka draft tadi (ikon pensil), klik **Publish release**. Sekarang baru jalan.

Nomor versi tidak boleh dipakai dua kali. Perbaikan kecil: `v1.0.2`. Fitur baru: `v1.1.0`.

## Cara menulis versi dan catatan release

### Arti `v1.0.1`

```
v   1   .   0   .   1
    |       |       |
  MAJOR   MINOR   PATCH
```

| Angka | Dinaikkan kalau | Contoh |
| --- | --- | --- |
| PATCH (angka ketiga) | Memperbaiki bug atau perubahan kecil | `v1.0.0` -> `v1.0.1` |
| MINOR (angka kedua) | Menambah fitur, fitur lama tetap jalan | `v1.0.1` -> `v1.1.0` |
| MAJOR (angka pertama) | Perubahan besar yang membuat cara pakai lama tidak berlaku | `v1.1.0` -> `v2.0.0` |

- Kalau MINOR naik, PATCH kembali ke 0. Kalau MAJOR naik, MINOR dan PATCH kembali ke 0.
- Angka bukan desimal: setelah `v1.0.9` adalah `v1.0.10`.

### Penulisan tag

| Tulisan | Benar? |
| --- | --- |
| `v1.0.1` | Benar |
| `1.0.1` | Salah, tanpa `v` Actions tidak jalan |
| `V1.0.1` | Salah, `v` harus huruf kecil |
| `v1.1` | Salah, harus tiga angka |
| `v1.0.1-final`, `v1.0.1 revisi` | Salah, ditolak server |

Nomor yang sudah pernah dipakai tidak boleh dipakai lagi, walaupun rilisnya gagal karena kode. Naikkan nomornya.

### Catatan release

**Release title:** nomor versi, boleh ditambah ringkasan pendek. Contoh: `v1.1.0 - Catatan pada tugas`

**Deskripsi:** tulis dari sisi pemakai aplikasi. Pakai bagian yang perlu saja.

```markdown
## Ditambahkan
- Kolom catatan di setiap tugas

## Diperbaiki
- Tombol simpan tidak bisa diklik saat judul panjang

## Diubah
- Judul halaman menjadi "Daftar Tugasku"

## Database
- 001-tambah-kolom-catatan.sql
```

| Kurang baik | Lebih baik |
| --- | --- |
| `update` | `Tambah tombol hapus pada daftar tugas` |
| `fix bug` | `Perbaiki skor yang tidak berubah setelah jawaban benar` |
| `revisi lagi` | `Perbaiki pesan error saat password salah` |

Jangan menulis password, token, atau alamat internal server di catatan release.

## Misi 3 — Pantau prosesnya

1. Buka tab **Actions**.
2. Klik run paling atas (workflow `release`, tag `v1.0.1`).
3. Perhatikan job-nya:

| Job | Yang dikerjakan | Tanda |
| --- | --- | --- |
| `image` | Membuat image web dan API | Hijau |
| `migrasi` | Membungkus file database | Hijau |
| `deploy` | Server mengambil dan menyalakan versi baru | Hijau |

Kuning berputar artinya masih berjalan. Merah artinya gagal.

4. Klik job `deploy`, buka lognya. Cari:
   - nama image berakhiran `:v1.0.1`
   - daftar container dengan status `Up`

## Misi 4 — Pastikan update sudah jalan

1. Buka aplikasimu, tekan `Ctrl + F5`.
2. Perubahanmu harus terlihat.
3. Data lama harus **masih ada**.
4. Coba satu fitur yang menyimpan data.

Actions hijau **belum tentu** aplikasinya sehat. Selalu cek di browser.

## Misi 5 — Ubah database (v1.1.0)

`db/schema.sql` hanya dijalankan saat database pertama kali dibuat. Kalau file itu diubah sekarang, database di server **tidak ikut berubah**. Perubahan ditulis di folder `db/migrations`.

Cara menulis:

- Nama file: tiga angka, lalu nama perubahan. Huruf kecil, pakai tanda `-`.
- Urut: `001-tambah-kolom-catatan.sql`, lalu `002-...`, `003-...`
- Satu file berisi **satu perubahan**.
- File yang sudah berhasil dirilis **tidak boleh diedit**. Buat file baru.
- Menambah saja. Jangan menghapus atau mengganti nama tabel dan kolom.

Contoh isi `db/migrations/001-tambah-kolom-catatan.sql`:

```sql
ALTER TABLE nama_tabel ADD COLUMN catatan VARCHAR(255) NULL;
```

Yang kamu kerjakan:

1. Buat file migrasi.
2. Jalankan di laptop (pakai Git Bash):

   ```bash
   docker compose exec -T db sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE"' < db/migrations/001-tambah-kolom-catatan.sql
   ```

3. Pakai kolom itu di API dan tampilan, lalu tes.
4. Commit, push ke `main`.
5. Buat draft release `v1.1.0`, lalu publish.
6. Di log `deploy` harus ada `Menjalankan 001-...`.

## Kalau error

Buka job yang merah, baca **baris error paling awal**, bukan hanya baris terakhir.

| Gagal di | Penyebab biasanya | Yang dilakukan |
| --- | --- | --- |
| `image` | Build error di kodemu | Perbaiki, tes `docker compose build`, push, rilis nomor **baru** |
| `deploy`: `unauthorized` | Image masih private | Panggil trainer. Setelah dibereskan, klik **Re-run failed jobs** |
| `deploy`: `Nama file salah` | Nama file migrasi tidak sesuai aturan | Ganti namanya, push, rilis nomor baru |
| `deploy`: `Menjalankan 001-...` lalu error | SQL salah | Panggil trainer. Perbaiki file itu, push, rilis nomor baru |
| `deploy`: `Permission denied` | Kunci atau pengaturan repo | Panggil trainer |
| Actions hijau, tapi `502` atau error di browser | Aplikasi mati setelah dinyalakan | Panggil trainer untuk melihat log server |
| Actions hijau, tapi tampilan lama | Cache, belum push, atau tag salah target | `Ctrl + F5`, cek commit pada tag |

Kalau job `deploy` gagal, versi lama biasanya **tetap jalan**.

**Re-run** menjalankan ulang kode yang sama. Dipakai kalau masalahnya di luar kode. Kalau kodemu yang salah, perbaiki dulu dan rilis nomor baru.

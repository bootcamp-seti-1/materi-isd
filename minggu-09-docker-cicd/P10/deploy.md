# Catatan Rilis & Penyebaran (P10)

## Cara merilis

```text
./rilis.sh 0.1.0
```

`rilis.sh` menjalankan `./ci.sh` lebih dulu (tes API, lint web, build web, bangun
image, uji asap). Hanya bila CI hijau, image dibangun dengan tag versi dan dikirim
ke registry lokal:

```text
localhost:5000/p10-api:<versi>
localhost:5000/p10-web:<versi>
```

Cek isi registry:

```text
curl http://localhost:5000/v2/_catalog
curl http://localhost:5000/v2/p10-api/tags/list
```

Catatan praktik di mesin ini: bila stack `prod` sedang berjalan di port 8000/8080,
langkah uji asap CI gagal (`port is already allocated`). Matikan dulu dengan
`docker compose -p prod -f docker-compose.deploy.yml down` (tanpa `-v`, volume
aman), baru jalankan rilis, lalu sebarkan lagi.

## Cara menyebarkan

1. Pastikan registry berjalan (`docker ps` memuat `registry`; bila mati,
   `docker start registry`).
2. Ubah `VERSI=<versi>` di `.env` (folder P10), misalnya `VERSI=0.2.0`.
3. Sebarkan dari image registry (bukan build dari kode):

```text
docker compose -p prod -f docker-compose.deploy.yml up -d
```

Versi yang benar-benar jalan terlihat di kolom `IMAGE` pada `docker ps`
(mis. `localhost:5000/p10-api:0.2.0`). API: http://localhost:8000,
web: http://localhost:8080.

## Cara rollback

Rollback hanya mengganti satu nilai di `.env`, karena setiap rilis punya tag tetap
di registry:

1. Ubah `VERSI` kembali ke versi lama (mis. `VERSI=0.1.0`).
2. Jalankan perintah penyebaran yang sama (`up -d`).
3. Hanya `api`/`web` yang dibuat ulang; `db` tetap `Running` dan data di volume
   `prod_db-data` tidak berubah.

## Hal yang tidak boleh dilakukan

- **Jangan `docker compose ... down -v` di server sungguhan.** `-v` menghapus
  volume, yaitu seluruh data database. Pada latihan ini aman karena datanya milik
  sendiri; di produksi perintah itu adalah bencana. Menghentikan penyebaran uji
  cukup dengan `down` tanpa `-v`.
- Jangan merilis dari CI merah: `rilis.sh` memang berhenti otomatis bila CI gagal.
- Jangan mengubah `VERSI` ke versi yang belum dirilis (`manifest ... not found`);
  cek dulu lewat `tags/list`.
- Mengganti image tidak menjalankan migrasi SQL: `db/docker-init.sh` hanya jalan
  sekali saat volume kosong. Perubahan struktur database butuh migrasi SQL baru
  yang dijalankan ke database berjalan, setelah backup.

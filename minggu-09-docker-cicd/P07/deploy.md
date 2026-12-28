# Dokumentasi CI/CD Lokal & Deployment P07

## 1. Perintah Menjalankan Pipeline CI Lokal
```bash
./ci.sh
```
Tahapan di dalam `ci.sh`:
1. **Tes API** (`uv run pytest`): menjalankan seluruh unit/integrasi tes backend.
2. **Lint web** (`npm run lint`): memeriksa kualitas kode frontend dengan `oxlint`.
3. **Build web** (`npm run build`): membangun aset statis produksi dengan Vite.
4. **Bangun image** (`docker compose -p p07ci build`): membangun image kontainer `api` dan `web`.
5. **Uji asap** (`docker compose -p p07ci up -d --wait`): menyalakan seluruh stack (`db`, `api`, `web`) di proyek terpisah `p07ci`, menguji endpoint API `/openapi.json`, lalu membersihkan kontainer dan volume sementara secara otomatis lewat `trap`.

## 2. Perintah Merilis Versi Baru ke Registry
```bash
./rilis.sh <versi>
# Contoh:
./rilis.sh 0.1.0
```
Skrip memeriksa kesiapan registry (`localhost:5000`), menjalankan `./ci.sh` terlebih dahulu (berhenti otomatis jika CI gagal), lalu membangun dan mengirim image `localhost:5000/p07-api:<versi>` serta `localhost:5000/p07-web:<versi>` ke registry.

## 3. Perintah Deploy dan Rollback
- **Deploy versi tertentu:** ubah `VERSI=<versi>` pada `.env`, lalu jalankan:
  ```bash
  docker compose -p prod -f docker-compose.deploy.yml up -d --wait
  ```
- **Rollback ke versi sebelumnya:** ubah kembali `VERSI` di `.env` ke tag stabil sebelumnya (misalnya dari `0.2.0` kembali ke `0.1.0`) dan jalankan ulang:
  ```bash
  docker compose -p prod -f docker-compose.deploy.yml up -d --wait
  ```

## 4. Pemisahan Compose Pengembangan vs Produksi
- **`docker-compose.yml` (Pengembangan):** membangun image langsung dari kode sumber lokal (`build: ./api` dan `build: ./web`) dengan nama proyek bawaan sehingga cocok untuk iterasi kode cepat.
- **`docker-compose.deploy.yml` (Produksi):** menarik image bertag versi tetap dari registry (`image: localhost:5000/p07-api:${VERSI}` dan `localhost:5000/p07-web:${VERSI}`) tanpa perintah `build`, serta dijalankan di proyek terpisah (`-p prod`) agar volume database produksi terisolasi dan data tetap bertahan saat upgrade maupun rollback.

# Rilis dan Deploy — P07

## Rilis
Jalankan `./rilis.sh <versi>`, misalnya `./rilis.sh 0.1.0`.

## Deploy
Atur `VERSI` di `.env`, lalu jalankan:
`docker compose -p prod -f docker-compose.deploy.yml up -d`

## Rollback
Atur `VERSI` ke tag lama yang tersedia di registry, lalu jalankan perintah deploy yang sama.

## Peringatan
Jangan gunakan `docker compose down -v` pada deployment; opsi `-v` menghapus volume database dan datanya.


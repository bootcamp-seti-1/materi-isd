# Catatan Docker

## F6 — Eksperimen volume

- Menambahkan tugas `Uji volume` lewat web. Jumlah tugas berubah dari 8 menjadi 9.
- Setelah `docker compose down` lalu `docker compose up -d`, tugas `Uji volume` masih ada. Container dan network dibuat ulang, tetapi data tetap tersimpan di volume `p09_db-data`.
- Setelah `docker compose down -v` lalu `docker compose up -d`, volume lama terhapus dan volume baru dibuat. Inisialisasi database berjalan lagi; `Uji volume` hilang dan tersisa 8 tugas awal dari seed.

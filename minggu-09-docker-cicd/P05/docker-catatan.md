# Catatan Docker - P05

## Cara menjalankan

```bash
cp .env.example .env
# Isi password kuat pada .env
docker compose up --build
```

- Web: http://localhost:8080
- API: http://localhost:8000
- Dokumentasi API: http://localhost:8000/docs

## Catatan percobaan

- Container API tidak menyertakan berkas `.env`, sehingga variabel database diberikan oleh Docker Compose.
- Build web memakai multi-stage: Node untuk membangun, nginx untuk menyajikan hasil `dist`.
- Volume `db-data` membuat data MySQL bertahan saat `docker compose down`.

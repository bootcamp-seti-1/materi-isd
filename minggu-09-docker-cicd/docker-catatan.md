# Catatan Docker 🐳

## Refleksi

Meskipun aku belum sepenuhnya paham Docker, menurutku Docker menarik. Docker mempermudah penyaluran atau distribusi proyek ke server karena aplikasi berjalan di dalam container dengan kebutuhan sistem yang bisa disiapkan secara konsisten.

Aku juga merasa Docker sangat membantu untuk menggabungkan dan menjalankan beberapa bagian aplikasi. Dengan Docker Compose, database, API, dan web bisa diatur bersama lalu dijalankan lewat satu perintah. Menurutku itu sangat menarik.


## G2 — Latihan: cari kebocoran 🔑
Perintah yang dijalankan:

```bash
docker history sakura-tasks-sprint-api
```

| IMAGE | CREATED | CREATED BY | SIZE | COMMENT |
|---|---|---|---:|---|
| `5f287942064b` | 24 hours ago | `CMD ["fastapi" "run" "main.py" "--host" "0.0…` | 0B | `buildkit.dockerfile.v0` |
| `<missing>` | 24 hours ago | `EXPOSE 8000/tcp` | 0B | `buildkit.dockerfile.v0` |
| `<missing>` | 24 hours ago | `ENV PATH=/app/.venv/bin:/usr/local/bin:/usr/…` | 0B | `buildkit.dockerfile.v0` |
| `<missing>` | 24 hours ago | `COPY . . # buildkit` | 127kB | `buildkit.dockerfile.v0` |
| `<missing>` | 24 hours ago | `RUN /bin/sh -c uv sync --frozen --no-dev --n…` | 124MB | `buildkit.dockerfile.v0` |
| `<missing>` | 24 hours ago | `COPY pyproject.toml uv.lock ./ # buildkit` | 381kB | `buildkit.dockerfile.v0` |
| `<missing>` | 24 hours ago | `WORKDIR /app` | 8.19kB | `buildkit.dockerfile.v0` |
| `<missing>` | 24 hours ago | `COPY /uv /usr/local/bin/uv # buildkit` | 43.7MB | `buildkit.dockerfile.v0` |
| `<missing>` | 4 days ago | `CMD ["python3"]` | 0B | `buildkit.dockerfile.v0` |
| `<missing>` | 4 days ago | `RUN /bin/sh -c set -eux; for src in idle3 p…` | 16.4kB | `buildkit.dockerfile.v0` |
| `<missing>` | 4 days ago | `RUN /bin/sh -c set -eux; savedAptMark="$(a…` | 41.4MB | `buildkit.dockerfile.v0` |
| `<missing>` | 4 days ago | `ENV PYTHON_SHA256=b5796915dc45ff745cfb4e990a…` | 0B | `buildkit.dockerfile.v0` |
| `<missing>` | 4 days ago | `ENV PYTHON_VERSION=3.12.16` | 0B | `buildkit.dockerfile.v0` |
| `<missing>` | 4 days ago | `ENV GPG_KEY=7169605F62C751356D054A26A821E680…` | 0B | `buildkit.dockerfile.v0` |
| `<missing>` | 4 days ago | `RUN /bin/sh -c set -eux; apt-get update; a…` | 4.79MB | `buildkit.dockerfile.v0` |
| `<missing>` | 4 days ago | `ENV LANG=C.UTF-8` | 0B | `buildkit.dockerfile.v0` |
| `<missing>` | 4 days ago | `ENV PATH=/usr/local/bin:/usr/local/sbin:/usr…` | 0B | `buildkit.dockerfile.v0` |
| `<missing>` | 5 days ago | `# debian.sh --arch 'amd64' out/ 'trixie' '@1…` | 88MB | `debuerreotype 0.18` |
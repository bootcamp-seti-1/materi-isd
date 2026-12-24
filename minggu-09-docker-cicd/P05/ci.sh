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
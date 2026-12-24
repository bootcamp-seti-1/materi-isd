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
#!/usr/bin/env bash
# Menjalankan test_ongkir.py terhadap satu mutan. Pakai: bash uji_mutan.sh a
set -e
tmp=$(mktemp -d)
cp test_ongkir.py "$tmp/"
cp "mutan-$1.py" "$tmp/ongkir.py"
cd "$tmp"
uv run --with pytest pytest -q -p no:cacheprovider || true
rm -rf "$tmp"

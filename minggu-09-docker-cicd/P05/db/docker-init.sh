#!/bin/bash
# Dijalankan otomatis oleh image MySQL SEKALI saat database baru dibuat.
# Urutan sama dengan db/reset.sh: skema, data awal, lalu migrasi bernomor.
for berkas in /sakura-db/schema.sql /sakura-db/seed.sql /sakura-db/migrations/*.sql; do
  [ -e "$berkas" ] || continue
  echo "docker-init: $berkas"
  mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE" < "$berkas" || exit 1
done

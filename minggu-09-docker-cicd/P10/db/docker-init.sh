#!/bin/bash
set -eo pipefail

for berkas in /sakura-db/schema.sql /sakura-db/seed.sql /sakura-db/migrations/*.sql; do
  [ -e "$berkas" ] || continue
  echo "docker-init: $berkas"
  mysql -u"$MYSQL_USER" -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE" < "$berkas"
done

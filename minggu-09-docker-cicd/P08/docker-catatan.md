agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker run --name sakura_p08_docker -e MYSQL_ROOT_PASSWORD=sakura123 -e MYSQL_DATABASE=sakura_db -p 3307:3306 -d mysql:8.4
c9eba3b30ddbffb77f040e7840fb56f4b68d47120ad8f3e779e758687c54d2dc
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker ps
CONTAINER ID   IMAGE       COMMAND                  CREATED          STATUS          PORTS                                                    NAMES
c9eba3b30ddb   mysql:8.4   "docker-entrypoint.s…"   23 seconds ago   Up 22 seconds   33060/tcp, 0.0.0.0:3307->3306/tcp, [::]:3307->3306/tcp   sakura_p08_docker
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker logs sakura_p08_docker
2026-12-22 02:36:43+00:00 [Note] [Entrypoint]: Entrypoint script for MySQL Server 8.4.13.1-1.el9 started.
2026-12-22 02:36:44+00:00 [Note] [Entrypoint]: Switching to dedicated user 'mysql'
2026-12-22 02:36:44+00:00 [Note] [Entrypoint]: Entrypoint script for MySQL Server 8.4.13.1-1.el9 started.
2026-12-22 02:36:45+00:00 [Note] [Entrypoint]: Initializing database files
2026-12-22T02:36:45.246607Z 0 [System] [MY-015017] [Server] MySQL Server Initialization - start.
2026-12-22T02:36:45.250681Z 0 [System] [MY-013169] [Server] /usr/sbin/mysqld (mysqld 8.4.13) initializing of server in progress as process 80
2026-12-22T02:36:45.250738Z 0 [System] [MY-015150] [Server] Server version with update: '8.4.13.1'
2026-12-22T02:36:45.280671Z 1 [System] [MY-013576] [InnoDB] InnoDB initialization has started.
2026-12-22T02:36:46.864259Z 1 [System] [MY-013577] [InnoDB] InnoDB initialization has ended.
2026-12-22T02:36:49.355987Z 6 [Warning] [MY-010453] [Server] root@localhost is created with an empty password ! Please consider switching off the --initialize-insecure option.
2026-12-22T02:36:53.042522Z 0 [System] [MY-015018] [Server] MySQL Server Initialization - end.
2026-12-22 02:36:53+00:00 [Note] [Entrypoint]: Database files initialized
2026-12-22 02:36:53+00:00 [Note] [Entrypoint]: Starting temporary server
2026-12-22T02:36:53.162343Z 0 [System] [MY-015015] [Server] MySQL Server - start.
2026-12-22T02:36:53.706705Z 0 [System] [MY-010116] [Server] /usr/sbin/mysqld (mysqld 8.4.13) starting as process 119
2026-12-22T02:36:53.706715Z 0 [System] [MY-015150] [Server] Server version with update: '8.4.13.1'
2026-12-22T02:36:53.746727Z 1 [System] [MY-013576] [InnoDB] InnoDB initialization has started.
2026-12-22T02:36:54.742166Z 1 [System] [MY-013577] [InnoDB] InnoDB initialization has ended.
2026-12-22T02:36:55.365358Z 0 [Warning] [MY-010068] [Server] CA certificate ca.pem is self signed.
2026-12-22T02:36:55.365416Z 0 [System] [MY-013602] [Server] Channel mysql_main configured to support TLS. Encrypted connections are now supported for this channel.
2026-12-22T02:36:55.372173Z 0 [Warning] [MY-011810] [Server] Insecure configuration for --pid-file: Location '/var/run/mysqld' in the path is accessible to all OS users. Consider choosing a different directory.
2026-12-22T02:36:55.427045Z 0 [System] [MY-011323] [Server] X Plugin ready for connections. Socket: /var/run/mysqld/mysqlx.sock
2026-12-22T02:36:55.428075Z 0 [System] [MY-010931] [Server] /usr/sbin/mysqld: ready for connections. Version: '8.4.13'  socket: '/var/run/mysqld/mysqld.sock'  port: 0  MySQL Community Server - GPL.
2026-12-22 02:36:55+00:00 [Note] [Entrypoint]: Temporary server started.
'/var/lib/mysql/mysql.sock' -> '/var/run/mysqld/mysqld.sock'
2026-12-22 02:37:02+00:00 [Note] [Entrypoint]: Creating database sakura_db

2026-12-22 02:37:02+00:00 [Note] [Entrypoint]: Stopping temporary server
2026-12-22T02:37:02.465537Z 11 [System] [MY-013172] [Server] Received SHUTDOWN from user root. Shutting down mysqld (Version: 8.4.13).
2026-12-22T02:37:03.648802Z 0 [System] [MY-010910] [Server] /usr/sbin/mysqld: Shutdown complete (mysqld 8.4.13)  MySQL Community Server - GPL.
2026-12-22T02:37:03.648909Z 0 [System] [MY-015016] [Server] MySQL Server - end.
2026-12-22 02:37:04+00:00 [Note] [Entrypoint]: Temporary server stopped

2026-12-22 02:37:04+00:00 [Note] [Entrypoint]: MySQL init process done. Ready for start up.

2026-12-22T02:37:04.526767Z 0 [System] [MY-015015] [Server] MySQL Server - start.
2026-12-22T02:37:04.939752Z 0 [System] [MY-010116] [Server] /usr/sbin/mysqld (mysqld 8.4.13) starting as process 1
2026-12-22T02:37:04.939762Z 0 [System] [MY-015150] [Server] Server version with update: '8.4.13.1'
2026-12-22T02:37:04.955601Z 1 [System] [MY-013576] [InnoDB] InnoDB initialization has started.
2026-12-22T02:37:05.700048Z 1 [System] [MY-013577] [InnoDB] InnoDB initialization has ended.
2026-12-22T02:37:06.235704Z 0 [Warning] [MY-010068] [Server] CA certificate ca.pem is self signed.
2026-12-22T02:37:06.235846Z 0 [System] [MY-013602] [Server] Channel mysql_main configured to support TLS. Encrypted connections are now supported for this channel.
2026-12-22T02:37:06.243606Z 0 [Warning] [MY-011810] [Server] Insecure configuration for --pid-file: Location '/var/run/mysqld' in the path is accessible to all OS users. Consider choosing a different directory.
2026-12-22T02:37:06.291263Z 0 [System] [MY-011323] [Server] X Plugin ready for connections. Bind-address: '::' port: 33060, socket: /var/run/mysqld/mysqlx.sock
2026-12-22T02:37:06.291579Z 0 [System] [MY-010931] [Server] /usr/sbin/mysqld: ready for connections. Version: '8.4.13'  socket: '/var/run/mysqld/mysqld.sock'  port: 3306  MySQL Community Server - GPL.
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker exec -it sakura_p08_docker mysql -uroot -psakura123 sakura_db -e "SHOW TABLES"
mysql: [Warning] Using a password on the command line interface can be insecure.
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker exec -i sakura_p08_docker 
mysql -uroot -psakura123 sakura_db < db/schema.sql
mysql: [Warning] Using a password on the command line interface can be insecure.
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker exec -i sakura_p08_docker mysql -uroot -p sakura_db < db/seed.sql
Enter password: ERROR 1045 (28000): Access denied for user 'root'@'localhost' (using password: YES)
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker exec -i sakura_p08_docker mysql -uroot -psakura123 sakura_db < db/seed.sql
mysql: [Warning] Using a password on the command line interface can be insecure.
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker exec -it sakura_p08_docker mysql -uroot -psakura123 sakura_db -e "SHOW TABLES"
mysql: [Warning] Using a password on the command line interface can be insecure.
+---------------------+
| Tables_in_sakura_db |
+---------------------+
| projects            |
| tasks               |
+---------------------+
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ for f in db/migrations/*.sql; do docker exec -i sakura_p08_docker mysql -uroot -psakura123 sakura_db < "$f"; done
mysql: [Warning] Using a password on the command line interface can be insecure.
mysql: [Warning] Using a password on the command line interface can be insecure.
mysql: [Warning] Using a password on the command line interface can be insecure.
mysql: [Warning] Using a password on the command line interface can be insecure.
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker exec -it sakura_p08_docker mysql -uroot -psakura123 sakura_db -e "SELECT COUNT(*) AS jumlah FROM tasks"
mysql: [Warning] Using a password on the command line interface can be insecure.
+--------+
| jumlah |
+--------+
|      8 |
+--------+
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker stop sakura_p08_docker
sakura_p08_docker
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker ps -a
CONTAINER ID   IMAGE       COMMAND                  CREATED         STATUS                     PORTS     NAMES
c9eba3b30ddb   mysql:8.4   "docker-entrypoint.s…"   8 minutes ago   Exited (0) 6 seconds ago             sakura_p08_docker
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker start sakura_p08_docker
sakura_p08_docker
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker exec -it sakura_p08_docker mysql -uroot -psakura123 sakura_db -e "SELECT COUNT(*) FROM tasks"
mysql: [Warning] Using a password on the command line interface can be insecure.
+----------+
| COUNT(*) |
+----------+
|        8 |
+----------+
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker rm -f sakura_p08_docker 
sakura_p08_docker

agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08/api$ docker images sakura-api
                                                                                           i Info →   U  In Use
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
sakura-api:dev   e2271c89d71c        400MB         97.5MB        

## menjalankan db
```bash
docker run --rm -p 8000:8000 --add-host=host.docker.internal:host-gateway -e DB_HOST=host.docker.internal -e DB_PORT=3307 -e DB_USER=root -e DB_PASSWORD=sakura123 -e DB_NAME=sakura_db sakura-api:dev
```

## membuat db
```bash
docker run --name sakura_p08_docker -e MYSQL_ROOT_PASSWORD=sakura123 -e MYSQL_DATABASE=sakura_db -p 3307:3306 -d mysql:8.4
```

## mengisi db
```bash
docker exec -i sakura_p08_docker mysql -uroot -psakura123 sakura_db < db/schema.sql
docker exec -i sakura_p08_docker mysql -uroot -psakura123 sakura_db < db/seed.sql 
for f in db/migrations/*.sql; do
  echo "Menjalankan $f"
  docker exec -i -e MYSQL_PWD='sakura123' sakura_p08_docker \
    mysql -uroot sakura_db < "$f" || break
done
```

docker images sakura-web
                                                                                           i Info →   U  In Use
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
sakura-web:dev   139a3c4450e1        103MB         28.9MB    U   

prompt docker compose down -v untuk menghapus volume yang ditambahkan agar kemabali seperti semula


agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker compose exec api env
PATH=/app/.venv/bin:/usr/local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
HOSTNAME=9924fb0524e7
TERM=xterm
CORS_ORIGINS=http://localhost:8080
DB_HOST=db
DB_NAME=sakura_db
DB_PASSWORD=sakura123
DB_USER=sakura_p08_docker
LOG_LEVEL=INFO
LANG=C.UTF-8
GPG_KEY=7169605F62C751356D054A26A821E680E5FA6305
PYTHON_VERSION=3.12.16
PYTHON_SHA256=b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c
PYTHONUNBUFFERED=1
HOME=/root
agam@Pili:/mnt/d/bootcamp-seti/software/materi-isd/minggu-09-docker-cicd/P08$ docker history p08-api
IMAGE          CREATED          CREATED BY                                      SIZE      COMMENT
030be7c85815   23 minutes ago   CMD ["fastapi" "run" "main.py" "--host" "0.0…   0B        buildkit.dockerfile.v0
<missing>      23 minutes ago   EXPOSE 8000/tcp                                 0B        buildkit.dockerfile.v0
<missing>      23 minutes ago   ENV PATH=/app/.venv/bin:/usr/local/bin:/usr/…   0B        buildkit.dockerfile.v0
<missing>      23 minutes ago   COPY . . # buildkit                             77.8kB    buildkit.dockerfile.v0
<missing>      23 minutes ago   RUN /bin/sh -c uv sync --frozen --no-dev --n…   124MB     buildkit.dockerfile.v0
<missing>      23 minutes ago   COPY pyproject.toml uv.lock ./ # buildkit       381kB     buildkit.dockerfile.v0
<missing>      24 hours ago     WORKDIR /app                                    8.19kB    buildkit.dockerfile.v0
<missing>      24 hours ago     COPY /uv /usr/local/bin/uv # buildkit           43.7MB    buildkit.dockerfile.v0
<missing>      4 days ago       CMD ["python3"]                                 0B        buildkit.dockerfile.v0
<missing>      4 days ago       RUN /bin/sh -c set -eux;  for src in idle3 p…   16.4kB    buildkit.dockerfile.v0
<missing>      4 days ago       RUN /bin/sh -c set -eux;   savedAptMark="$(a…   41.4MB    buildkit.dockerfile.v0
<missing>      4 days ago       ENV PYTHON_SHA256=b5796915dc45ff745cfb4e990a…   0B        buildkit.dockerfile.v0
<missing>      4 days ago       ENV PYTHON_VERSION=3.12.16                      0B        buildkit.dockerfile.v0
<missing>      4 days ago       ENV GPG_KEY=7169605F62C751356D054A26A821E680…   0B        buildkit.dockerfile.v0
<missing>      4 days ago       RUN /bin/sh -c set -eux;  apt-get update;  a…   4.79MB    buildkit.dockerfile.v0
<missing>      4 days ago       ENV LANG=C.UTF-8                                0B        buildkit.dockerfile.v0
<missing>      4 days ago       ENV PATH=/usr/local/bin:/usr/local/sbin:/usr…   0B        buildkit.dockerfile.v0
<missing>      5 days ago       # debian.sh --arch 'amd64' out/ 'trixie' '@1…   88MB      debuerreotype 0.18
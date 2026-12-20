import logging


def test_x_request_id_header_8_karakter_dan_unik(client):
    r1 = client.get("/")
    r2 = client.get("/")
    id1 = r1.headers.get("X-Request-ID")
    id2 = r2.headers.get("X-Request-ID")
    assert id1 is not None and len(id1) == 8
    assert id2 is not None and len(id2) == 8
    assert id1 != id2


def test_log_permintaan_http(client, caplog):
    with caplog.at_level(logging.INFO, logger="sakura.http"):
        client.get("/v1/tasks")
    assert any("GET /v1/tasks -> 200" in m for m in caplog.messages)


def test_log_tugas_dibuat(client, caplog):
    with caplog.at_level(logging.INFO, logger="sakura.tasks"):
        r = client.post("/v1/tasks", json={"project_id": 1, "title": "Log dibuat"})
    assert r.status_code == 201
    tid = r.json()["id"]
    assert any(f"tugas dibuat id={tid} project=1" in m for m in caplog.messages)


def test_log_tugas_tidak_ditemukan(client, caplog):
    with caplog.at_level(logging.WARNING, logger="sakura.tasks"):
        r = client.get("/v1/tasks/999")
    assert r.status_code == 404
    assert any("tugas tidak ditemukan id=999" in m for m in caplog.messages)


def test_log_dipindah_sampah(client, caplog):
    with caplog.at_level(logging.INFO, logger="sakura.tasks"):
        r = client.delete("/v1/tasks/1")
    assert r.status_code == 204
    assert any("tugas dipindah ke sampah id=1" in m for m in caplog.messages)


def test_log_dipulihkan(client, caplog):
    client.delete("/v1/tasks/1")
    with caplog.at_level(logging.INFO, logger="sakura.tasks"):
        client.post("/v1/tasks/1/pulihkan")
    assert any("tugas dipulihkan id=1" in m for m in caplog.messages)


def test_log_impor_berhasil(client, caplog):
    isi = "project_id,title,status,priority,due_date\n1,Impor sukses,todo,2,\n"
    with caplog.at_level(logging.INFO, logger="sakura.tasks"):
        client.post("/v1/tasks/impor", files={"file": ("a.csv", isi, "text/csv")})
    assert any("impor selesai jumlah=1" in m for m in caplog.messages)


def test_log_impor_ditolak(client, caplog):
    isi = "project_id,title,status,priority,due_date\n1,ab,todo,2,\n"
    with caplog.at_level(logging.WARNING, logger="sakura.tasks"):
        client.post("/v1/tasks/impor", files={"file": ("a.csv", isi, "text/csv")})
    assert any("impor ditolak kesalahan=" in m for m in caplog.messages)
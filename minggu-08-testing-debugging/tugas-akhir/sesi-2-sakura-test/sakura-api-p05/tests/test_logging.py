import logging


def _records(caplog, nama_logger):
    return [r for r in caplog.records if r.name == nama_logger]


def _pesan(caplog, nama_logger):
    return [r.getMessage() for r in _records(caplog, nama_logger)]


def _cari(caplog, nama_logger, pesan):
    return [
        r
        for r in _records(caplog, nama_logger)
        if r.getMessage() == pesan
    ]


def test_log_tugas_dibuat_dipindah_ke_sampah_dan_dipulihkan(client, caplog):
    with caplog.at_level(logging.DEBUG):
        respons = client.post(
            "/v1/tasks",
            json={"project_id": 1, "title": "Tugas dengan log", "priority": 2},
        )
    assert respons.status_code == 201
    task_id = respons.json()["id"]
    records = _cari(caplog, "sakura.tasks", f"tugas dibuat id={task_id} project=1")
    assert len(records) == 1
    assert records[0].levelno == logging.INFO

    caplog.clear()
    with caplog.at_level(logging.DEBUG):
        respons = client.delete("/v1/tasks/5")
    assert respons.status_code == 204
    records = _cari(caplog, "sakura.tasks", "tugas dipindah ke sampah id=5")
    assert len(records) == 1
    assert records[0].levelno == logging.INFO

    caplog.clear()
    with caplog.at_level(logging.DEBUG):
        respons = client.post("/v1/tasks/5/pulihkan")
    assert respons.status_code == 200
    records = _cari(caplog, "sakura.tasks", "tugas dipulihkan id=5")
    assert len(records) == 1
    assert records[0].levelno == logging.INFO


def test_log_tugas_tidak_ditemukan_warning(client, caplog):
    with caplog.at_level(logging.DEBUG):
        respons = client.get("/v1/tasks/999")

    assert respons.status_code == 404
    records = _cari(caplog, "sakura.tasks", "tugas tidak ditemukan id=999")
    assert len(records) == 1
    assert records[0].levelno == logging.WARNING


def test_log_impor_berhasil_dan_ditolak(client, caplog):
    teks = (
        "project_id,title,status,priority,due_date\n"
        "1,Foto produk kue,todo,2,2099-12-30\n"
        "2,Tombol diskon,todo,1,\n"
    )
    with caplog.at_level(logging.DEBUG):
        respons = client.post(
            "/v1/tasks/impor",
            files={"file": ("data.csv", teks.encode("utf-8"), "text/csv")},
        )
    assert respons.status_code == 200
    records = _cari(caplog, "sakura.tasks", "impor selesai jumlah=2")
    assert len(records) == 1
    assert records[0].levelno == logging.INFO

    caplog.clear()
    teks_salah = "project_id,title,status,priority,due_date\n1,ab,todo,1,\n"
    with caplog.at_level(logging.DEBUG):
        respons = client.post(
            "/v1/tasks/impor",
            files={"file": ("salah.csv", teks_salah.encode("utf-8"), "text/csv")},
        )
    assert respons.status_code == 422
    records = [
        r
        for r in _records(caplog, "sakura.tasks")
        if r.getMessage().startswith("impor ditolak kesalahan=")
    ]
    assert len(records) == 1
    assert records[0].levelno == logging.WARNING


def test_log_http_setiap_permintaan_dan_header_request_id(client, caplog):
    with caplog.at_level(logging.DEBUG):
        r1 = client.get("/v1/tasks?limit=1")
        r2 = client.get("/v1/tasks/1")
        r3 = client.get("/v1/tasks/999")

    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r3.status_code == 404

    ids = [
        r1.headers["X-Request-ID"],
        r2.headers["X-Request-ID"],
        r3.headers["X-Request-ID"],
    ]
    assert all(len(i) == 8 for i in ids)
    assert len(set(ids)) == 3

    pesan = _pesan(caplog, "sakura.http")
    assert "GET /v1/tasks -> 200" in pesan
    assert "GET /v1/tasks/1 -> 200" in pesan
    assert "GET /v1/tasks/999 -> 404" in pesan
    assert all(r.levelno == logging.INFO for r in _records(caplog, "sakura.http"))


def test_header_request_id_di_semua_jenis_respons_dan_log_method(client, caplog):
    with caplog.at_level(logging.DEBUG):
        r404 = client.get("/v1/tasks/999")
        r422 = client.post("/v1/tasks", json={"project_id": 0, "title": "ab"})
        r204 = client.delete("/v1/tasks/5")
        r201 = client.post("/v1/tasks", json={"project_id": 1, "title": "Judul valid"})

    assert r404.status_code == 404
    assert r422.status_code == 422
    assert r204.status_code == 204
    assert r201.status_code == 201
    for respons in (r404, r422, r204, r201):
        assert len(respons.headers["X-Request-ID"]) == 8

    pesan = _pesan(caplog, "sakura.http")
    assert "GET /v1/tasks/999 -> 404" in pesan
    assert "POST /v1/tasks -> 422" in pesan
    assert "DELETE /v1/tasks/5 -> 204" in pesan
    assert "POST /v1/tasks -> 201" in pesan

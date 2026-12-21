import logging


def _ada_log(caplog, name, level, message):
    return any(
        record.name == name
        and record.levelno == level
        and record.getMessage() == message
        for record in caplog.records
    )


def test_setiap_respons_punya_x_request_id_unik_8_karakter(client):
    ids = []
    for _ in range(10):
        respons = client.get("/")
        assert respons.status_code == 200
        assert "x-request-id" in respons.headers
        request_id = respons.headers["x-request-id"]
        assert len(request_id) == 8
        ids.append(request_id)

    assert len(set(ids)) == len(ids)


def test_respons_error_juga_punya_x_request_id(client):
    respons = client.get("/v1/tasks/999")
    assert respons.status_code == 404
    assert len(respons.headers["x-request-id"]) == 8

    validasi = client.post("/v1/tasks", json={"project_id": 1, "title": "ab"})
    assert validasi.status_code == 422
    assert len(validasi.headers["x-request-id"]) == 8


def test_log_http_mencatat_setiap_permintaan(client, caplog):
    with caplog.at_level(logging.INFO, logger="sakura.http"):
        sukses = client.get("/")
        assert sukses.status_code == 200
        gagal = client.get("/v1/tasks/999")
        assert gagal.status_code == 404

    assert _ada_log(caplog, "sakura.http", logging.INFO, "GET / -> 200")
    assert _ada_log(
        caplog, "sakura.http", logging.INFO, "GET /v1/tasks/999 -> 404"
    )


def test_log_tugas_dibuat_dihapus_dan_dipulihkan(client, caplog):
    with caplog.at_level(logging.INFO, logger="sakura.tasks"):
        buat = client.post(
            "/v1/tasks",
            json={"project_id": 1, "title": "Tugas untuk log"},
        )
        assert buat.status_code == 201
        id_baru = buat.json()["id"]
        assert _ada_log(
            caplog,
            "sakura.tasks",
            logging.INFO,
            f"tugas dibuat id={id_baru} project=1",
        )

        caplog.clear()
        hapus = client.delete(f"/v1/tasks/{id_baru}")
        assert hapus.status_code == 204
        assert _ada_log(
            caplog,
            "sakura.tasks",
            logging.INFO,
            f"tugas dipindah ke sampah id={id_baru}",
        )

        caplog.clear()
        pulih = client.post(f"/v1/tasks/{id_baru}/pulihkan")
        assert pulih.status_code == 200
        assert _ada_log(
            caplog,
            "sakura.tasks",
            logging.INFO,
            f"tugas dipulihkan id={id_baru}",
        )


def test_log_tugas_tidak_ditemukan_warning(client, caplog):
    with caplog.at_level(logging.WARNING, logger="sakura.tasks"):
        respons = client.get("/v1/tasks/999")

    assert respons.status_code == 404
    assert any(
        record.name == "sakura.tasks"
        and record.levelno == logging.WARNING
        and record.getMessage() == "tugas tidak ditemukan id=999"
        for record in caplog.records
    )


def test_log_impor_berhasil_dan_ditolak(client, caplog):
    isi_berhasil = (
        "project_id,title,status,priority,due_date\n"
        "1,Impor lewat log,todo,2,\n"
    )
    with caplog.at_level(logging.INFO, logger="sakura.tasks"):
        berhasil = client.post(
            "/v1/tasks/impor",
            files={"file": ("berhasil.csv", isi_berhasil, "text/csv")},
        )
        assert berhasil.status_code == 200
        assert any(
            record.name == "sakura.tasks"
            and record.levelno == logging.INFO
            and record.getMessage() == "impor selesai jumlah=1"
            for record in caplog.records
        )

    caplog.clear()
    isi_ditolak = (
        "project_id,title,status,priority,due_date\n"
        "1,Baris valid,todo,2,\n"
        "1,ab,todo,2,\n"
    )
    with caplog.at_level(logging.WARNING, logger="sakura.tasks"):
        ditolak = client.post(
            "/v1/tasks/impor",
            files={"file": ("ditolak.csv", isi_ditolak, "text/csv")},
        )
        assert ditolak.status_code == 422
        assert any(
            record.name == "sakura.tasks"
            and record.levelno == logging.WARNING
            and record.getMessage().startswith("impor ditolak kesalahan=")
            for record in caplog.records
        )

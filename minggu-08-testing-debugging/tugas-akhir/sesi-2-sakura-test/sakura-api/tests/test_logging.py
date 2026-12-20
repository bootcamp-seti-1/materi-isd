import logging
import re


def test_request_id_delapan_karakter_dan_log_http(client, caplog):
    with caplog.at_level(logging.INFO, logger="sakura.http"):
        beranda = client.get("/")
        tidak_ditemukan = client.get("/v1/tasks/999")

    assert beranda.status_code == 200
    assert beranda.json()["pesan"] == "Sakura Tasks API jalan"
    assert tidak_ditemukan.status_code == 404
    request_id_pertama = beranda.headers["X-Request-ID"]
    request_id_kedua = tidak_ditemukan.headers["X-Request-ID"]
    assert re.fullmatch(r"[0-9a-f]{8}", request_id_pertama)
    assert re.fullmatch(r"[0-9a-f]{8}", request_id_kedua)
    assert request_id_pertama != request_id_kedua

    log_http = [
        record for record in caplog.records if record.name == "sakura.http"
    ]
    assert [(record.msg, record.args) for record in log_http] == [
        ("%s %s -> %s", ("GET", "/", 200)),
        ("%s %s -> %s", ("GET", "/v1/tasks/999", 404)),
    ]


def test_log_task_dibuat_tidak_ditemukan_hapus_dan_pemulihan(client, caplog):
    with caplog.at_level(logging.INFO, logger="sakura.tasks"):
        dibuat = client.post(
            "/v1/tasks",
            json={
                "project_id": 1,
                "title": "Task untuk log",
                "status": "todo",
                "priority": 2,
            },
        )
        tidak_ditemukan = client.get("/v1/tasks/999")
        dihapus = client.delete("/v1/tasks/1")
        dipulihkan = client.post("/v1/tasks/1/pulihkan")

    assert dibuat.status_code == 201
    assert dibuat.json()["title"] == "Task untuk log"
    assert tidak_ditemukan.status_code == 404
    assert tidak_ditemukan.json()["detail"]
    assert dihapus.status_code == 204
    assert dipulihkan.status_code == 200
    assert dipulihkan.json()["id"] == 1

    log_task = [
        record for record in caplog.records if record.name == "sakura.tasks"
    ]
    assert [
        (record.levelname, record.msg, record.args) for record in log_task
    ] == [
        (
            "INFO",
            "tugas dibuat id=%s project=%s",
            (dibuat.json()["id"], 1),
        ),
        ("WARNING", "tugas tidak ditemukan id=%s", (999,)),
        ("INFO", "tugas dipindah ke sampah id=%s", (1,)),
        ("INFO", "tugas dipulihkan id=%s", (1,)),
    ]


def test_log_impor_csv_sukses_dan_ditolak(client, caplog):
    csv_valid = (
        "project_id,title,status,priority,due_date\n"
        "1,Tugas untuk impor,todo,2,\n"
    )
    csv_invalid = (
        "project_id,title,status,priority,due_date\n"
        "1,Tugas valid,todo,2,\n"
        "1,Tugas invalid,bukan-status,2,\n"
    )

    with caplog.at_level(logging.INFO, logger="sakura.tasks"):
        berhasil = client.post(
            "/v1/tasks/impor",
            files={"file": ("valid.csv", csv_valid, "text/csv")},
        )
        ditolak = client.post(
            "/v1/tasks/impor",
            files={"file": ("invalid.csv", csv_invalid, "text/csv")},
        )

    assert berhasil.status_code == 200
    assert berhasil.json() == {"diimpor": 1}
    assert ditolak.status_code == 422
    assert ditolak.json()["detail"]["kesalahan"]

    log_task = [
        record for record in caplog.records if record.name == "sakura.tasks"
    ]
    assert [(record.levelname, record.msg) for record in log_task] == [
        ("INFO", "impor selesai jumlah=%s"),
        ("WARNING", "impor ditolak kesalahan=%s"),
    ]
    assert log_task[0].args == (1,)
    assert log_task[1].args[0][0]["baris"] == 3

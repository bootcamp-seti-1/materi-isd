import logging
from csv import DictReader
from io import StringIO


def test_offset_menghitung_jumlah_tugas_yang_dilewati(client):
    respons = client.get("/v1/tasks?limit=2&offset=2")

    assert respons.status_code == 200
    assert [task["id"] for task in respons.json()] == [3, 4]
    assert [
        task["id"]
        for task in client.get(
            "/v1/tasks?status=todo&priority=3&limit=100"
        ).json()
    ] == [5, 8]
    assert client.get("/v1/tasks?limit=101").status_code == 422
    assert client.get("/v1/tasks?offset=-1").status_code == 422


def test_tugas_sampah_disembunyikan_dan_bisa_dipulihkan(client):
    respons_hapus = client.delete("/v1/tasks/1")

    assert respons_hapus.status_code == 204
    assert client.get("/v1/tasks/1").status_code == 404
    assert 1 not in [task["id"] for task in client.get("/v1/tasks").json()]
    assert 1 not in [
        task["id"] for task in client.get("/v1/projects/1/tasks").json()
    ]
    assert client.get("/v1/projects/1/ringkasan").json() == {
        "project_id": 1,
        "todo": 1,
        "doing": 1,
        "done": 0,
    }

    statistik = client.get("/v1/statistik").json()
    assert statistik["status"] == {"todo": 5, "doing": 2, "done": 0}
    project = next(project for project in statistik["projects"] if project["id"] == 1)
    assert project["total"] == 2
    assert project["selesai"] == 0
    assert project["persen"] == 0
    assert "Desain halaman utama" not in client.get(
        "/v1/tasks/ekspor.csv"
    ).text
    assert [task["id"] for task in client.get("/v1/tasks/sampah").json()] == [1]

    respons_pulihkan = client.post("/v1/tasks/1/pulihkan")

    assert respons_pulihkan.status_code == 200
    assert client.get("/v1/tasks/1").status_code == 200
    assert client.get("/v1/tasks/sampah").json() == []


def test_riwayat_hanya_mencatat_perubahan_dan_tetap_ada_setelah_hapus(client):
    respons_buat = client.post(
        "/v1/tasks",
        json={
            "project_id": 1,
            "title": "Tugas uji riwayat",
            "status": "todo",
            "priority": 2,
        },
    )
    assert respons_buat.status_code == 201
    task_id = respons_buat.json()["id"]

    assert client.put(
        f"/v1/tasks/{task_id}",
        json={
            "project_id": 1,
            "title": "Tugas uji riwayat",
            "status": "todo",
            "priority": 2,
            "due_date": None,
        },
    ).status_code == 200
    respons_ubah = client.patch(
        f"/v1/tasks/{task_id}",
        json={"status": "doing", "title": "Tugas uji riwayat"},
    )
    assert respons_ubah.status_code == 200
    assert client.patch(
        f"/v1/tasks/{task_id}", json={"status": "doing"}
    ).status_code == 200

    aktivitas = client.get(f"/v1/tasks/{task_id}/activities").json()
    assert [item["action"] for item in aktivitas] == ["ubah", "buat"]
    assert aktivitas[0]["changes"] == {"status": ["todo", "doing"]}

    assert client.delete(f"/v1/tasks/{task_id}").status_code == 204
    aktivitas = client.get(f"/v1/tasks/{task_id}/activities").json()
    assert [item["action"] for item in aktivitas] == ["hapus", "ubah", "buat"]


def test_komentar_diurutkan_dari_terlama_dan_task_wajib_ada(client):
    for body in ("Komentar pertama", "Komentar kedua"):
        respons = client.post(
            "/v1/tasks/3/comments",
            json={"author": "Penguji", "body": body},
        )
        assert respons.status_code == 201

    komentar = client.get("/v1/tasks/3/comments")
    assert komentar.status_code == 200
    assert [item["body"] for item in komentar.json()] == [
        "Komentar pertama",
        "Komentar kedua",
    ]
    assert client.get("/v1/tasks/999/comments").status_code == 404
    assert client.post(
        "/v1/tasks/999/comments",
        json={"author": "Penguji", "body": "Tidak ada task"},
    ).status_code == 404


def test_id_label_tidak_valid_membiarkan_label_lama(client):
    respons_label = client.post(
        "/v1/labels",
        json={"name": "regresi", "color": "#123ABC"},
    )
    assert respons_label.status_code == 201
    label_id = respons_label.json()["id"]

    assert client.put(
        "/v1/tasks/2/labels", json={"label_ids": [label_id]}
    ).status_code == 200
    assert client.put(
        "/v1/tasks/2/labels", json={"label_ids": [label_id, label_id]}
    ).status_code == 200
    respons_invalid = client.put(
        "/v1/tasks/2/labels", json={"label_ids": [label_id, 999999]}
    )
    assert respons_invalid.status_code == 400
    assert [label["id"] for label in client.get("/v1/tasks/2/labels").json()] == [
        label_id
    ]


def test_persen_statistik_dibulatkan(client):
    respons = client.patch("/v1/tasks/2", json={"status": "done"})
    assert respons.status_code == 200

    statistik = client.get("/v1/statistik").json()
    project = next(project for project in statistik["projects"] if project["id"] == 1)
    assert project["total"] == 3
    assert project["selesai"] == 2
    assert project["persen"] == 67


def test_impor_csv_ditolak_seluruhnya_jika_satu_baris_salah(client):
    csv = (
        "project_id,title,status,priority,due_date\n"
        "1,Tugas valid,todo,2,2099-12-30\n"
        "2,ab,todo,1,\n"
    )
    respons = client.post(
        "/v1/tasks/impor",
        files={"file": ("tugas.csv", csv, "text/csv")},
    )

    assert respons.status_code == 422
    assert respons.json()["detail"]["kesalahan"] == [
        {"baris": 3, "pesan": "title terlalu pendek"}
    ]
    assert len(client.get("/v1/tasks?limit=100").json()) == 8
    assert all(
        task["title"] != "Tugas valid"
        for task in client.get("/v1/tasks?limit=100").json()
    )


def test_impor_ekspor_csv_valid_dan_mendukung_koma_di_judul(client):
    csv = (
        "project_id,title,status,priority,due_date\n"
        '1,"Foto kue, edisi khusus",todo,2,2099-12-30\n'
        "2,Tombol diskon,todo,1,\n"
    )
    respons = client.post(
        "/v1/tasks/impor",
        files={"file": ("tugas.csv", csv, "text/csv")},
    )

    assert respons.status_code == 200
    assert respons.json() == {"diimpor": 2}

    ekspor = client.get("/v1/tasks/ekspor.csv")
    assert ekspor.status_code == 200
    assert ekspor.headers["content-type"].startswith("text/csv")
    assert ekspor.headers["content-disposition"] == "attachment; filename=tugas.csv"
    rows = list(DictReader(StringIO(ekspor.text)))
    assert len(rows) == 10
    assert any(row["title"] == "Foto kue, edisi khusus" for row in rows)


def test_logging_task_import_dan_request_id(client, caplog):
    caplog.set_level(logging.INFO)

    respons_buat = client.post(
        "/v1/tasks",
        json={
            "project_id": 1,
            "title": "Tugas untuk log",
            "status": "todo",
            "priority": 2,
        },
    )
    task_id = respons_buat.json()["id"]
    respons_tidak_ada = client.get("/v1/tasks/999")
    respons_hapus = client.delete("/v1/tasks/8")
    respons_pulihkan = client.post("/v1/tasks/8/pulihkan")
    respons_impor = client.post(
        "/v1/tasks/impor",
        files={
            "file": (
                "tugas.csv",
                "project_id,title,status,priority,due_date\n"
                "1,Tugas log,todo,2,2099-12-30\n",
                "text/csv",
            )
        },
    )
    respons_impor_ditolak = client.post(
        "/v1/tasks/impor",
        files={
            "file": (
                "tugas.csv",
                "project_id,title,status,priority,due_date\n"
                "1,ab,todo,2,\n",
                "text/csv",
            )
        },
    )

    assert respons_buat.status_code == 201
    assert respons_tidak_ada.status_code == 404
    assert respons_hapus.status_code == 204
    assert respons_pulihkan.status_code == 200
    assert respons_impor.status_code == 200
    assert respons_impor_ditolak.status_code == 422

    responses = [
        respons_buat,
        respons_tidak_ada,
        respons_hapus,
        respons_pulihkan,
        respons_impor,
        respons_impor_ditolak,
    ]
    request_ids = [response.headers["X-Request-ID"] for response in responses]
    assert all(len(request_id) == 8 for request_id in request_ids)
    assert len(set(request_ids)) == len(request_ids)

    task_logs = [
        record.getMessage()
        for record in caplog.records
        if record.name == "sakura.tasks"
    ]
    assert "tugas dibuat id=%s project=%s" % (
        task_id,
        1,
    ) in task_logs
    assert "tugas tidak ditemukan id=999" in task_logs
    assert "tugas dipindah ke sampah id=8" in task_logs
    assert "tugas dipulihkan id=8" in task_logs
    assert "impor selesai jumlah=1" in task_logs
    assert any(message.startswith("impor ditolak kesalahan=") for message in task_logs)

    http_logs = [
        record.getMessage()
        for record in caplog.records
        if record.name == "sakura.http"
    ]
    assert http_logs == [
        "POST /v1/tasks -> 201",
        "GET /v1/tasks/999 -> 404",
        "DELETE /v1/tasks/8 -> 204",
        "POST /v1/tasks/8/pulihkan -> 200",
        "POST /v1/tasks/impor -> 200",
        "POST /v1/tasks/impor -> 422",
    ]

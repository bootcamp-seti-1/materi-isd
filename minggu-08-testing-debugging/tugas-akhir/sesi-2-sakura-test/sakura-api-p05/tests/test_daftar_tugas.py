def test_limit_dan_offset(client):
    # daftar awal: 8 tugas urut id
    respons = client.get("/v1/tasks?limit=100")
    assert respons.status_code == 200
    assert [t["id"] for t in respons.json()] == [1, 2, 3, 4, 5, 6, 7, 8]

    # limit membatasi jumlah
    assert [t["id"] for t in client.get("/v1/tasks?limit=3").json()] == [1, 2, 3]

    # offset = jumlah tugas yang dilewati
    assert [t["id"] for t in client.get("/v1/tasks?limit=3&offset=2").json()] == [3, 4, 5]
    assert [t["id"] for t in client.get("/v1/tasks?limit=100&offset=6").json()] == [7, 8]

    # offset tanpa limit memakai limit bawaan (10)
    assert [t["id"] for t in client.get("/v1/tasks?offset=4").json()] == [5, 6, 7, 8]

    # offset melewati jumlah data -> daftar kosong
    assert client.get("/v1/tasks?limit=10&offset=100").json() == []


def test_limit_dan_offset_di_luar_batas_ditolak(client):
    assert client.get("/v1/tasks?limit=0").status_code == 422
    assert client.get("/v1/tasks?limit=101").status_code == 422
    assert client.get("/v1/tasks?offset=-1").status_code == 422


def test_filter_status_priority_dan_gabungan(client):
    assert [t["id"] for t in client.get("/v1/tasks?status=done&limit=100").json()] == [1]
    assert [t["id"] for t in client.get("/v1/tasks?status=doing&limit=100").json()] == [2, 6]
    assert [t["id"] for t in client.get("/v1/tasks?status=todo&limit=100").json()] == [3, 4, 5, 7, 8]

    assert [t["id"] for t in client.get("/v1/tasks?priority=1&limit=100").json()] == [1, 2, 4]
    assert [t["id"] for t in client.get("/v1/tasks?priority=3&limit=100").json()] == [5, 8]

    assert [t["id"] for t in client.get("/v1/tasks?status=todo&priority=3&limit=100").json()] == [5, 8]
    assert [t["id"] for t in client.get("/v1/tasks?status=todo&priority=3&limit=1&offset=1").json()] == [8]
    assert client.get("/v1/tasks?status=done&priority=3&limit=100").json() == []

    assert client.get("/v1/tasks?status=selesai").status_code == 422
    assert client.get("/v1/tasks?priority=0").status_code == 422
    assert client.get("/v1/tasks?priority=4").status_code == 422


def test_bentuk_objek_tugas_dan_detail_tidak_ada(client):
    respons = client.get("/v1/tasks/1")

    assert respons.status_code == 200
    body = respons.json()
    assert body["id"] == 1
    assert body["project_id"] == 1
    assert body["title"] == "Desain halaman utama"
    assert body["status"] == "done"
    assert body["priority"] == 1
    assert body["due_date"] == "2026-11-20"
    assert set(body.keys()) == {
        "id",
        "project_id",
        "title",
        "status",
        "priority",
        "due_date",
        "created_at",
    }

    assert client.get("/v1/tasks/999").status_code == 404

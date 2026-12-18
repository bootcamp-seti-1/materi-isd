def test_komentar_awal_kosong_lalu_tambah(client):
    respons = client.get("/v1/tasks/4/comments")
    assert respons.status_code == 200
    assert respons.json() == []

    respons = client.post(
        "/v1/tasks/4/comments",
        json={"author": "Raka", "body": "Pembulatan ke ratusan terdekat?"},
    )
    assert respons.status_code == 201
    body = respons.json()
    assert isinstance(body["id"], int)
    assert body["task_id"] == 4
    assert body["author"] == "Raka"
    assert body["body"] == "Pembulatan ke ratusan terdekat?"
    assert body["created_at"]

    daftar = client.get("/v1/tasks/4/comments").json()
    assert daftar == [body]


def test_komentar_urut_terlama_di_atas(client):
    for penulis in ("Raka", "Dina", "Sari"):
        respons = client.post(
            "/v1/tasks/4/comments",
            json={"author": penulis, "body": f"Pesan dari {penulis}"},
        )
        assert respons.status_code == 201

    daftar = client.get("/v1/tasks/4/comments").json()
    assert [k["author"] for k in daftar] == ["Raka", "Dina", "Sari"]
    assert [k["id"] for k in daftar] == sorted(k["id"] for k in daftar)

    client.post("/v1/tasks/4/comments", json={"author": "Bayu", "body": "Terakhir"})
    daftar = client.get("/v1/tasks/4/comments").json()
    assert daftar[0]["author"] == "Raka"
    assert daftar[-1]["author"] == "Bayu"


def test_komentar_isolasi_dan_tugas_tidak_ada_atau_terhapus(client):
    client.post("/v1/tasks/4/comments", json={"author": "A", "body": "Untuk 4"})
    assert client.get("/v1/tasks/5/comments").json() == []

    client.post("/v1/tasks/5/comments", json={"author": "B", "body": "Untuk 5"})
    assert [k["body"] for k in client.get("/v1/tasks/4/comments").json()] == ["Untuk 4"]
    assert [k["body"] for k in client.get("/v1/tasks/5/comments").json()] == ["Untuk 5"]

    assert client.get("/v1/tasks/999/comments").status_code == 404
    assert (
        client.post("/v1/tasks/999/comments", json={"author": "A", "body": "Halo"}).status_code
        == 404
    )

    client.delete("/v1/tasks/4")
    assert client.get("/v1/tasks/4/comments").status_code == 404
    assert (
        client.post("/v1/tasks/4/comments", json={"author": "A", "body": "Halo"}).status_code
        == 404
    )


def test_komentar_tidak_valid_ditolak(client):
    kasus = [
        {"author": "   ", "body": "Halo"},
        {"author": "A", "body": "   "},
        {"author": "", "body": "Halo"},
        {"author": "A", "body": ""},
        {"body": "Halo"},
        {"author": "A"},
        {"author": "A", "body": "Halo", "extra": 1},
        {"author": "x" * 51, "body": "Halo"},
        {"author": "A", "body": "x" * 501},
    ]
    for payload in kasus:
        respons = client.post("/v1/tasks/4/comments", json=payload)
        assert respons.status_code == 422, payload

    assert client.get("/v1/tasks/4/comments").json() == []

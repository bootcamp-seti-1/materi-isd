def test_daftar_tugas_awal_mengembalikan_delapan_tugas(client):
    respons = client.get("/v1/tasks", params={"limit": 100})

    assert respons.status_code == 200
    data = respons.json()
    assert [t["id"] for t in data] == list(range(1, 9))
    assert data[0]["title"] == "Desain halaman utama"
    assert data[1]["title"] == "Halaman daftar kue"


def test_filter_status_dan_priority(client):
    status_harapan = {
        "todo": [3, 4, 5, 7, 8],
        "doing": [2, 6],
        "done": [1],
    }
    for status, harapan in status_harapan.items():
        respons = client.get("/v1/tasks", params={"status": status, "limit": 100})
        assert respons.status_code == 200
        assert [t["id"] for t in respons.json()] == harapan

    priority_harapan = {
        1: [1, 2, 4],
        2: [3, 6, 7],
        3: [5, 8],
    }
    for priority, harapan in priority_harapan.items():
        respons = client.get(
            "/v1/tasks", params={"priority": priority, "limit": 100}
        )
        assert respons.status_code == 200
        assert [t["id"] for t in respons.json()] == harapan


def test_filter_status_dan_priority_bersamaan(client):
    respons = client.get(
        "/v1/tasks",
        params={"status": "todo", "priority": 3, "limit": 100},
    )
    assert respons.status_code == 200
    assert [t["id"] for t in respons.json()] == [5, 8]

    respons = client.get(
        "/v1/tasks",
        params={"status": "doing", "priority": 2, "limit": 100},
    )
    assert respons.status_code == 200
    assert [t["id"] for t in respons.json()] == [6]


def test_limit_membatasi_jumlah_tugas(client):
    for limit, harapan in [(1, [1]), (2, [1, 2]), (100, list(range(1, 9)))]:
        respons = client.get("/v1/tasks", params={"limit": limit})
        assert respons.status_code == 200
        assert [t["id"] for t in respons.json()] == harapan


def test_offset_melewati_sejumlah_tugas(client):
    kasus = [
        (0, 2, [1, 2]),
        (2, 2, [3, 4]),
        (6, 2, [7, 8]),
        (100, 2, []),
        (1, 3, [2, 3, 4]),
    ]
    for offset, limit, harapan in kasus:
        respons = client.get(
            "/v1/tasks", params={"limit": limit, "offset": offset}
        )
        assert respons.status_code == 200
        assert [t["id"] for t in respons.json()] == harapan


def test_offset_dihitung_setelah_filter(client):
    respons = client.get(
        "/v1/tasks",
        params={"status": "todo", "limit": 2, "offset": 1},
    )
    assert respons.status_code == 200
    assert [t["id"] for t in respons.json()] == [4, 5]

    respons = client.get(
        "/v1/tasks",
        params={"priority": 3, "limit": 1, "offset": 1},
    )
    assert respons.status_code == 200
    assert [t["id"] for t in respons.json()] == [8]


def test_parameter_daftar_tidak_valid_ditolak_422(client):
    kasus = [
        {"limit": 0},
        {"limit": 101},
        {"limit": -1},
        {"offset": -1},
        {"status": "selesai"},
        {"priority": 0},
        {"priority": 4},
    ]
    for params in kasus:
        respons = client.get("/v1/tasks", params=params)
        assert respons.status_code == 422, params


def test_detail_tugas_dan_tugas_tidak_ditemukan(client):
    respons = client.get("/v1/tasks/1")
    assert respons.status_code == 200
    data = respons.json()
    assert data["id"] == 1
    assert data["project_id"] == 1
    assert data["title"] == "Desain halaman utama"
    assert data["status"] == "done"
    assert data["priority"] == 1
    assert data["due_date"] == "2026-11-20"

    respons = client.get("/v1/tasks/999")
    assert respons.status_code == 404
    assert "999" in respons.json()["detail"]


def test_hapus_memindahkan_ke_sampah_dan_pulihkan(client):
    respons = client.delete("/v1/tasks/5")
    assert respons.status_code == 204
    assert respons.content == b""

    daftar = client.get("/v1/tasks", params={"limit": 100})
    assert daftar.status_code == 200
    assert 5 not in [t["id"] for t in daftar.json()]
    assert len(daftar.json()) == 7

    detail = client.get("/v1/tasks/5")
    assert detail.status_code == 404

    sampah = client.get("/v1/tasks/sampah")
    assert sampah.status_code == 200
    assert [t["id"] for t in sampah.json()] == [5]

    pulih = client.post("/v1/tasks/5/pulihkan")
    assert pulih.status_code == 200
    assert pulih.json()["id"] == 5

    assert client.get("/v1/tasks/5").status_code == 200
    assert client.get("/v1/tasks/sampah").json() == []
    daftar_lagi = client.get("/v1/tasks", params={"limit": 100})
    assert [t["id"] for t in daftar_lagi.json()] == list(range(1, 9))


def test_hapus_dan_pulihkan_tugas_tidak_ada_404(client):
    assert client.get("/v1/tasks/sampah").json() == []
    assert client.delete("/v1/tasks/999").status_code == 404
    assert client.post("/v1/tasks/999/pulihkan").status_code == 404
    assert client.post("/v1/tasks/1/pulihkan").status_code == 404

    assert client.delete("/v1/tasks/5").status_code == 204
    assert client.delete("/v1/tasks/5").status_code == 404

    assert client.get("/v1/tasks/1").status_code == 200
    assert client.get("/v1/tasks/5").status_code == 404


def test_tugas_di_sampah_tidak_bisa_diubah_atau_dihapus_lagi(client):
    assert client.delete("/v1/tasks/3").status_code == 204

    patch = client.patch("/v1/tasks/3", json={"title": "Form baru"})
    assert patch.status_code == 404

    put = client.put(
        "/v1/tasks/3",
        json={
            "project_id": 1,
            "title": "Form baru",
            "status": "todo",
            "priority": 2,
            "due_date": None,
        },
    )
    assert put.status_code == 404
    assert client.delete("/v1/tasks/3").status_code == 404
    assert client.get("/v1/tasks/3").status_code == 404

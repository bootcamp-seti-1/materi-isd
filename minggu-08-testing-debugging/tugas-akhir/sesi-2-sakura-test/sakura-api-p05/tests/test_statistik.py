def test_statistik_data_awal(client):
    respons = client.get("/v1/statistik")
    assert respons.status_code == 200
    data = respons.json()

    assert data["status"] == {"todo": 5, "doing": 2, "done": 1}

    proyek = {p["id"]: p for p in data["projects"]}
    assert set(proyek.keys()) == {1, 2, 3}
    assert proyek[1]["name"] == "Website Toko Kue"
    assert proyek[1]["total"] == 3
    assert proyek[1]["selesai"] == 1
    assert proyek[1]["persen"] == 33
    assert proyek[2]["total"] == 3
    assert proyek[2]["selesai"] == 0
    assert proyek[2]["persen"] == 0
    assert proyek[3]["total"] == 2
    assert proyek[3]["persen"] == 0

    ids_terlambat = [t["id"] for t in data["terlambat"]]
    assert 2 in ids_terlambat and 4 in ids_terlambat and 6 in ids_terlambat
    # tugas selesai dan tanpa tenggat tidak masuk daftar terlambat
    assert 1 not in ids_terlambat
    assert 3 not in ids_terlambat and 5 not in ids_terlambat
    # urut dari tenggat paling lama
    due = [t["due_date"] for t in data["terlambat"]]
    assert due == sorted(due)
    assert set(data["terlambat"][0].keys()) == {"id", "project_id", "title", "due_date"}


def test_persen_dibulatkan_bukan_dipotong(client):
    # tugas 2 selesai -> proyek 1: 2 dari 3 = 66.67% -> 67
    assert client.patch("/v1/tasks/2", json={"status": "done"}).status_code == 200
    data = client.get("/v1/statistik").json()
    proyek1 = next(p for p in data["projects"] if p["id"] == 1)
    assert proyek1["total"] == 3
    assert proyek1["selesai"] == 2
    assert proyek1["persen"] == 67

    assert data["status"] == {"todo": 5, "doing": 1, "done": 2}
    assert 2 not in [t["id"] for t in data["terlambat"]]

    # proyek 2: tandai 1 dari 3 selesai -> 33; lalu 2 dari 3 -> 67
    client.patch("/v1/tasks/4", json={"status": "done"})
    data = client.get("/v1/statistik").json()
    proyek2 = next(p for p in data["projects"] if p["id"] == 2)
    assert proyek2["selesai"] == 1
    assert proyek2["total"] == 3
    assert proyek2["persen"] == 33

    client.patch("/v1/tasks/8", json={"status": "done"})
    data = client.get("/v1/statistik").json()
    proyek2 = next(p for p in data["projects"] if p["id"] == 2)
    assert proyek2["selesai"] == 2
    assert proyek2["persen"] == 67


def test_statistik_tidak_menghitung_tugas_terhapus(client):
    client.delete("/v1/tasks/1")  # done di proyek 1
    client.delete("/v1/tasks/5")  # todo di proyek 2
    client.delete("/v1/tasks/4")  # terlambat di proyek 2

    data = client.get("/v1/statistik").json()
    assert data["status"] == {"todo": 3, "doing": 2, "done": 0}
    proyek1 = next(p for p in data["projects"] if p["id"] == 1)
    assert proyek1["total"] == 2
    assert proyek1["selesai"] == 0
    assert proyek1["persen"] == 0
    proyek2 = next(p for p in data["projects"] if p["id"] == 2)
    assert proyek2["total"] == 1

    ids = [t["id"] for t in data["terlambat"]]
    assert 4 not in ids
    assert 2 in ids and 6 in ids

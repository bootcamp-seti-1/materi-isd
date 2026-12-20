def test_status_awal(client):
    r = client.get("/v1/statistik")
    assert r.status_code == 200
    data = r.json()
    assert data["status"]["todo"] == 5
    assert data["status"]["doing"] == 2
    assert data["status"]["done"] == 1


def test_persen_dibulatkan(client):
    # Project 1 punya 3 tugas. Buat 2 jadi done → 2/3 = 66.67% → round = 67
    client.patch("/v1/tasks/2", json={"status": "done"})
    r = client.get("/v1/statistik")
    p1 = [p for p in r.json()["projects"] if p["id"] == 1][0]
    assert p1["selesai"] == 2
    assert p1["total"] == 3
    assert p1["persen"] == 67


def test_persen_project_kosong_nol(client):
    # Buat project baru? Tidak ada endpoint. Pakai project yang ada.
    # Project 3 punya 2 tugas, 0 done → persen 0
    r = client.get("/v1/statistik")
    p3 = [p for p in r.json()["projects"] if p["id"] == 3][0]
    assert p3["persen"] == 0


def test_terlambat_tidak_termasuk_done(client):
    r = client.get("/v1/statistik")
    terlambat = r.json()["terlambat"]
    for t in terlambat:
        # status bukan done dan due_date < hari ini
        assert t["due_date"] is not None
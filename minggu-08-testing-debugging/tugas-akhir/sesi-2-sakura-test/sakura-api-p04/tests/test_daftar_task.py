def test_daftar_task_default_delapan(client):
    r = client.get("/v1/tasks?limit=100")
    assert r.status_code == 200
    assert len(r.json()) == 8


def test_limit_dan_offset_benar(client):
    # offset=1 artinya lewati tugas id=1 → tugas pertama = id=2
    r = client.get("/v1/tasks?limit=100&offset=1")
    assert r.status_code == 200
    tasks = r.json()
    assert len(tasks) == 7
    assert tasks[0]["id"] == 2

    # offset=3 → mulai dari id=4
    r = client.get("/v1/tasks?limit=100&offset=3")
    assert r.json()[0]["id"] == 4


def test_filter_status(client):
    r = client.get("/v1/tasks?limit=100&status=done")
    assert r.status_code == 200
    assert all(t["status"] == "done" for t in r.json())


def test_filter_priority(client):
    r = client.get("/v1/tasks?limit=100&priority=1")
    assert r.status_code == 200
    assert all(t["priority"] == 1 for t in r.json())


def test_limit_di_luar_rentang_ditolak(client):
    assert client.get("/v1/tasks?limit=0").status_code == 422
    assert client.get("/v1/tasks?limit=101").status_code == 422
    assert client.get("/v1/tasks?offset=-1").status_code == 422
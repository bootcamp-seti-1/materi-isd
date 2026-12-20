def test_komentar_terlama_di_atas(client):
    r1 = client.post("/v1/tasks/1/comments", json={"author": "A", "body": "pertama"})
    r2 = client.post("/v1/tasks/1/comments", json={"author": "B", "body": "kedua"})
    assert r1.status_code == 201 and r2.status_code == 201

    r = client.get("/v1/tasks/1/comments")
    assert r.status_code == 200
    komentar = r.json()
    assert len(komentar) == 2
    assert komentar[0]["body"] == "pertama"
    assert komentar[1]["body"] == "kedua"


def test_komentar_task_tidak_ada_404(client):
    r = client.post("/v1/tasks/999/comments", json={"author": "A", "body": "x"})
    assert r.status_code == 404


def test_komentar_task_dihapus_404(client):
    client.delete("/v1/tasks/1")
    assert client.post("/v1/tasks/1/comments", json={"author": "A", "body": "x"}).status_code == 404
    assert client.get("/v1/tasks/1/comments").status_code == 404


def test_validasi_komentar_kosong(client):
    r = client.post("/v1/tasks/1/comments", json={"author": "", "body": "x"})
    assert r.status_code == 422
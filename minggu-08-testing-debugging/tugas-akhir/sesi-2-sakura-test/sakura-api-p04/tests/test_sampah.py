def test_soft_delete_hilang_dari_daftar(client):
    r = client.delete("/v1/tasks/1")
    assert r.status_code == 204

    daftar = client.get("/v1/tasks?limit=100").json()
    assert all(t["id"] != 1 for t in daftar)


def test_soft_delete_detail_404(client):
    client.delete("/v1/tasks/1")
    assert client.get("/v1/tasks/1").status_code == 404


def test_soft_delete_tidak_dihitung_di_ringkasan(client):
    # Project 1 punya 3 tugas; hapus satu → tersisa 2
    client.delete("/v1/tasks/1")
    r = client.get("/v1/projects/1/ringkasan")
    assert r.status_code == 200
    data = r.json()
    # project 1 seed: id 1 (done), 2 (doing), 3 (todo)
    # Setelah id 1 dihapus: done=0, doing=1, todo=1
    assert data["done"] == 0
    assert data["doing"] == 1
    assert data["todo"] == 1


def test_soft_delete_tidak_muncul_di_statistik(client):
    client.delete("/v1/tasks/1")
    r = client.get("/v1/statistik")
    assert r.status_code == 200
    # total di statistik berkurang
    total = sum(p["total"] for p in r.json()["projects"])
    assert total == 7


def test_soft_delete_tidak_muncul_di_ekspor(client):
    client.delete("/v1/tasks/1")
    r = client.get("/v1/tasks/ekspor.csv")
    assert r.status_code == 200
    # id=1 ada di header export? Tidak, header hanya nama kolom.
    # Cek baris: jumlah baris data = 7 (8 - 1) + 1 header = 8
    baris = r.text.strip().splitlines()
    assert len(baris) == 8
    assert not any(b.startswith("1,") for b in baris[1:])


def test_task_milik_project_tanpa_sampah(client):
    client.delete("/v1/tasks/1")
    r = client.get("/v1/projects/1/tasks")
    ids = [t["id"] for t in r.json()]
    assert 1 not in ids


def test_pulihkan_kembalikan_task(client):
    client.delete("/v1/tasks/1")
    r = client.post("/v1/tasks/1/pulihkan")
    assert r.status_code == 200
    assert r.json()["id"] == 1
    # kembali terlihat di daftar
    daftar = client.get("/v1/tasks?limit=100").json()
    assert any(t["id"] == 1 for t in daftar)


def test_pulihkan_task_aktif_404(client):
    r = client.post("/v1/tasks/1/pulihkan")
    assert r.status_code == 404


def test_hapus_dua_kali_404(client):
    assert client.delete("/v1/tasks/1").status_code == 204
    assert client.delete("/v1/tasks/1").status_code == 404
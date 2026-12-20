def test_soft_delete_detail_sampah_pemulihan_dan_ringkasan(client):
    hapus = client.delete("/v1/tasks/1")
    detail = client.get("/v1/tasks/1")
    daftar_sampah = client.get("/v1/tasks/sampah")
    daftar_project = client.get("/v1/projects/1/tasks")
    ringkasan = client.get("/v1/projects/1/ringkasan")
    ekspor = client.get("/v1/tasks/ekspor.csv")

    assert hapus.status_code == 204
    assert detail.status_code == 404
    assert daftar_sampah.status_code == 200
    assert [task["id"] for task in daftar_sampah.json()] == [1]
    assert daftar_project.status_code == 200
    assert all(task["id"] != 1 for task in daftar_project.json())
    assert ringkasan.status_code == 200
    assert ringkasan.json() == {"project_id": 1, "todo": 1, "doing": 1, "done": 0}
    assert ekspor.status_code == 200
    assert "1,1,Desain halaman utama" not in ekspor.text

    pulih = client.post("/v1/tasks/1/pulihkan")
    detail_pulih = client.get("/v1/tasks/1")

    assert pulih.status_code == 200
    assert pulih.json()["id"] == 1
    assert detail_pulih.status_code == 200


def test_aktivitas_buat_ubah_hapus_dan_tidak_ubah_pada_patch(client):
    buat = client.post("/v1/tasks", json={
        "project_id": 1,
        "title": "Tugas aktivitas",
        "status": "todo",
        "priority": 2,
    })
    assert buat.status_code == 201
    task_id = buat.json()["id"]

    patch_sama = client.patch(f"/v1/tasks/{task_id}", json={"title": "Tugas aktivitas"})
    aktivitas_sama = client.get(f"/v1/tasks/{task_id}/activities")
    assert patch_sama.status_code == 200
    assert len(aktivitas_sama.json()) == 1
    assert aktivitas_sama.json()[0]["action"] == "buat"

    patch = client.patch(f"/v1/tasks/{task_id}", json={"title": "Tugas berubah", "priority": 1})
    aktivitas = client.get(f"/v1/tasks/{task_id}/activities")
    assert patch.status_code == 200
    assert aktivitas.status_code == 200
    ubah = [item for item in aktivitas.json() if item["action"] == "ubah"]
    assert len(ubah) == 1
    assert ubah[0]["changes"] == {
        "title": ["Tugas aktivitas", "Tugas berubah"],
        "priority": [2, 1],
    }

    hapus = client.delete(f"/v1/tasks/{task_id}")
    aktivitas_hapus = client.get(f"/v1/tasks/{task_id}/activities")
    assert hapus.status_code == 204
    assert aktivitas_hapus.status_code == 200
    assert any(item["action"] == "hapus" for item in aktivitas_hapus.json())


def test_put_hanya_mencatat_field_yang_berubah(client):
    put = client.put("/v1/tasks/3", json={
        "project_id": 1,
        "title": "Nama baru",
        "status": "todo",
        "priority": 2,
        "due_date": None,
    })
    aktivitas = client.get("/v1/tasks/3/activities")

    assert put.status_code == 200
    assert aktivitas.status_code == 200
    ubah = [item for item in aktivitas.json() if item["action"] == "ubah"]
    assert len(ubah) == 1
    assert ubah[0]["changes"] == {"title": ["Form pemesanan", "Nama baru"]}


def test_komentar_post_detail_tidak_ada_dan_urutan(client):
    pertama = client.post("/v1/tasks/1/comments", json={"author": "Ani", "body": "Pertama"})
    kedua = client.post("/v1/tasks/1/comments", json={"author": "Budi", "body": "Kedua"})

    assert pertama.status_code == 201
    assert kedua.status_code == 201
    daftar = client.get("/v1/tasks/1/comments")
    assert daftar.status_code == 200
    assert [komentar["body"] for komentar in daftar.json()] == ["Pertama", "Kedua"]

    tidak_ada = client.post("/v1/tasks/999/comments", json={"author": "Ani", "body": "Halo"})
    assert tidak_ada.status_code == 404

    hapus = client.delete("/v1/tasks/1")
    di_sampah = client.post("/v1/tasks/1/comments", json={"author": "Ani", "body": "Halo"})
    daftar_sampah = client.get("/v1/tasks/1/comments")
    assert hapus.status_code == 204
    assert di_sampah.status_code == 404
    assert daftar_sampah.status_code == 404


def test_validasi_komentar_field_asing_tipe_salah_dan_isi_kosong(client):
    asing = client.post("/v1/tasks/1/comments", json={
        "author": "Ani",
        "body": "Halo",
        "admin": True,
    })
    tipe = client.post("/v1/tasks/1/comments", json={"author": 123, "body": "Halo"})
    kosong = client.post("/v1/tasks/1/comments", json={"author": " ", "body": ""})
    sesudah = client.get("/v1/tasks/1/comments")

    assert asing.status_code == 422
    assert asing.json()["detail"]
    assert tipe.status_code == 422
    assert tipe.json()["detail"]
    assert kosong.status_code == 422
    assert kosong.json()["errors"]
    assert sesudah.status_code == 200
    assert sesudah.json() == []

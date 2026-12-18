def _aktivitas(client, task_id):
    respons = client.get(f"/v1/tasks/{task_id}/activities")
    assert respons.status_code == 200
    return respons.json()


def test_buat_tugas_mencatat_riwayat_buat(client):
    assert _aktivitas(client, 3) == []

    respons = client.post(
        "/v1/tasks",
        json={"project_id": 1, "title": "Tugas baru", "priority": 2},
    )
    assert respons.status_code == 201
    task_id = respons.json()["id"]

    riwayat = _aktivitas(client, task_id)
    assert len(riwayat) == 1
    assert riwayat[0]["action"] == "buat"
    assert riwayat[0]["changes"] == {}
    assert "created_at" in riwayat[0]


def test_patch_mencatat_kolom_yang_berubah_saja_dan_terurut(client):
    # status berubah -> dicatat
    assert client.patch("/v1/tasks/3", json={"status": "doing"}).status_code == 200
    riwayat = _aktivitas(client, 3)
    assert len(riwayat) == 1
    assert riwayat[0]["action"] == "ubah"
    assert riwayat[0]["changes"] == {"status": ["todo", "doing"]}

    # nilai sama -> tidak ada catatan baru
    assert client.patch("/v1/tasks/3", json={"status": "doing"}).status_code == 200
    assert len(_aktivitas(client, 3)) == 1

    # beberapa kolom, hanya priority yang benar-benar berubah
    assert (
        client.patch(
            "/v1/tasks/3", json={"priority": 3, "title": "Judul baru"}
        ).status_code
        == 200
    )
    riwayat = _aktivitas(client, 3)
    assert len(riwayat) == 2
    assert riwayat[0]["changes"] == {
        "priority": [2, 3],
        "title": ["Form pemesanan", "Judul baru"],
    }
    assert riwayat[1]["changes"] == {"status": ["todo", "doing"]}
    assert riwayat[0]["id"] > riwayat[1]["id"]

    # judul sama -> tidak ada catatan baru
    assert client.patch("/v1/tasks/3", json={"title": "Judul baru"}).status_code == 200
    assert len(_aktivitas(client, 3)) == 2


def test_patch_due_date_dari_dan_ke_kosong(client):
    assert client.patch("/v1/tasks/3", json={"due_date": "2099-01-01"}).status_code == 200
    riwayat = _aktivitas(client, 3)
    assert len(riwayat) == 1
    assert riwayat[0]["changes"] == {"due_date": [None, "2099-01-01"]}

    assert client.patch("/v1/tasks/3", json={"due_date": None}).status_code == 200
    riwayat = _aktivitas(client, 3)
    assert len(riwayat) == 2
    assert riwayat[0]["changes"] == {"due_date": ["2099-01-01", None]}


def test_put_mencatat_hanya_kolom_yang_berubah(client):
    payload = {
        "project_id": 1,
        "title": "Form pemesanan",
        "status": "todo",
        "priority": 2,
        "due_date": None,
    }
    assert client.put("/v1/tasks/3", json=payload).status_code == 200
    assert _aktivitas(client, 3) == []

    payload["title"] = "Judul diubah"
    assert client.put("/v1/tasks/3", json=payload).status_code == 200
    riwayat = _aktivitas(client, 3)
    assert len(riwayat) == 1
    assert riwayat[0]["action"] == "ubah"
    assert riwayat[0]["changes"] == {"title": ["Form pemesanan", "Judul diubah"]}


def test_permintaan_ditolak_tidak_mencatat_riwayat(client):
    assert client.patch("/v1/tasks/3", json={"priority": 9}).status_code == 422
    assert client.patch("/v1/tasks/3", json={"title": None}).status_code == 422
    assert client.patch("/v1/tasks/999", json={"status": "doing"}).status_code == 404

    assert _aktivitas(client, 3) == []


def test_hapus_tugas_mencatat_riwayat_hapus(client):
    assert client.delete("/v1/tasks/5").status_code == 204
    riwayat = _aktivitas(client, 5)
    assert len(riwayat) == 1
    assert riwayat[0]["action"] == "hapus"
    assert riwayat[0]["changes"] == {}

    # hapus kedua kali ditolak dan tidak menambah riwayat
    assert client.delete("/v1/tasks/5").status_code == 404
    riwayat = _aktivitas(client, 5)
    assert len(riwayat) == 1


def test_riwayat_lengkap_buat_ubah_hapus_terurut_terbaru_di_atas(client):
    task_id = client.post(
        "/v1/tasks", json={"project_id": 2, "title": "Tugas riwayat"}
    ).json()["id"]
    client.patch(f"/v1/tasks/{task_id}", json={"status": "doing"})
    client.delete(f"/v1/tasks/{task_id}")

    riwayat = _aktivitas(client, task_id)
    assert [a["action"] for a in riwayat] == ["hapus", "ubah", "buat"]
    assert riwayat[0]["changes"] == {}
    assert riwayat[1]["changes"] == {"status": ["todo", "doing"]}
    assert riwayat[2]["changes"] == {}
    assert riwayat[0]["id"] > riwayat[1]["id"] > riwayat[2]["id"]

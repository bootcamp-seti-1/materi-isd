import csv
import io


def test_daftar_task_offset_menghitung_jumlah_dilewati(client):
    respons = client.get("/v1/tasks?limit=3&offset=2")

    assert respons.status_code == 200
    assert [task["id"] for task in respons.json()] == [3, 4, 5]


def test_hapus_dan_ringkasan_menyembunyikan_tugas_dari_sampah(client):
    hapus = client.delete("/v1/tasks/5")
    assert hapus.status_code == 204

    assert client.get("/v1/tasks").json()
    assert all(task["id"] != 5 for task in client.get("/v1/tasks?limit=100").json())
    assert client.get("/v1/tasks/5").status_code == 404
    assert [task["id"] for task in client.get("/v1/projects/2/tasks").json()] == [4, 8]

    ringkasan = client.get("/v1/projects/2/ringkasan")
    assert ringkasan.status_code == 200
    assert ringkasan.json()["todo"] == 2


def test_sampah_pulihkan_dan_riwayat_hapus(client):
    assert client.delete("/v1/tasks/5").status_code == 204

    sampah = client.get("/v1/tasks/sampah")
    assert sampah.status_code == 200
    assert [task["id"] for task in sampah.json()] == [5]

    riwayat = client.get("/v1/tasks/5/activities")
    assert riwayat.status_code == 200
    assert riwayat.json()[0]["action"] == "hapus"

    pulihkan = client.post("/v1/tasks/5/pulihkan")
    assert pulihkan.status_code == 200
    assert pulihkan.json()["id"] == 5
    assert client.get("/v1/tasks/5").status_code == 200


def test_patch_hanya_mencatat_field_yang_berubah(client):
    respons = client.patch("/v1/tasks/1", json={"status": "done"})
    assert respons.status_code == 200

    riwayat = client.get("/v1/tasks/1/activities").json()
    assert riwayat == []

    respons = client.patch("/v1/tasks/1", json={"status": "todo"})
    assert respons.status_code == 200
    riwayat = client.get("/v1/tasks/1/activities").json()
    assert riwayat[0]["changes"] == {"status": ["done", "todo"]}


def test_komentar_urutan_terlama_dan_tugas_harus_ada(client):
    satu = client.post(
        "/v1/tasks/4/comments",
        json={"author": "Raka", "body": "Pertama"},
    )
    dua = client.post(
        "/v1/tasks/4/comments",
        json={"author": "Raka", "body": "Kedua"},
    )
    assert satu.status_code == 201
    assert dua.status_code == 201

    komentar = client.get("/v1/tasks/4/comments")
    assert komentar.status_code == 200
    assert [item["body"] for item in komentar.json()] == ["Pertama", "Kedua"]
    assert client.post("/v1/tasks/999/comments", json={"author": "Raka", "body": "Tes"}).status_code == 404


def test_ganti_label_memastikan_semua_id_valid_sebelum_mengubah(client):
    respons = client.put("/v1/tasks/2/labels", json={"label_ids": [1, 99]})

    assert respons.status_code == 400
    assert client.get("/v1/tasks/2/labels").json() == []


def test_statistik_dibulatkan_dan_menyembunyikan_tugas_di_sampah(client):
    assert client.delete("/v1/tasks/5").status_code == 204

    statistik = client.get("/v1/statistik")
    assert statistik.status_code == 200
    data = statistik.json()
    assert data["status"]["todo"] == 4
    proyek = next(item for item in data["projects"] if item["id"] == 2)
    assert proyek["persen"] == 0


def test_impor_gagal_dan_tidak_menyimpan_baris_lain(client):
    isi = (
        "project_id,title,status,priority,due_date\n"
        "1,Foto produk kue,todo,2,\n"
        "2,ab,todo,1,\n"
    )

    respons = client.post(
        "/v1/tasks/impor",
        files={"file": ("tugas.csv", isi, "text/csv")},
    )

    assert respons.status_code == 422
    assert respons.json()["detail"]["kesalahan"][0]["baris"] == 3
    assert len(client.get("/v1/tasks?limit=100").json()) == 8

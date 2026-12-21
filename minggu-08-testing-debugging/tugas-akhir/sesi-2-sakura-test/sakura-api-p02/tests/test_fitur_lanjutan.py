import csv
import io


def test_daftar_dengan_filter_tidak_memuat_tugas_di_sampah(client):
    assert client.delete("/v1/tasks/3").status_code == 204

    for params in (
        {"status": "todo", "limit": 100},
        {"priority": 2, "limit": 100},
        {"status": "todo", "priority": 2, "limit": 100},
    ):
        respons = client.get("/v1/tasks", params=params)
        assert respons.status_code == 200
        assert 3 not in [t["id"] for t in respons.json()]


def test_tugas_dihapus_tidak_muncul_di_daftar_tugas_proyek(client):
    assert client.delete("/v1/tasks/3").status_code == 204

    respons = client.get("/v1/projects/1/tasks")

    assert respons.status_code == 200
    assert [t["id"] for t in respons.json()] == [1, 2]


def test_tugas_dihapus_tidak_dihitung_di_ringkasan_proyek(client):
    assert client.delete("/v1/tasks/3").status_code == 204

    respons = client.get("/v1/projects/1/ringkasan")

    assert respons.status_code == 200
    assert respons.json() == {
        "project_id": 1,
        "todo": 0,
        "doing": 1,
        "done": 1,
    }


def test_tugas_dihapus_tidak_masuk_statistik_status_dan_progress(client):
    assert client.delete("/v1/tasks/3").status_code == 204

    respons = client.get("/v1/statistik")

    assert respons.status_code == 200
    data = respons.json()
    assert data["status"] == {"todo": 4, "doing": 2, "done": 1}

    proyek_1 = next(p for p in data["projects"] if p["id"] == 1)
    assert proyek_1["total"] == 2
    assert proyek_1["selesai"] == 1
    assert proyek_1["persen"] == 50


def test_statistik_proyek_dengan_semua_tugas_dihapus_tetap_ada(client):
    assert client.delete("/v1/tasks/6").status_code == 204
    assert client.delete("/v1/tasks/7").status_code == 204

    respons = client.get("/v1/statistik")

    assert respons.status_code == 200
    data = respons.json()
    proyek_3 = next((p for p in data["projects"] if p["id"] == 3), None)
    assert proyek_3 is not None
    assert proyek_3["total"] == 0
    assert proyek_3["selesai"] == 0
    assert proyek_3["persen"] == 0


def test_tugas_dihapus_tidak_masuk_daftar_terlambat(client):
    sebelum = client.get("/v1/statistik")
    assert sebelum.status_code == 200
    assert 4 in [t["id"] for t in sebelum.json()["terlambat"]]

    assert client.delete("/v1/tasks/4").status_code == 204

    respons = client.get("/v1/statistik")
    assert respons.status_code == 200
    assert 4 not in [t["id"] for t in respons.json()["terlambat"]]


def test_tugas_dihapus_tidak_masuk_ekspor_csv(client):
    assert client.delete("/v1/tasks/5").status_code == 204

    respons = client.get("/v1/tasks/ekspor.csv")

    assert respons.status_code == 200
    assert "text/csv" in respons.headers["content-type"]
    baris = list(csv.DictReader(io.StringIO(respons.text)))
    assert len(baris) == 7
    assert "Cetak struk" not in [row["title"] for row in baris]
    assert "Hitung kembalian" in [row["title"] for row in baris]


def test_riwayat_buat_task_dicatat(client):
    respons = client.post(
        "/v1/tasks",
        json={"project_id": 1, "title": "Tugas dengan riwayat"},
    )

    assert respons.status_code == 201
    id_baru = respons.json()["id"]

    riwayat = client.get(f"/v1/tasks/{id_baru}/activities")
    assert riwayat.status_code == 200
    assert len(riwayat.json()) == 1
    assert riwayat.json()[0]["action"] == "buat"
    assert riwayat.json()[0]["changes"] == {}


def test_riwayat_ubah_put_hanya_mencatat_kolom_yang_berubah(client):
    respons = client.put(
        "/v1/tasks/3",
        json={
            "project_id": 1,
            "title": "Form pemesanan baru",
            "status": "todo",
            "priority": 2,
            "due_date": None,
        },
    )

    assert respons.status_code == 200
    assert respons.json()["title"] == "Form pemesanan baru"

    riwayat = client.get("/v1/tasks/3/activities")
    assert riwayat.status_code == 200
    assert len(riwayat.json()) == 1
    assert riwayat.json()[0]["action"] == "ubah"
    assert riwayat.json()[0]["changes"] == {
        "title": ["Form pemesanan", "Form pemesanan baru"]
    }


def test_riwayat_ubah_put_tanpa_perubahan_tidak_dicatat(client):
    respons = client.put(
        "/v1/tasks/3",
        json={
            "project_id": 1,
            "title": "Form pemesanan",
            "status": "todo",
            "priority": 2,
            "due_date": None,
        },
    )

    assert respons.status_code == 200
    riwayat = client.get("/v1/tasks/3/activities")
    assert riwayat.status_code == 200
    assert riwayat.json() == []


def test_riwayat_ubah_patch_hanya_mencatat_kolom_yang_berubah(client):
    respons = client.patch(
        "/v1/tasks/3",
        json={"title": "Form pemesanan", "priority": 1},
    )

    assert respons.status_code == 200
    assert respons.json()["priority"] == 1

    riwayat = client.get("/v1/tasks/3/activities")
    assert riwayat.status_code == 200
    assert len(riwayat.json()) == 1
    assert riwayat.json()[0]["action"] == "ubah"
    assert riwayat.json()[0]["changes"] == {"priority": [2, 1]}


def test_riwayat_ubah_patch_tanpa_perubahan_tidak_dicatat(client):
    respons = client.patch("/v1/tasks/3", json={"title": "Form pemesanan"})

    assert respons.status_code == 200
    riwayat = client.get("/v1/tasks/3/activities")
    assert riwayat.status_code == 200
    assert riwayat.json() == []


def test_riwayat_hapus_task_dicatat(client):
    assert client.delete("/v1/tasks/3").status_code == 204

    riwayat = client.get("/v1/tasks/3/activities")

    assert riwayat.status_code == 200
    assert len(riwayat.json()) == 1
    assert riwayat.json()[0]["action"] == "hapus"
    assert riwayat.json()[0]["changes"] == {}

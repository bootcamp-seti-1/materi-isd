import csv
import io


def test_hapus_masuk_sampah_dan_pulihkan(client):
    assert client.delete("/v1/tasks/5").status_code == 204

    # detail tugas terhapus menjadi 404
    assert client.get("/v1/tasks/5").status_code == 404

    # hilang dari daftar
    ids = [t["id"] for t in client.get("/v1/tasks?limit=100").json()]
    assert 5 not in ids
    assert len(ids) == 7

    # muncul di sampah
    sampah = client.get("/v1/tasks/sampah")
    assert sampah.status_code == 200
    assert [t["id"] for t in sampah.json()] == [5]

    # pulihkan mengembalikan tugas
    respons = client.post("/v1/tasks/5/pulihkan")
    assert respons.status_code == 200
    assert respons.json()["id"] == 5
    assert client.get("/v1/tasks/5").status_code == 200
    assert client.get("/v1/tasks/sampah").json() == []
    assert len(client.get("/v1/tasks?limit=100").json()) == 8


def test_hapus_dan_pulihkan_tidak_valid_404(client):
    assert client.delete("/v1/tasks/999").status_code == 404
    assert client.post("/v1/tasks/999/pulihkan").status_code == 404

    # tugas aktif bukan isi sampah
    assert client.post("/v1/tasks/5/pulihkan").status_code == 404

    # menghapus tugas yang sudah di sampah -> 404
    assert client.delete("/v1/tasks/5").status_code == 204
    assert client.delete("/v1/tasks/5").status_code == 404
    assert [t["id"] for t in client.get("/v1/tasks/sampah").json()] == [5]


def test_sampah_tersembunyi_di_proyek_ringkasan_statistik_dan_ekspor(client):
    assert [t["id"] for t in client.get("/v1/projects/2/tasks").json()] == [4, 5, 8]
    assert client.get("/v1/projects/2/ringkasan").json() == {
        "project_id": 2,
        "todo": 3,
        "doing": 0,
        "done": 0,
    }

    assert client.delete("/v1/tasks/5").status_code == 204

    assert [t["id"] for t in client.get("/v1/projects/2/tasks").json()] == [4, 8]
    assert client.get("/v1/projects/2/ringkasan").json() == {
        "project_id": 2,
        "todo": 2,
        "doing": 0,
        "done": 0,
    }

    stat = client.get("/v1/statistik").json()
    assert stat["status"] == {"todo": 4, "doing": 2, "done": 1}
    proyek2 = next(p for p in stat["projects"] if p["id"] == 2)
    assert proyek2["total"] == 2
    assert proyek2["selesai"] == 0
    assert proyek2["persen"] == 0

    respons = client.get("/v1/tasks/ekspor.csv")
    assert respons.status_code == 200
    baris = list(csv.reader(io.StringIO(respons.text)))
    assert len(baris) == 8  # header + 7 tugas
    ids = [int(r[0]) for r in baris[1:]]
    assert 5 not in ids
    assert ids == [1, 2, 3, 4, 6, 7, 8]


def test_sampah_tersembunyi_di_ringkasan_semua_status_dan_terlambat(client):
    assert client.delete("/v1/tasks/2").status_code == 204  # doing proyek 1
    assert client.delete("/v1/tasks/1").status_code == 204  # done proyek 1
    assert client.delete("/v1/tasks/4").status_code == 204  # terlambat proyek 2

    assert client.get("/v1/projects/1/ringkasan").json() == {
        "project_id": 1,
        "todo": 1,
        "doing": 0,
        "done": 0,
    }

    stat = client.get("/v1/statistik").json()
    assert stat["status"] == {"todo": 4, "doing": 1, "done": 0}
    ids = [t["id"] for t in stat["terlambat"]]
    assert 4 not in ids
    assert 2 not in ids and 1 not in ids
    assert 6 in ids


def test_proyek_dengan_semua_tugas_terhapus_tetap_muncul_di_statistik(client):
    for task_id in (1, 2, 3):
        assert client.delete(f"/v1/tasks/{task_id}").status_code == 204

    stat = client.get("/v1/statistik").json()
    proyek1 = next(p for p in stat["projects"] if p["id"] == 1)
    assert proyek1["total"] == 0
    assert proyek1["selesai"] == 0
    assert proyek1["persen"] == 0


def test_riwayat_tugas_terhapus_masih_bisa_dibaca(client):
    assert client.delete("/v1/tasks/5").status_code == 204

    respons = client.get("/v1/tasks/5/activities")
    assert respons.status_code == 200
    aksi = [a["action"] for a in respons.json()]
    assert "hapus" in aksi

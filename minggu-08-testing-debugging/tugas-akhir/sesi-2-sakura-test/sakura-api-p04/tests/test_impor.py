CSV_HEADER = "project_id,title,status,priority,due_date\n"


def test_impor_semua_valid(client):
    isi = CSV_HEADER + (
        "1,Tugas impor satu,todo,2,\n"
        "1,Tugas impor dua,doing,3,\n"
    )
    r = client.post(
        "/v1/tasks/impor",
        files={"file": ("data.csv", isi, "text/csv")},
    )
    assert r.status_code == 200
    assert r.json()["diimpor"] == 2

    daftar = client.get("/v1/tasks?limit=100").json()
    assert len(daftar) == 10


def test_impor_ada_satu_kesalahan_tolak_semua(client):
    isi = CSV_HEADER + (
        "1,Tugas valid,todo,2,\n"
        "1,ab,todo,2,\n"     # title terlalu pendek
    )
    r = client.post(
        "/v1/tasks/impor",
        files={"file": ("data.csv", isi, "text/csv")},
    )
    assert r.status_code == 422

    # Tidak ada tugas yang ditambahkan (tetap 8)
    daftar = client.get("/v1/tasks?limit=100").json()
    assert len(daftar) == 8


def test_impor_project_tidak_ada_ditolak(client):
    isi = CSV_HEADER + "999,Tugas valid,todo,2,\n"
    r = client.post(
        "/v1/tasks/impor",
        files={"file": ("data.csv", isi, "text/csv")},
    )
    assert r.status_code == 422
    assert client.get("/v1/tasks?limit=100").json().__len__() == 8
def test_label_master_duplikat_dan_penggantian_label_task(client):
    awal = client.get("/v1/labels")
    assert awal.status_code == 200
    assert awal.json() == []

    label_pertama = client.post(
        "/v1/labels", json={"name": "Backend", "color": "#123456"}
    )
    label_kedua = client.post(
        "/v1/labels", json={"name": "Frontend", "color": "#ABCDEF"}
    )
    duplikat = client.post(
        "/v1/labels", json={"name": "Backend", "color": "#654321"}
    )

    assert label_pertama.status_code == 201
    assert label_kedua.status_code == 201
    assert duplikat.status_code == 409
    assert [label["id"] for label in client.get("/v1/labels").json()] == [
        label_pertama.json()["id"],
        label_kedua.json()["id"],
    ]

    id_pertama = label_pertama.json()["id"]
    id_kedua = label_kedua.json()["id"]
    ganti_duplikat = client.put(
        "/v1/tasks/1/labels", json={"label_ids": [id_kedua, id_kedua]}
    )
    assert ganti_duplikat.status_code == 200
    assert [label["id"] for label in ganti_duplikat.json()] == [id_kedua]

    label_lama = client.put(
        "/v1/tasks/1/labels", json={"label_ids": [id_pertama]}
    )
    id_tidak_dikenal = client.put(
        "/v1/tasks/1/labels", json={"label_ids": [id_pertama, 999999]}
    )
    sesudah_gagal = client.get("/v1/tasks/1/labels")

    assert label_lama.status_code == 200
    assert id_tidak_dikenal.status_code == 400
    assert [label["id"] for label in sesudah_gagal.json()] == [id_pertama]


def test_statistik_menghitung_task_aktif_status_persen_dan_terlambat(client):
    awal = client.get("/v1/statistik")

    assert awal.status_code == 200
    assert awal.json()["status"] == {"todo": 5, "doing": 2, "done": 1}
    assert {task["id"] for task in awal.json()["terlambat"]} == {2, 4, 6, 7}

    for task_id in (4, 5):
        respons = client.patch(
            f"/v1/tasks/{task_id}", json={"status": "done"}
        )
        assert respons.status_code == 200

    setelah_persen = client.get("/v1/statistik")
    project_dua = next(
        project for project in setelah_persen.json()["projects"] if project["id"] == 2
    )
    assert project_dua == {
        "id": 2,
        "name": "Aplikasi Kasir",
        "total": 3,
        "selesai": 2,
        "persen": 67,
    }

    for task_id in (6, 7):
        respons = client.delete(f"/v1/tasks/{task_id}")
        assert respons.status_code == 204

    akhir = client.get("/v1/statistik")
    project_tiga = next(
        project for project in akhir.json()["projects"] if project["id"] == 3
    )
    ringkasan_tiga = client.get("/v1/projects/3/ringkasan")

    assert akhir.status_code == 200
    assert akhir.json()["status"] == {"todo": 2, "doing": 1, "done": 3}
    assert {task["id"] for task in akhir.json()["terlambat"]} == {2}
    assert project_tiga == {
        "id": 3,
        "name": "Sistem Absensi",
        "total": 0,
        "selesai": 0,
        "persen": 0,
    }
    assert ringkasan_tiga.status_code == 200
    assert ringkasan_tiga.json() == {
        "project_id": 3,
        "todo": 0,
        "doing": 0,
        "done": 0,
    }


def test_impor_csv_validasi_semua_baris_sebelum_menyimpan(client):
    sebelum = client.get("/v1/tasks", params={"limit": 100})
    csv_campuran = (
        "project_id,title,status,priority,due_date\n"
        "1,Tugas valid,todo,2,\n"
        "1,Tugas invalid,waiting,2,\n"
    )

    ditolak = client.post(
        "/v1/tasks/impor",
        files={"file": ("campuran.csv", csv_campuran, "text/csv")},
    )
    sesudah = client.get("/v1/tasks", params={"limit": 100})

    assert ditolak.status_code == 422
    assert ditolak.json()["detail"]["kesalahan"]
    assert sesudah.status_code == 200
    assert sesudah.json() == sebelum.json()


def test_impor_csv_menolak_project_tidak_dikenal_dan_field_invalid(client):
    baris_invalid = [
        "999,Tugas baru,todo,2,",
        ",Tugas baru,todo,2,",
        "1,Tugas baru,waiting,2,",
        "1,ab,todo,2,",
        "1,Tugas baru,todo,abc,",
    ]

    for index, baris in enumerate(baris_invalid):
        sebelum = client.get("/v1/tasks", params={"limit": 100})
        isi_csv = (
            "project_id,title,status,priority,due_date\n"
            f"{baris}\n"
        )
        respons = client.post(
            "/v1/tasks/impor",
            files={"file": (f"invalid-{index}.csv", isi_csv, "text/csv")},
        )
        sesudah = client.get("/v1/tasks", params={"limit": 100})

        assert respons.status_code == 422
        assert respons.json()["detail"]["kesalahan"]
        assert sesudah.status_code == 200
        assert sesudah.json() == sebelum.json()


def test_impor_csv_menyimpan_semua_baris_valid(client):
    isi_csv = (
        "project_id,title,status,priority,due_date\n"
        "1,Tugas CSV pertama,todo,1,\n"
        "2,Tugas CSV kedua,doing,3,\n"
    )

    respons = client.post(
        "/v1/tasks/impor",
        files={"file": ("valid.csv", isi_csv, "text/csv")},
    )
    daftar = client.get("/v1/tasks", params={"limit": 100})
    hasil = [task for task in daftar.json() if task["title"].startswith("Tugas CSV")]

    assert respons.status_code == 200
    assert respons.json() == {"diimpor": 2}
    assert daftar.status_code == 200
    assert [(task["title"], task["status"], task["priority"]) for task in hasil] == [
        ("Tugas CSV pertama", "todo", 1),
        ("Tugas CSV kedua", "doing", 3),
    ]

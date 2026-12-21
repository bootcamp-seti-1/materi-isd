from datetime import date, timedelta


def test_komentar_urut_terlama_di_atas(client):
    pertama = client.post(
        "/v1/tasks/1/comments",
        json={"author": "Ayu", "body": "Komentar pertama"},
    )
    assert pertama.status_code == 201
    id_pertama = pertama.json()["id"]

    kedua = client.post(
        "/v1/tasks/1/comments",
        json={"author": "Budi", "body": "Komentar kedua"},
    )
    assert kedua.status_code == 201
    id_kedua = kedua.json()["id"]

    daftar = client.get("/v1/tasks/1/comments")
    assert daftar.status_code == 200
    data = daftar.json()
    assert [c["id"] for c in data] == [id_pertama, id_kedua]
    assert [c["body"] for c in data] == ["Komentar pertama", "Komentar kedua"]


def test_komentar_tugas_tidak_ada_404(client):
    assert client.get("/v1/tasks/999/comments").status_code == 404
    assert (
        client.post(
            "/v1/tasks/999/comments",
            json={"author": "Ayu", "body": "Tidak boleh masuk"},
        ).status_code
        == 404
    )


def test_komentar_tugas_di_sampah_404(client):
    assert client.delete("/v1/tasks/3").status_code == 204

    assert client.get("/v1/tasks/3/comments").status_code == 404
    assert (
        client.post(
            "/v1/tasks/3/comments",
            json={"author": "Ayu", "body": "Tidak boleh masuk"},
        ).status_code
        == 404
    )


def test_label_id_tidak_dikenal_400_dan_label_lama_tidak_berubah(client):
    label_1 = client.post(
        "/v1/labels", json={"name": "Penting", "color": "#FF0000"}
    )
    label_2 = client.post(
        "/v1/labels", json={"name": "Santai", "color": "#00FF00"}
    )
    assert label_1.status_code == 201
    assert label_2.status_code == 201
    id_1 = label_1.json()["id"]
    id_2 = label_2.json()["id"]

    pasang = client.put("/v1/tasks/3/labels", json={"label_ids": [id_1, id_2]})
    assert pasang.status_code == 200
    assert [label["id"] for label in pasang.json()] == [id_1, id_2]

    gagal = client.put("/v1/tasks/3/labels", json={"label_ids": [id_1, 99999]})
    assert gagal.status_code == 400

    setelah = client.get("/v1/tasks/3/labels")
    assert setelah.status_code == 200
    assert [label["id"] for label in setelah.json()] == [id_1, id_2]


def test_label_id_tidak_dikenal_saja_tetap_400_dan_tidak_menghapus_label(client):
    label = client.post(
        "/v1/labels", json={"name": "Penting", "color": "#FF0000"}
    )
    assert label.status_code == 201
    id_label = label.json()["id"]

    assert (
        client.put("/v1/tasks/3/labels", json={"label_ids": [id_label]}).status_code
        == 200
    )

    gagal = client.put("/v1/tasks/3/labels", json={"label_ids": [99999]})
    assert gagal.status_code == 400

    setelah = client.get("/v1/tasks/3/labels")
    assert setelah.status_code == 200
    assert [item["id"] for item in setelah.json()] == [id_label]


def test_statistik_persen_dibulatkan(client):
    awal = client.get("/v1/statistik")
    assert awal.status_code == 200
    proyek_1_awal = next(p for p in awal.json()["projects"] if p["id"] == 1)
    assert proyek_1_awal["total"] == 3
    assert proyek_1_awal["selesai"] == 1
    assert proyek_1_awal["persen"] == 33

    ubah = client.patch("/v1/tasks/2", json={"status": "done"})
    assert ubah.status_code == 200
    assert ubah.json()["status"] == "done"

    respons = client.get("/v1/statistik")

    assert respons.status_code == 200
    proyek_1 = next(p for p in respons.json()["projects"] if p["id"] == 1)
    assert proyek_1["total"] == 3
    assert proyek_1["selesai"] == 2
    assert proyek_1["persen"] == 67


def test_impor_csv_semua_atau_tidak_sama_sekali(client):
    isi_csv = (
        "project_id,title,status,priority,due_date\n"
        "1,Baris valid,todo,2,\n"
        "1,ab,todo,2,\n"
    )

    respons = client.post(
        "/v1/tasks/impor",
        files={"file": ("campuran.csv", isi_csv, "text/csv")},
    )

    assert respons.status_code == 422
    daftar = client.get("/v1/tasks", params={"limit": 100})
    assert daftar.status_code == 200
    assert len(daftar.json()) == 8
    assert "Baris valid" not in [t["title"] for t in daftar.json()]


def test_impor_csv_project_tidak_ada_422_tanpa_menyimpan_baris_valid(client):
    isi_csv = (
        "project_id,title,status,priority,due_date\n"
        "1,Baris valid,todo,2,\n"
        "999,Baris yatim,todo,2,\n"
    )

    respons = client.post(
        "/v1/tasks/impor",
        files={"file": ("project-hilang.csv", isi_csv, "text/csv")},
    )

    assert respons.status_code == 422
    daftar = client.get("/v1/tasks", params={"limit": 100})
    assert daftar.status_code == 200
    assert len(daftar.json()) == 8
    judul = [t["title"] for t in daftar.json()]
    assert "Baris valid" not in judul
    assert "Baris yatim" not in judul


def test_impor_csv_semua_valid_berhasil(client):
    besok = (date.today() + timedelta(days=1)).isoformat()
    isi_csv = (
        "project_id,title,status,priority,due_date\n"
        "1,Impor satu,todo,2,\n"
        f"1,Impor dua,todo,1,{besok}\n"
    )

    respons = client.post(
        "/v1/tasks/impor",
        files={"file": ("valid.csv", isi_csv, "text/csv")},
    )

    assert respons.status_code == 200
    assert respons.json() == {"diimpor": 2}

    daftar = client.get("/v1/tasks", params={"limit": 100})
    assert daftar.status_code == 200
    judul = [t["title"] for t in daftar.json()]
    assert len(daftar.json()) == 10
    assert "Impor satu" in judul
    assert "Impor dua" in judul

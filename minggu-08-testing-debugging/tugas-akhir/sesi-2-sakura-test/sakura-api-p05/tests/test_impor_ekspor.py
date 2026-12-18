import csv
import io


def _unggah(client, teks: str, nama="data.csv"):
    return client.post(
        "/v1/tasks/impor",
        files={"file": (nama, teks.encode("utf-8"), "text/csv")},
    )


def test_ekspor_csv_data_awal_dan_setelah_hapus(client):
    respons = client.get("/v1/tasks/ekspor.csv")

    assert respons.status_code == 200
    assert respons.headers["content-type"].startswith("text/csv")
    assert "attachment" in respons.headers["content-disposition"]
    assert "tugas.csv" in respons.headers["content-disposition"]

    baris = list(csv.reader(io.StringIO(respons.text)))
    assert baris[0] == [
        "id",
        "project_id",
        "title",
        "status",
        "priority",
        "due_date",
        "created_at",
    ]
    assert len(baris) == 9  # header + 8 tugas
    assert [int(r[0]) for r in baris[1:]] == [1, 2, 3, 4, 5, 6, 7, 8]
    assert baris[3][2] == "Form pemesanan"
    assert baris[3][5] == ""

    client.delete("/v1/tasks/5")
    respons = client.get("/v1/tasks/ekspor.csv")
    assert respons.status_code == 200
    baris = list(csv.reader(io.StringIO(respons.text)))
    assert len(baris) == 8
    assert 5 not in [int(r[0]) for r in baris[1:]]


def test_impor_csv_valid_dengan_bom_dan_hasilnya_terekspor(client):
    teks = (
        "project_id,title,status,priority,due_date\n"
        "1,Foto produk kue,todo,2,2099-12-30\n"
        "2,Tombol diskon,todo,1,\n"
    )
    respons = _unggah(client, teks)
    assert respons.status_code == 200
    assert respons.json() == {"diimpor": 2}

    daftar = client.get("/v1/tasks?limit=100").json()
    assert len(daftar) == 10
    by_title = {t["title"]: t for t in daftar}
    assert by_title["Foto produk kue"]["project_id"] == 1
    assert by_title["Foto produk kue"]["status"] == "todo"
    assert by_title["Foto produk kue"]["priority"] == 2
    assert by_title["Foto produk kue"]["due_date"] == "2099-12-30"
    assert by_title["Tombol diskon"]["project_id"] == 2
    assert by_title["Tombol diskon"]["due_date"] is None

    # file dari Excel dengan BOM tetap terbaca
    teks_bom = (
        "\ufeffproject_id,title,status,priority,due_date\n"
        "1,Tugas dengan BOM,todo,2,2099-01-01\n"
    )
    respons = _unggah(client, teks_bom)
    assert respons.status_code == 200
    assert respons.json() == {"diimpor": 1}
    assert len(client.get("/v1/tasks?limit=100").json()) == 11

    respons = client.get("/v1/tasks/ekspor.csv")
    baris = list(csv.reader(io.StringIO(respons.text)))
    assert len(baris) == 12  # header + 11 tugas
    assert any(r[2] == "Foto produk kue" for r in baris[1:])
    assert any(r[2] == "Tugas dengan BOM" for r in baris[1:])


def test_impor_csv_satu_salah_semua_ditolak(client):
    teks = (
        "project_id,title,status,priority,due_date\n"
        "1,Foto produk kue,todo,2,2099-12-30\n"
        "2,ab,todo,1,\n"
    )
    respons = _unggah(client, teks)

    assert respons.status_code == 422
    detail = respons.json()["detail"]
    assert "kesalahan" in detail
    assert any(k["baris"] == 3 for k in detail["kesalahan"])

    # tidak satu pun baris tersimpan
    daftar = client.get("/v1/tasks?limit=100").json()
    assert len(daftar) == 8
    assert all(t["title"] != "Foto produk kue" for t in daftar)


def test_impor_csv_semua_salah_422(client):
    teks = (
        "project_id,title,status,priority,due_date\n"
        "1,ab,todo,1,\n"
    )
    respons = _unggah(client, teks)
    assert respons.status_code == 422
    errors = respons.json()["detail"]["kesalahan"]
    assert errors and errors[0]["baris"] == 2
    assert len(client.get("/v1/tasks?limit=100").json()) == 8

    # proyek tidak ada
    teks = (
        "project_id,title,status,priority,due_date\n"
        "1,Valid pertama,todo,2,\n"
        "99,Tombol diskon,todo,1,\n"
    )
    respons = _unggah(client, teks)
    assert respons.status_code == 422
    errors = respons.json()["detail"]["kesalahan"]
    assert any(k["baris"] == 3 for k in errors)
    assert len(client.get("/v1/tasks?limit=100").json()) == 8

    # status dan prioritas tidak valid, baris 3 dan 4
    teks = (
        "project_id,title,status,priority,due_date\n"
        "1,Judul benar,todo,2,2099-12-30\n"
        "1,Status aneh,selesai,2,\n"
        "1,Prioritas aneh,todo,9,\n"
    )
    respons = _unggah(client, teks)
    assert respons.status_code == 422
    baris = {k["baris"] for k in respons.json()["detail"]["kesalahan"]}
    assert 3 in baris and 4 in baris
    assert len(client.get("/v1/tasks?limit=100").json()) == 8


def test_impor_csv_tengah_salah_tidak_ada_yang_tersimpan(client):
    teks = (
        "project_id,title,status,priority,due_date\n"
        "1,Valid pertama,todo,2,\n"
        "1,ab,todo,2,\n"
        "2,Valid kedua,doing,1,\n"
    )
    respons = _unggah(client, teks)

    assert respons.status_code == 422
    errors = respons.json()["detail"]["kesalahan"]
    assert [k["baris"] for k in errors] == [3]

    daftar = client.get("/v1/tasks?limit=100").json()
    assert len(daftar) == 8
    judul = {t["title"] for t in daftar}
    assert "Valid pertama" not in judul
    assert "Valid kedua" not in judul


def test_impor_tanpa_file_422(client):
    respons = client.post("/v1/tasks/impor")
    assert respons.status_code == 422

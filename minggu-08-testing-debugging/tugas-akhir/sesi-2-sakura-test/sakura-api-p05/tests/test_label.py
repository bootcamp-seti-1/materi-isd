def _buat_label(client, name="bug", color="#C2406B"):
    respons = client.post("/v1/labels", json={"name": name, "color": color})
    assert respons.status_code == 201
    return respons.json()


def test_daftar_awal_buat_label_dan_duplikat(client):
    assert client.get("/v1/labels").json() == []

    label = _buat_label(client)
    assert isinstance(label["id"], int)
    assert label["name"] == "bug"
    assert label["color"] == "#C2406B"

    lain = _buat_label(client, "desain", "#123ABC")
    assert lain["id"] != label["id"]

    daftar = client.get("/v1/labels").json()
    assert [l["id"] for l in daftar] == [label["id"], lain["id"]]
    assert [l["name"] for l in daftar] == ["bug", "desain"]

    assert client.post("/v1/labels", json={"name": "bug", "color": "#000000"}).status_code == 409


def test_label_tidak_valid_422(client):
    assert client.post("/v1/labels", json={"name": "a", "color": "#C2406B"}).status_code == 422
    assert client.post("/v1/labels", json={"name": "x" * 31, "color": "#C2406B"}).status_code == 422
    assert client.post("/v1/labels", json={"name": "bug", "color": "red"}).status_code == 422
    assert client.post("/v1/labels", json={"name": "bug", "color": "#12345"}).status_code == 422
    assert client.post("/v1/labels", json={"name": "bug"}).status_code == 422
    assert client.get("/v1/labels").json() == []


def test_pasang_ganti_kosongkan_dan_id_duplikat(client):
    bug = _buat_label(client, "bug")
    desain = _buat_label(client, "desain", "#123ABC")

    assert client.get("/v1/tasks/2/labels").json() == []

    respons = client.put("/v1/tasks/2/labels", json={"label_ids": [bug["id"], desain["id"]]})
    assert respons.status_code == 200
    assert [l["id"] for l in respons.json()] == [bug["id"], desain["id"]]
    assert [l["id"] for l in client.get("/v1/tasks/2/labels").json()] == [bug["id"], desain["id"]]

    # put mengganti seluruh label, bukan menambah
    respons = client.put("/v1/tasks/2/labels", json={"label_ids": [desain["id"]]})
    assert respons.status_code == 200
    assert [l["id"] for l in respons.json()] == [desain["id"]]
    assert [l["id"] for l in client.get("/v1/tasks/2/labels").json()] == [desain["id"]]

    # id duplikat tidak membuat error
    respons = client.put("/v1/tasks/2/labels", json={"label_ids": [bug["id"], bug["id"]]})
    assert respons.status_code == 200
    assert [l["id"] for l in respons.json()] == [bug["id"]]

    # [] melepas semua label
    respons = client.put("/v1/tasks/2/labels", json={"label_ids": []})
    assert respons.status_code == 200
    assert respons.json() == []
    assert client.get("/v1/tasks/2/labels").json() == []

    # tidak tercampur antar tugas
    assert client.get("/v1/tasks/3/labels").json() == []


def test_label_id_tidak_dikenal_400_dan_label_lama_utuh(client):
    bug = _buat_label(client, "bug")
    desain = _buat_label(client, "desain", "#123ABC")
    client.put("/v1/tasks/2/labels", json={"label_ids": [bug["id"]]})

    respons = client.put("/v1/tasks/2/labels", json={"label_ids": [desain["id"], 999]})
    assert respons.status_code == 400
    # label lama tidak berubah
    assert [l["id"] for l in client.get("/v1/tasks/2/labels").json()] == [bug["id"]]

    # ketika tugas belum punya label: tidak ada yang terpasang
    respons = client.put("/v1/tasks/3/labels", json={"label_ids": [bug["id"], 999]})
    assert respons.status_code == 400
    assert client.get("/v1/tasks/3/labels").json() == []


def test_label_tugas_tidak_ada_atau_terhapus_404(client):
    bug = _buat_label(client, "bug")
    assert client.get("/v1/tasks/999/labels").status_code == 404
    assert client.put("/v1/tasks/999/labels", json={"label_ids": [bug["id"]]}).status_code == 404

    client.delete("/v1/tasks/2")
    assert client.get("/v1/tasks/2/labels").status_code == 404
    assert client.put("/v1/tasks/2/labels", json={"label_ids": [bug["id"]]}).status_code == 404

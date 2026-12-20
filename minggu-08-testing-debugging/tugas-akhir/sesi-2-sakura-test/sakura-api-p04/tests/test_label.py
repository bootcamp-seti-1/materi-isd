def test_label_master_kosong_awal(client):
    r = client.get("/v1/labels")
    assert r.status_code == 200
    assert r.json() == []


def test_buat_label_dan_duplikat_409(client):
    r = client.post("/v1/labels", json={"name": "urgent", "color": "#FF0000"})
    assert r.status_code == 201
    assert r.json()["name"] == "urgent"

    r2 = client.post("/v1/labels", json={"name": "urgent", "color": "#00FF00"})
    assert r2.status_code == 409


def test_label_id_tidak_dikenal_400(client):
    r = client.put("/v1/tasks/1/labels", json={"label_ids": [9999]})
    assert r.status_code == 400


def test_label_satu_tidak_dikenal_tidak_mengubah_lama(client):
    # Buat label valid
    l = client.post("/v1/labels", json={"name": "fitur", "color": "#112233"}).json()
    # Pasang ke task
    r = client.put("/v1/tasks/1/labels", json={"label_ids": [l["id"]]})
    assert r.status_code == 200

    # Coba pasang kombinasi valid + tidak dikenal
    r = client.put("/v1/tasks/1/labels", json={"label_ids": [l["id"], 9999]})
    assert r.status_code == 400

    # Label lama HARUS tetap utuh
    r = client.get("/v1/tasks/1/labels")
    labels = r.json()
    assert len(labels) == 1
    assert labels[0]["id"] == l["id"]


def test_label_duplikat_dalam_input_dedup(client):
    l = client.post("/v1/labels", json={"name": "satu", "color": "#112233"}).json()
    r = client.put("/v1/tasks/1/labels", json={"label_ids": [l["id"], l["id"], l["id"]]})
    assert r.status_code == 200
    assert len(r.json()) == 1
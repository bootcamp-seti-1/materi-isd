import pytest


def _id_task_aktif(client):
    respons = client.get("/v1/tasks", params={"limit": 100})
    assert respons.status_code == 200
    return [task["id"] for task in respons.json()]


@pytest.mark.parametrize("status", ["cancelled", "TODO", "", "pending"])
def test_status_daftar_hanya_menerima_status_sah(client, status):
    sebelum = _id_task_aktif(client)
    respons = client.get("/v1/tasks", params={"status": status, "limit": 100})
    sesudah = _id_task_aktif(client)

    assert respons.status_code == 422
    assert respons.json()["detail"]
    assert sesudah == sebelum


@pytest.mark.parametrize("priority", [0, 4, -1])
def test_priority_daftar_hanya_menerima_1_sampai_3(client, priority):
    sebelum = _id_task_aktif(client)
    respons = client.get("/v1/tasks", params={"priority": priority, "limit": 100})
    sesudah = _id_task_aktif(client)

    assert respons.status_code == 422
    assert respons.json()["detail"]
    assert sesudah == sebelum


@pytest.mark.parametrize("limit", [0, 101, -1])
def test_limit_daftar_harus_1_sampai_100(client, limit):
    sebelum = _id_task_aktif(client)
    respons = client.get("/v1/tasks", params={"limit": limit})
    sesudah = _id_task_aktif(client)

    assert respons.status_code == 422
    assert respons.json()["detail"]
    assert sesudah == sebelum


@pytest.mark.parametrize("offset", [-1])
def test_offset_daftar_tidak_boleh_negatif(client, offset):
    sebelum = _id_task_aktif(client)
    respons = client.get("/v1/tasks", params={"offset": offset})
    sesudah = _id_task_aktif(client)

    assert respons.status_code == 422
    assert respons.json()["detail"]
    assert sesudah == sebelum


def test_offset_lewati_jumlah_tugas_yang_tepat(client):
    awal = client.get("/v1/tasks", params={"limit": 100, "offset": 0})
    satu = client.get("/v1/tasks", params={"limit": 100, "offset": 1})
    batas = client.get("/v1/tasks", params={"limit": 100, "offset": 8})

    assert awal.status_code == 200
    assert satu.status_code == 200
    assert batas.status_code == 200
    assert [task["id"] for task in awal.json()] == [1, 2, 3, 4, 5, 6, 7, 8]
    assert [task["id"] for task in satu.json()] == [2, 3, 4, 5, 6, 7, 8]
    assert batas.json() == []


def test_filter_status_priority_dan_urut_deterministik(client):
    doing = client.get("/v1/tasks", params={"status": "doing", "limit": 100, "offset": 0})
    priority_satu = client.get("/v1/tasks", params={"priority": 1, "limit": 100, "offset": 0})
    ulang = client.get("/v1/tasks", params={"limit": 100, "offset": 0})

    assert doing.status_code == 200
    assert [task["id"] for task in doing.json()] == [2, 6]
    assert priority_satu.status_code == 200
    assert [task["id"] for task in priority_satu.json()] == [1, 2, 4]
    assert ulang.status_code == 200
    assert [task["id"] for task in ulang.json()] == [1, 2, 3, 4, 5, 6, 7, 8]


def test_task_di_sampah_tidak_muncul_di_daftar_biasa(client):
    hapus = client.delete("/v1/tasks/3")
    daftar = client.get("/v1/tasks", params={"limit": 100})

    assert hapus.status_code == 204
    assert daftar.status_code == 200
    assert all(task["id"] != 3 for task in daftar.json())
    assert [task["id"] for task in daftar.json()] == [1, 2, 4, 5, 6, 7, 8]

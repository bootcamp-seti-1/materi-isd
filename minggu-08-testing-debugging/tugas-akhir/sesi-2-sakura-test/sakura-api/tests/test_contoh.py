def test_daftar_task_awal_berisi_delapan_tugas(client):
    respons = client.get("/v1/tasks?limit=100")

    assert respons.status_code == 200
    assert len(respons.json()) == 8

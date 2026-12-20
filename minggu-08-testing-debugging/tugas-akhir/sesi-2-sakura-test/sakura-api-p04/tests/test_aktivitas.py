def test_buat_task_catat_aktivitas(client):
    r = client.post("/v1/tasks", json={"project_id": 1, "title": "Tugas baru"})
    assert r.status_code == 201
    tid = r.json()["id"]

    acts = client.get(f"/v1/tasks/{tid}/activities").json()
    assert len(acts) == 1
    assert acts[0]["action"] == "buat"
    assert acts[0]["changes"] == {}


def test_patch_hanya_catat_kolom_berubah(client):
    # Ubah title -> tercatat
    client.patch("/v1/tasks/1", json={"title": "Judul baru"})
    acts = client.get("/v1/tasks/1/activities").json()
    assert len(acts) == 1
    assert set(acts[0]["changes"].keys()) == {"title"}
    assert acts[0]["changes"]["title"] == ["Desain halaman utama", "Judul baru"]

    # Ubah title ke nilai yang SAMA -> tidak boleh menambah activity
    client.patch("/v1/tasks/1", json={"title": "Judul baru"})
    acts = client.get("/v1/tasks/1/activities").json()
    assert len(acts) == 1


def test_patch_dua_kolom_berubah(client):
    client.patch("/v1/tasks/1", json={"title": "Judul baru", "status": "doing"})
    acts = client.get("/v1/tasks/1/activities").json()
    assert len(acts) == 1
    assert set(acts[0]["changes"].keys()) == {"title", "status"}


def test_delete_catat_aktivitas_hapus(client):
    client.delete("/v1/tasks/1")
    acts = client.get("/v1/tasks/1/activities").json()
    assert any(a["action"] == "hapus" for a in acts)


def test_put_tidak_catat_kalau_sama(client):
    """PUT dengan nilai yang persis sama -> 200 tapi TIDAK ada aktivitas baru.

    Memakai task id=3 (due_date NULL) karena task id=1 punya due_date yang
    sudah lewat (2026-11-20) sehingga ditolak validator `due_date` pada
    TaskCreate. Task id=3 tidak punya masalah tanggal.
    """
    # Data awal task id=3: project=1, title="Form pemesanan",
    # status=todo, priority=2, due_date=None
    body = {
        "project_id": 1,
        "title": "Form pemesanan",
        "status": "todo",
        "priority": 2,
        "due_date": None,
    }
    r = client.put("/v1/tasks/3", json=body)
    assert r.status_code == 200, f"PUT ditolak: {r.text}"

    # Nilai tidak berubah -> tidak boleh ada baris aktivitas baru
    acts = client.get("/v1/tasks/3/activities").json()
    assert acts == []


def test_put_catat_kalau_ada_yang_berubah(client):
    """Kontras: PUT dengan minimal satu nilai berbeda -> aktivitas tercatat."""
    body = {
        "project_id": 1,
        "title": "Form pemesanan",       
        "status": "doing",               
        "priority": 2,                   
        "due_date": None,                
    }
    r = client.put("/v1/tasks/3", json=body)
    assert r.status_code == 200

    acts = client.get("/v1/tasks/3/activities").json()
    assert len(acts) == 1
    assert acts[0]["action"] == "ubah"
    # Hanya kolom 'status' yang benar-benar berubah
    assert set(acts[0]["changes"].keys()) == {"status"}
    assert acts[0]["changes"]["status"] == ["todo", "doing"]
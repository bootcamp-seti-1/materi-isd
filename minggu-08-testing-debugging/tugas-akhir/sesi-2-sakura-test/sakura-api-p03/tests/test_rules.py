import csv
import io
import logging
import re


def test_task_offset_is_the_number_of_skipped_tasks(client):
    first_page = client.get("/v1/tasks", params={"limit": 1, "offset": 0})
    second_page = client.get("/v1/tasks", params={"limit": 1, "offset": 1})
    filtered = client.get(
        "/v1/tasks",
        params={"status": "todo", "priority": 3},
    )

    assert first_page.status_code == 200
    assert second_page.status_code == 200
    assert first_page.json()[0]["id"] == 1
    assert second_page.json()[0]["id"] == 2
    assert [task["id"] for task in filtered.json()] == [5, 8]


def test_comments_are_oldest_first_and_require_an_active_task(client):
    assert client.get("/v1/tasks/4/comments").json() == []

    first = client.post(
        "/v1/tasks/4/comments",
        json={"author": "Raka", "body": "Komentar pertama"},
    )
    second = client.post(
        "/v1/tasks/4/comments",
        json={"author": "Sari", "body": "Komentar kedua"},
    )
    comments = client.get("/v1/tasks/4/comments")

    assert first.status_code == 201
    assert second.status_code == 201
    assert [comment["id"] for comment in comments.json()] == [
        first.json()["id"],
        second.json()["id"],
    ]
    assert client.get("/v1/tasks/9999/comments").status_code == 404
    assert client.post(
        "/v1/tasks/9999/comments",
        json={"author": "Raka", "body": "Tidak ada tugas"},
    ).status_code == 404


def test_invalid_label_ids_leave_existing_labels_unchanged(client):
    label = client.post(
        "/v1/labels",
        json={"name": "bug", "color": "#C2406B"},
    )
    assert label.status_code == 201
    label_id = label.json()["id"]

    assigned = client.put(
        "/v1/tasks/2/labels",
        json={"label_ids": [label_id]},
    )
    rejected = client.put(
        "/v1/tasks/2/labels",
        json={"label_ids": [label_id, 999999]},
    )
    current = client.get("/v1/tasks/2/labels")

    assert assigned.status_code == 200
    assert rejected.status_code == 400
    assert [item["id"] for item in current.json()] == [label_id]


def test_deleted_tasks_are_hidden_and_history_is_preserved(client):
    deleted = client.delete("/v1/tasks/1")

    assert deleted.status_code == 204
    assert 1 not in [task["id"] for task in client.get("/v1/tasks").json()]
    assert client.get("/v1/tasks/1").status_code == 404
    assert 1 not in [
        task["id"] for task in client.get("/v1/projects/1/tasks").json()
    ]
    assert client.get("/v1/projects/1/ringkasan").json() == {
        "project_id": 1,
        "todo": 1,
        "doing": 1,
        "done": 0,
    }

    statistics = client.get("/v1/statistik").json()
    project_stats = next(
        project for project in statistics["projects"] if project["id"] == 1
    )
    assert statistics["status"]["done"] == 0
    assert project_stats["total"] == 2
    assert project_stats["selesai"] == 0

    trash = client.get("/v1/tasks/sampah")
    assert 1 in [task["id"] for task in trash.json()]
    export = client.get("/v1/tasks/ekspor.csv")
    exported_rows = list(csv.DictReader(io.StringIO(export.text)))
    assert "1" not in [row["id"] for row in exported_rows]

    activities = client.get("/v1/tasks/1/activities")
    assert activities.status_code == 200
    assert activities.json()[0]["action"] == "hapus"
    assert activities.json()[0]["changes"]["deleted_at"][0] is None
    assert activities.json()[0]["changes"]["deleted_at"][1]

    restored = client.post("/v1/tasks/1/pulihkan")
    assert restored.status_code == 200
    assert restored.json()["id"] == 1
    assert client.get("/v1/tasks/1").status_code == 200


def test_project_completion_percentage_is_rounded(client):
    created = client.post(
        "/v1/tasks",
        json={
            "project_id": 3,
            "title": "Tugas tambahan",
            "status": "todo",
            "priority": 2,
        },
    )
    assert created.status_code == 201

    for task_id in (6, 7):
        updated = client.patch(
            f"/v1/tasks/{task_id}",
            json={"status": "done"},
        )
        assert updated.status_code == 200

    statistics = client.get("/v1/statistik").json()
    project = next(project for project in statistics["projects"] if project["id"] == 3)

    assert project["total"] == 3
    assert project["selesai"] == 2
    assert project["persen"] == 67


def test_unchanged_task_fields_do_not_create_activity(client):
    task = client.get("/v1/tasks/3").json()

    unchanged_put = client.put(
        "/v1/tasks/3",
        json={
            "project_id": task["project_id"],
            "title": task["title"],
            "status": task["status"],
            "priority": task["priority"],
            "due_date": task["due_date"],
        },
    )
    unchanged_patch = client.patch(
        "/v1/tasks/3",
        json={"status": task["status"]},
    )
    assert unchanged_put.status_code == 200
    assert unchanged_patch.status_code == 200
    assert client.get("/v1/tasks/3/activities").json() == []

    changed = client.patch("/v1/tasks/3", json={"status": "doing"})
    assert changed.status_code == 200
    activities = client.get("/v1/tasks/3/activities").json()
    assert len(activities) == 1
    assert activities[0]["action"] == "ubah"
    assert activities[0]["changes"] == {"status": ["todo", "doing"]}

    unchanged_again = client.patch("/v1/tasks/3", json={"status": "doing"})
    assert unchanged_again.status_code == 200
    assert len(client.get("/v1/tasks/3/activities").json()) == 1


def test_csv_import_is_all_or_nothing_and_reports_logs(client, caplog):
    caplog.set_level(logging.INFO, logger="sakura.tasks")
    before = client.get("/v1/tasks").json()
    invalid_csv = (
        "project_id,title,status,priority,due_date\n"
        "1,Valid import,todo,2,\n"
        "2,ab,todo,1,\n"
    )

    rejected = client.post(
        "/v1/tasks/impor",
        files={"file": ("invalid.csv", invalid_csv, "text/csv")},
    )

    assert rejected.status_code == 422
    assert rejected.json()["detail"]["kesalahan"][0]["baris"] == 3
    assert rejected.json()["detail"]["kesalahan"][0]["pesan"] == "title terlalu pendek"
    assert client.get("/v1/tasks").json() == before
    rejected_log = next(
        record
        for record in caplog.records
        if record.name == "sakura.tasks"
        and record.getMessage().startswith("impor ditolak kesalahan=")
    )
    assert rejected_log.levelno == logging.WARNING

    valid_csv = (
        "project_id,title,status,priority,due_date\n"
        "1,Valid import one,todo,2,\n"
        "2,Valid import two,todo,1,\n"
    )
    imported = client.post(
        "/v1/tasks/impor",
        files={"file": ("valid.csv", valid_csv, "text/csv")},
    )

    assert imported.status_code == 200
    assert imported.json() == {"diimpor": 2}
    assert any(
        record.name == "sakura.tasks"
        and record.levelno == logging.INFO
        and record.getMessage() == "impor selesai jumlah=2"
        for record in caplog.records
    )


def test_request_ids_and_http_logs_are_present(client, caplog):
    caplog.set_level(logging.INFO, logger="sakura.http")

    first = client.get("/")
    second = client.get("/v1/projects")

    first_id = first.headers["X-Request-ID"]
    second_id = second.headers["X-Request-ID"]
    assert re.fullmatch(r"[0-9a-f]{8}", first_id)
    assert re.fullmatch(r"[0-9a-f]{8}", second_id)
    assert first_id != second_id
    assert any(
        record.name == "sakura.http"
        and record.levelno == logging.INFO
        and record.getMessage() == "GET / -> 200"
        for record in caplog.records
    )
    assert any(
        record.name == "sakura.http"
        and record.levelno == logging.INFO
        and record.getMessage() == "GET /v1/projects -> 200"
        for record in caplog.records
    )


def test_task_event_logs_have_required_names_levels_and_messages(client, caplog):
    caplog.set_level(logging.INFO, logger="sakura.tasks")

    created = client.post(
        "/v1/tasks",
        json={
            "project_id": 1,
            "title": "Task for logging",
            "status": "todo",
            "priority": 2,
        },
    )
    task_id = created.json()["id"]
    missing = client.get("/v1/tasks/9999")
    deleted = client.delete(f"/v1/tasks/{task_id}")
    restored = client.post(f"/v1/tasks/{task_id}/pulihkan")

    assert created.status_code == 201
    assert missing.status_code == 404
    assert deleted.status_code == 204
    assert restored.status_code == 200
    task_logs = [
        (record.levelno, record.getMessage())
        for record in caplog.records
        if record.name == "sakura.tasks"
    ]
    assert (logging.INFO, f"tugas dibuat id={task_id} project=1") in task_logs
    assert (logging.WARNING, "tugas tidak ditemukan id=9999") in task_logs
    assert (logging.INFO, f"tugas dipindah ke sampah id={task_id}") in task_logs
    assert (logging.INFO, f"tugas dipulihkan id={task_id}") in task_logs

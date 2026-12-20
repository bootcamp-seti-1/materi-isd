"""Persiapan bersama. Jangan diubah: saat penilaian diganti dengan versi asli."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from db import DB_CONFIG, get_connection
from main import app

FOLDER_DB = Path(__file__).resolve().parents[1] / "db"


def jalankan_sql(berkas):
    baris = berkas.read_text(encoding="utf-8").splitlines()
    teks = "\n".join(b for b in baris if not b.strip().startswith("--"))
    conn = get_connection()
    try:
        cur = conn.cursor()
        for perintah in teks.split(";"):
            if perintah.strip():
                cur.execute(perintah)
        conn.commit()
    finally:
        conn.close()


@pytest.fixture
def client():
    """Klien API dengan database uji yang selalu kembali ke data awal."""
    nama = DB_CONFIG["database"]
    if not nama.endswith("_test"):
        pytest.exit(f"Menolak berjalan: database '{nama}' bukan database uji.", returncode=2)
    for berkas in [FOLDER_DB / "schema.sql", FOLDER_DB / "seed.sql", *sorted((FOLDER_DB / "migrations").glob("*.sql"))]:
        jalankan_sql(berkas)
    return TestClient(app)

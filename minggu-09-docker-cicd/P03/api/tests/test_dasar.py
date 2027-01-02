import pytest
from pydantic import ValidationError

from schemas import TaskCreate


def test_tugas_baru_punya_nilai_bawaan():
    tugas = TaskCreate(project_id=1, title="Belajar CI")
    assert tugas.status == "todo"
    assert tugas.priority == 2


def test_judul_terlalu_pendek_ditolak():
    with pytest.raises(ValidationError):
        TaskCreate(project_id=1, title="ab")
import pytest

from antrean import kode_antrean, perkiraan_menit, status


def test_kode_umum():
    assert kode_antrean("umum", 7) == "U-007"


def test_poli_asing_ditolak():
    with pytest.raises(ValueError):
        kode_antrean("mata", 1)


def test_perkiraan_anak():
    assert perkiraan_menit(3, "anak") == 45


def test_menunggu():
    assert status(False, False) == "menunggu"


def test_dilayani():
    assert status(True, True) == "dilayani"

import pytest

from ongkir import ongkir


def test_paket_kecil():
    assert ongkir(0.5, False) == 10000


def test_berat_pecahan_dibulatkan_ke_atas():
    assert ongkir(2.5, False) == 18000


def test_member_ringan_gratis():
    assert ongkir(2, True) == 0


def test_member_berat_tetap_bayar():
    assert ongkir(5, True) == 26000


def test_berat_nol_ditolak():
    with pytest.raises(ValueError):
        ongkir(0, False)


def test_terlalu_berat_ditolak():
    with pytest.raises(ValueError):
        ongkir(25, False)

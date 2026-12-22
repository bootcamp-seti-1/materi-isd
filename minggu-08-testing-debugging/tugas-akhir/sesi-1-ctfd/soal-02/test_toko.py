import pytest


def diskon(total):
    """Belanja di atas 100000 mendapat potongan 10 persen."""
    return total * 90 // 100 if total > 100000 else total


def nama_rapi(nama):
    return nama.strip().title()


@pytest.mark.parametrize(
    "total, diharapkan",
    [(50000, 50000), (100000, 90000), (100001, 90000), (200000, 180000), (0, 0)],
)
def test_diskon(total, diharapkan):
    assert diskon(total) == diharapkan


@pytest.mark.parametrize("nama", ["  rina ", "BUDI", "mas bayu", "o'neil"])
def test_nama_rapi_diawali_huruf_besar(nama):
    assert nama_rapi(nama)[0].isupper()


def test_nama_dengan_apostrof():
    assert nama_rapi("o'neil") == "O'neil"


def test_diskon_menolak_teks():
    with pytest.raises(TypeError):
        diskon("seratus")


def test_diskon_negatif_ditolak():
    with pytest.raises(ValueError):
        diskon(-5000)


@pytest.mark.skip(reason="fitur voucher belum dibuat")
def test_voucher():
    assert False


@pytest.mark.parametrize("angka", [1, 2, 3])
def test_genap(angka):
    assert angka % 2 == 0

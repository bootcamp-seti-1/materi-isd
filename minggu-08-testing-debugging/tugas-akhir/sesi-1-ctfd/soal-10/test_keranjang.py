from keranjang import HARGA, PENGATURAN, RIWAYAT, checkout, total


def test_satu_barang():
    assert total({"donat": 1}) == 16000


def test_promo_akhir_pekan():
    promo = PENGATURAN
    promo["ongkir"] = 0

    assert total({"lapis": 2}, promo) == 30000


def test_checkout_mencatat_riwayat():
    RIWAYAT.clear()

    nilai = checkout({"nastar": 1})

    assert RIWAYAT == [nilai]


def test_harga_naik():
    lama = HARGA["donat"]
    HARGA["donat"] = 7000

    assert total({"donat": 1}, {"ongkir": 0, "pajak_persen": 0}) == 7000

    HARGA["donat"] = lama


def test_pajak():
    hitung = dict(PENGATURAN, pajak_persen=10, ongkir=0)

    assert total({"nastar": 2}, hitung) == 99000


def test_dua_barang_dengan_ongkir():
    assert total({"lapis": 1, "donat": 2}) == 37000

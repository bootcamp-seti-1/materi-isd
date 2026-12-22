"""Keranjang belanja toko kue."""

HARGA = {"lapis": 15000, "donat": 6000, "nastar": 45000}
PENGATURAN = {"ongkir": 10000, "pajak_persen": 0}
RIWAYAT = []


def total(isi, pengaturan=PENGATURAN):
    belanja = sum(HARGA[nama] * qty for nama, qty in isi.items())
    pajak = belanja * pengaturan["pajak_persen"] // 100
    return belanja + pajak + pengaturan["ongkir"]


def checkout(isi):
    nilai = total(isi)
    RIWAYAT.append(nilai)
    return nilai

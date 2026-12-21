"""Nomor antrean klinik."""


def kode_antrean(poli, nomor):
    if nomor < 1:
        raise ValueError("nomor mulai dari 1")
    awalan = {"umum": "U", "gigi": "G", "anak": "A"}.get(poli)
    if awalan is None:
        raise ValueError("poli tidak dikenal")
    return f"{awalan}-{nomor:03d}"


def perkiraan_menit(di_depan, poli):
    if di_depan == 0:
        return 0
    if poli == "gigi":
        lama = 20
    elif poli == "anak":
        lama = 15
    else:
        lama = 10
    menit = di_depan * lama
    if menit > 120:
        menit = 120
    return menit


def status(dipanggil, hadir):
    if not dipanggil:
        return "menunggu"
    if hadir:
        return "dilayani"
    return "terlewat"

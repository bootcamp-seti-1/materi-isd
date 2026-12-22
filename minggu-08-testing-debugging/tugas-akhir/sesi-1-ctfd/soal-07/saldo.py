"""Buku kas kantin. Saldo seharusnya tidak pernah negatif."""
import random

acak = random.Random(814)

TRANSAKSI = []
for nomor in range(1, 501):
    jenis = acak.choice(["masuk", "masuk", "keluar"])
    jumlah = acak.randrange(1000, 60000, 500)
    if jenis == "keluar":
        jumlah = int(jumlah * 2.1) // 500 * 500
    TRANSAKSI.append({"id": f"TRX-{nomor:04d}", "jenis": jenis, "jumlah": jumlah})


def hitung_saldo(transaksi, saldo_awal=400000):
    saldo = saldo_awal
    for t in transaksi:
        if t["jenis"] == "masuk":
            saldo += t["jumlah"]
        else:
            saldo -= t["jumlah"]
    return saldo


if __name__ == "__main__":
    print("Saldo akhir:", hitung_saldo(TRANSAKSI))

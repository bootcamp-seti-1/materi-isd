from saldo import TRANSAKSI

saldo = 400000

for t in TRANSAKSI:
    if t["jenis"] == "masuk":
        saldo += t["jumlah"]
    else:
        saldo -= t["jumlah"]

    if saldo < 0:
        print(f'{t["id"]},{saldo}')
        break
else:
    print("Tidak pernah negatif")
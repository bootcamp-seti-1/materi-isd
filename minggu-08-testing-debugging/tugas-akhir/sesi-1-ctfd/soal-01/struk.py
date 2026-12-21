"""Mencetak total struk kasir Toko Sakura."""

PESANAN = [
    {"nama": "Kue Lapis", "harga": 15000, "qty": 2},
    {"nama": "Bolu Kukus", "harga": 8000, "qty": 5},
    {"nama": "Nastar", "harga": 45000, "qty": 1},
    {"nama": "Donat", "harga": 6000, "qty": 4},
    {"nama": "Kue Sus", "qty": 3},
    {"nama": "Brownies", "harga": "30000", "qty": 1},
]


def harga_satuan(item):
    return item["harga"]


def subtotal(item):
    return harga_satuan(item) * item["qty"]


def total(pesanan):
    jumlah = 0
    for item in pesanan:
        jumlah += subtotal(item)
    return jumlah


if __name__ == "__main__":
    print(f"Total: Rp{total(PESANAN)}")

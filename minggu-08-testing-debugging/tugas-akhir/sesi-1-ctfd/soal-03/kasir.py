import logging
import os

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    format="%(levelname)s %(name)s | %(message)s",
)

toko = logging.getLogger("toko")
stok = logging.getLogger("toko.stok")
bayar = logging.getLogger("toko.bayar")
bayar.setLevel("ERROR")

BARANG = {"lapis": 4, "donat": 0, "nastar": 2, "sus": 9, "bolu": 1}

toko.info("kasir dibuka")
for nama, sisa in BARANG.items():
    stok.debug("memeriksa %s", nama)
    if sisa == 0:
        stok.error("%s habis", nama)
    elif sisa < 3:
        stok.warning("%s hampir habis, sisa %s", nama, sisa)
    else:
        stok.info("%s aman", nama)

bayar.warning("uang kurang")
bayar.info("menunggu pembayaran")
bayar.error("kartu ditolak")
bayar.critical("mesin EDC mati")
toko.warning("kasir ditutup lebih awal")

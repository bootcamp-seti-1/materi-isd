import { useEffect, useRef, useState } from "react";
import {
  batalkanPesanan,
  createMenu,
  createOrder,
  getMenus,
  getOrders,
} from "./api.js";

const formMenuAwal = {
  name: "",
  category: "makanan",
  price: "",
  stock: "0",
};

const formatRupiah = (harga) =>
  `Rp${new Intl.NumberFormat("id-ID").format(harga)}`;

const pesanKesalahan = (kesalahan) =>
  kesalahan instanceof Error
    ? kesalahan.message
    : "Terjadi kesalahan. Silakan coba lagi.";

export default function App() {
  const [menus, setMenus] = useState([]);
  const [kategori, setKategori] = useState("");
  const [sedangMemuat, setSedangMemuat] = useState(true);
  const [orders, setOrders] = useState([]);
  const [sedangMemuatPesanan, setSedangMemuatPesanan] = useState(true);
  const [error, setError] = useState("");
  const [suksesPesanan, setSuksesPesanan] = useState("");
  const [suksesMenu, setSuksesMenu] = useState("");
  const [jumlahPerMenu, setJumlahPerMenu] = useState({});
  const [menuSedangDipesan, setMenuSedangDipesan] = useState(() => new Set());
  const [pesananSedangDibatalkan, setPesananSedangDibatalkan] = useState(
    () => new Set(),
  );
  const [formMenu, setFormMenu] = useState(formMenuAwal);
  const [sedangMenyimpanMenu, setSedangMenyimpanMenu] = useState(false);

  const pesananDalamProses = useRef(new Set());
  const pembatalanDalamProses = useRef(new Set());
  const penyimpananMenuDalamProses = useRef(false);
  const versiPermintaanPesanan = useRef(0);

  useEffect(() => {
    let masihAktif = true;

    async function muatMenu() {
      setSedangMemuat(true);
      setError("");
      setMenus([]);

      try {
        const data = await getMenus(kategori);
        if (masihAktif) {
          setMenus(data);
        }
      } catch (kesalahan) {
        if (masihAktif) {
          setError(pesanKesalahan(kesalahan));
        }
      } finally {
        if (masihAktif) {
          setSedangMemuat(false);
        }
      }
    }

    void muatMenu();

    return () => {
      masihAktif = false;
    };
  }, [kategori]);

  useEffect(() => {
    let masihAktif = true;
    const versiSaatMulai = ++versiPermintaanPesanan.current;

    async function muatPesanan() {
      try {
        const data = await getOrders();
        if (masihAktif && versiSaatMulai === versiPermintaanPesanan.current) {
          setOrders(data);
        }
      } catch (kesalahan) {
        if (masihAktif && versiSaatMulai === versiPermintaanPesanan.current) {
          setError(pesanKesalahan(kesalahan));
        }
      } finally {
        if (masihAktif) {
          setSedangMemuatPesanan(false);
        }
      }
    }

    void muatPesanan();

    return () => {
      masihAktif = false;
    };
  }, []);

  async function handlePesan(menu) {
    if (menu.stock === 0 || pesananDalamProses.current.has(menu.id)) {
      return;
    }

    const jumlah = Number(jumlahPerMenu[menu.id] ?? "1");
    const pesananAktif = new Set(pesananDalamProses.current);
    pesananAktif.add(menu.id);
    pesananDalamProses.current = pesananAktif;
    setMenuSedangDipesan(pesananAktif);
    setError("");
    setSuksesPesanan("");
    setSuksesMenu("");

    try {
      const pesananBaru = await createOrder(menu.id, jumlah);
      versiPermintaanPesanan.current += 1;
      setOrders((pesananLama) => [...pesananLama, pesananBaru]);
      setMenus((menuLama) =>
        menuLama.map((item) =>
          item.id === pesananBaru.menu_id
            ? { ...item, stock: item.stock - pesananBaru.qty }
            : item,
        ),
      );
      setSuksesPesanan(
        `Pesanan berhasil. Total: ${formatRupiah(pesananBaru.total)}`,
      );
    } catch (kesalahan) {
      setError(pesanKesalahan(kesalahan));
    } finally {
      const pesananSelesai = new Set(pesananDalamProses.current);
      pesananSelesai.delete(menu.id);
      pesananDalamProses.current = pesananSelesai;
      setMenuSedangDipesan(pesananSelesai);
    }
  }

  async function handleBatalkanPesanan(id) {
    if (pembatalanDalamProses.current.has(id)) {
      return;
    }

    const pembatalanAktif = new Set(pembatalanDalamProses.current);
    pembatalanAktif.add(id);
    pembatalanDalamProses.current = pembatalanAktif;
    setPesananSedangDibatalkan(pembatalanAktif);
    setError("");
    setSuksesPesanan("");
    setSuksesMenu("");

    try {
      const pesananDibatalkan = await batalkanPesanan(id);
      versiPermintaanPesanan.current += 1;
      setOrders((pesananLama) =>
        pesananLama.map((pesanan) =>
          pesanan.id === pesananDibatalkan.id ? pesananDibatalkan : pesanan,
        ),
      );
      setMenus((menuLama) =>
        menuLama.map((menu) =>
          menu.id === pesananDibatalkan.menu_id
            ? { ...menu, stock: menu.stock + pesananDibatalkan.qty }
            : menu,
        ),
      );
    } catch (kesalahan) {
      setError(pesanKesalahan(kesalahan));
    } finally {
      const pembatalanSelesai = new Set(pembatalanDalamProses.current);
      pembatalanSelesai.delete(id);
      pembatalanDalamProses.current = pembatalanSelesai;
      setPesananSedangDibatalkan(pembatalanSelesai);
    }
  }

  async function handleTambahMenu(event) {
    event.preventDefault();
    if (penyimpananMenuDalamProses.current) {
      return;
    }

    penyimpananMenuDalamProses.current = true;
    setSedangMenyimpanMenu(true);
    setError("");
    setSuksesPesanan("");
    setSuksesMenu("");

    try {
      const menuBaru = await createMenu({
        name: formMenu.name,
        category: formMenu.category,
        price: Number(formMenu.price),
        stock: Number(formMenu.stock),
      });

      setMenus((menuLama) => [...menuLama, menuBaru]);
      setKategori("");
      setFormMenu(formMenuAwal);
      setSuksesMenu("Menu berhasil ditambahkan.");
    } catch (kesalahan) {
      setError(pesanKesalahan(kesalahan));
    } finally {
      penyimpananMenuDalamProses.current = false;
      setSedangMenyimpanMenu(false);
    }
  }

  return (
    <main>
      <h1>Kantin Sekolah</h1>

      <label htmlFor="filter-kategori">Pilih kategori menu:</label>{" "}
      <select
        id="filter-kategori"
        data-testid="filter-kategori"
        value={kategori}
        onChange={(event) => {
          setKategori(event.target.value);
          setSuksesPesanan("");
          setSuksesMenu("");
        }}
      >
        <option value="">Semua</option>
        <option value="makanan">Makanan</option>
        <option value="minuman">Minuman</option>
      </select>

      {error && (
        <p className="error" data-testid="error" role="alert">
          {error}
        </p>
      )}

      {suksesPesanan && (
        <p className="sukses" data-testid="pesanan-sukses" role="status">
          {suksesPesanan}
        </p>
      )}

      {suksesMenu && (
        <p className="sukses" role="status">
          {suksesMenu}
        </p>
      )}

      {sedangMemuat && <p data-testid="memuat">Memuat menu...</p>}

      {!sedangMemuat && !error && menus.length === 0 && (
        <p data-testid="kosong">Belum ada menu.</p>
      )}

      {!sedangMemuat && menus.length > 0 && (
        <section aria-label="Daftar menu">
          {menus.map((menu) => (
            <article
              className="kartu"
              data-testid={`menu-${menu.id}`}
              key={menu.id}
            >
              <span className="nama" data-testid={`menu-${menu.id}-nama`}>
                {menu.name}
              </span>
              <span data-testid={`menu-${menu.id}-harga`}>
                {formatRupiah(menu.price)}
              </span>
              <span data-testid={`menu-${menu.id}-stok`}>
                {menu.stock === 0 ? "Habis" : `Stok: ${menu.stock}`}
              </span>
              <label>
                Jumlah
                <input
                  type="number"
                  min="1"
                  max="10"
                  step="1"
                  data-testid={`menu-${menu.id}-qty`}
                  aria-label={`Jumlah ${menu.name}`}
                  value={jumlahPerMenu[menu.id] ?? "1"}
                  onChange={(event) =>
                    setJumlahPerMenu((jumlahLama) => ({
                      ...jumlahLama,
                      [menu.id]: event.target.value,
                    }))
                  }
                />
              </label>
              <button
                type="button"
                data-testid={`menu-${menu.id}-pesan`}
                disabled={
                  menu.stock === 0 || menuSedangDipesan.has(menu.id)
                }
                onClick={() => void handlePesan(menu)}
              >
                {menuSedangDipesan.has(menu.id) ? "Memesan..." : "Pesan"}
              </button>
            </article>
          ))}
        </section>
      )}

      <section aria-labelledby="judul-pesanan">
        <h2 id="judul-pesanan">Daftar Pesanan</h2>
        {sedangMemuatPesanan && <p>Memuat pesanan...</p>}
        {!sedangMemuatPesanan && orders.length === 0 && (
          <p>Belum ada pesanan.</p>
        )}
        <div data-testid="daftar-pesanan">
          {orders.map((pesanan) => (
            <article
              className="kartu"
              data-testid={`pesanan-${pesanan.id}`}
              key={pesanan.id}
            >
              <span>
                Pesanan #{pesanan.id}: {formatRupiah(pesanan.total)}
              </span>
              <span data-testid={`pesanan-${pesanan.id}-status`}>
                {pesanan.status}
              </span>
              {pesanan.status === "baru" && (
                <button
                  type="button"
                  data-testid={`pesanan-${pesanan.id}-batal`}
                  disabled={pesananSedangDibatalkan.has(pesanan.id)}
                  onClick={() => void handleBatalkanPesanan(pesanan.id)}
                >
                  {pesananSedangDibatalkan.has(pesanan.id)
                    ? "Membatalkan..."
                    : "Batal"}
                </button>
              )}
            </article>
          ))}
        </div>
      </section>

      <section aria-labelledby="judul-menu-baru">
        <h2 id="judul-menu-baru">Tambah Menu</h2>
        <form noValidate onSubmit={handleTambahMenu}>
          <label htmlFor="form-nama">Nama menu</label>
          <input
            id="form-nama"
            data-testid="form-nama"
            type="text"
            minLength="3"
            maxLength="50"
            required
            value={formMenu.name}
            onChange={(event) =>
              setFormMenu((formLama) => ({
                ...formLama,
                name: event.target.value,
              }))
            }
          />

          <label htmlFor="form-kategori">Kategori</label>
          <select
            id="form-kategori"
            data-testid="form-kategori"
            value={formMenu.category}
            onChange={(event) =>
              setFormMenu((formLama) => ({
                ...formLama,
                category: event.target.value,
              }))
            }
          >
            <option value="makanan">Makanan</option>
            <option value="minuman">Minuman</option>
          </select>

          <label htmlFor="form-harga">Harga</label>
          <input
            id="form-harga"
            data-testid="form-harga"
            type="number"
            min="1000"
            max="50000"
            step="500"
            required
            value={formMenu.price}
            onChange={(event) =>
              setFormMenu((formLama) => ({
                ...formLama,
                price: event.target.value,
              }))
            }
          />

          <label htmlFor="form-stok">Stok</label>
          <input
            id="form-stok"
            data-testid="form-stok"
            type="number"
            min="0"
            max="200"
            step="1"
            required
            value={formMenu.stock}
            onChange={(event) =>
              setFormMenu((formLama) => ({
                ...formLama,
                stock: event.target.value,
              }))
            }
          />

          <button
            type="submit"
            data-testid="form-simpan"
            disabled={sedangMenyimpanMenu}
          >
            {sedangMenyimpanMenu ? "Menyimpan..." : "Simpan"}
          </button>
        </form>
      </section>
    </main>
  );
}

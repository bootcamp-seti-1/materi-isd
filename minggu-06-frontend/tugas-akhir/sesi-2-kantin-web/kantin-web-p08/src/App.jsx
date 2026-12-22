import { useEffect, useRef, useState } from "react";
import {
  batalkanPesanan,
  createMenu,
  createOrder,
  getMenus,
  getOrders,
} from "./api";
import "./App.css";

const formatRupiah = (nilai) =>
  `Rp${new Intl.NumberFormat("id-ID").format(nilai)}`;

const formAwal = {
  name: "",
  category: "makanan",
  price: "",
  stock: "",
};

export default function App() {
  const [menus, setMenus] = useState([]);
  const [menuCatalog, setMenuCatalog] = useState([]);
  const [orders, setOrders] = useState([]);
  const [category, setCategory] = useState("");
  const [quantities, setQuantities] = useState({});
  const [newMenu, setNewMenu] = useState(formAwal);
  const [loadingMenus, setLoadingMenus] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState("");
  const [savingMenu, setSavingMenu] = useState(false);
  const [busyOrders, setBusyOrders] = useState([]);
  const busyOrdersRef = useRef(new Set());

  useEffect(() => {
    let active = true;

    getMenus(category || undefined)
      .then((data) => {
        setMenuCatalog((current) => gabungMenu(current, data));
        if (active) setMenus(data);
      })
      .catch((requestError) => {
        if (active) {
          setError({ message: requestError.message, scope: "menu" });
        }
      })
      .finally(() => {
        if (active) setLoadingMenus(false);
      });

    return () => {
      active = false;
    };
  }, [category]);

  useEffect(() => {
    let active = true;
    getOrders()
      .then((data) => {
        if (active) setOrders(data);
      })
      .catch((requestError) => {
        if (active) {
          setError({ message: requestError.message, scope: "menu" });
        }
      });

    return () => {
      active = false;
    };
  }, []);

  function mulaiAksi() {
    setError(null);
    setSuccess("");
  }

  function ubahKategori(value) {
    setLoadingMenus(true);
    mulaiAksi();
    setCategory(value);
  }

  async function pesan(menu) {
    if (busyOrdersRef.current.has(menu.id) || menu.stock === 0) return;

    mulaiAksi();
    const waktuMulai = Date.now();
    busyOrdersRef.current.add(menu.id);
    setBusyOrders(Array.from(busyOrdersRef.current));

    try {
      const qty = Number(quantities[menu.id] ?? 1);
      const order = await createOrder(menu.id, qty);
      setMenus((current) =>
        current.map((item) =>
          item.id === menu.id ? { ...item, stock: item.stock - order.qty } : item,
        ),
      );
      setMenuCatalog((current) =>
        current.map((item) =>
          item.id === menu.id ? { ...item, stock: item.stock - order.qty } : item,
        ),
      );
      setOrders((current) => [...current, order]);
      setSuccess(`Pesanan berhasil. Total: ${formatRupiah(order.total)}`);
    } catch (requestError) {
      setError({ message: requestError.message, scope: "menu" });
    } finally {
      const sisaWaktu = 1000 - (Date.now() - waktuMulai);
      if (sisaWaktu > 0) {
        await new Promise((resolve) => setTimeout(resolve, sisaWaktu));
      }
      busyOrdersRef.current.delete(menu.id);
      setBusyOrders(Array.from(busyOrdersRef.current));
    }
  }

  async function batalkan(order) {
    mulaiAksi();
    try {
      const updatedOrder = await batalkanPesanan(order.id);
      setOrders((current) =>
        current.map((item) => (item.id === order.id ? updatedOrder : item)),
      );
      setMenus((current) =>
        current.map((menu) =>
          menu.id === updatedOrder.menu_id
            ? { ...menu, stock: menu.stock + updatedOrder.qty }
            : menu,
        ),
      );
      setMenuCatalog((current) =>
        current.map((menu) =>
          menu.id === updatedOrder.menu_id
            ? { ...menu, stock: menu.stock + updatedOrder.qty }
            : menu,
        ),
      );
    } catch (requestError) {
      setError({ message: requestError.message, scope: "menu" });
    }
  }

  async function simpanMenu(event) {
    event.preventDefault();
    mulaiAksi();
    setSavingMenu(true);

    try {
      const createdMenu = await createMenu({
        name: newMenu.name,
        category: newMenu.category,
        price: Number(newMenu.price),
        stock: Number(newMenu.stock),
      });
      setMenuCatalog((current) => gabungMenu(current, [createdMenu]));
      if (!category || category === createdMenu.category) {
        setMenus((current) => gabungMenu(current, [createdMenu]));
      }
      setNewMenu(formAwal);
    } catch (requestError) {
      setError({ message: requestError.message, scope: "add-menu" });
    } finally {
      setSavingMenu(false);
    }
  }

  return (
    <main>
      <h1>Kantin Sekolah</h1>

      <section aria-labelledby="menu-heading">
        <h2 id="menu-heading">Menu</h2>
        <label>
          Kategori{" "}
          <select
            data-testid="filter-kategori"
            value={category}
            onChange={(event) => ubahKategori(event.target.value)}
          >
            <option value="">Semua</option>
            <option value="makanan">Makanan</option>
            <option value="minuman">Minuman</option>
          </select>
        </label>

        {loadingMenus && <p data-testid="memuat">Memuat menu…</p>}
        {error?.scope === "menu" && (
          <p className="error" data-testid="error" role="alert">
            {error.message}
          </p>
        )}
        {success && (
          <p className="sukses" data-testid="pesanan-sukses" role="status">
            {success}
          </p>
        )}

        {!loadingMenus &&
          menus.length === 0 &&
          (!error || error.scope === "add-menu") && (
          <p data-testid="kosong">Belum ada menu.</p>
        )}

        <ul>
          {menus.map((menu) => (
            <li className="kartu" data-testid={`menu-${menu.id}`} key={menu.id}>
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
                Jumlah{" "}
                <input
                  data-testid={`menu-${menu.id}-qty`}
                  type="number"
                  min="1"
                  max="10"
                  value={quantities[menu.id] ?? 1}
                  onChange={(event) =>
                    setQuantities((current) => ({
                      ...current,
                      [menu.id]: event.target.value,
                    }))
                  }
                />
              </label>
              <button
                data-testid={`menu-${menu.id}-pesan`}
                type="button"
                disabled={menu.stock === 0 || busyOrders.includes(menu.id)}
                onClick={() => pesan(menu)}
              >
                {busyOrders.includes(menu.id) ? "Mengirim…" : "Pesan"}
              </button>
            </li>
          ))}
        </ul>
      </section>

      <section aria-labelledby="orders-heading">
        <h2 id="orders-heading">Daftar Pesanan</h2>
        <ul data-testid="daftar-pesanan">
          {orders.map((order) => (
            <li data-testid={`pesanan-${order.id}`} key={order.id}>
              <span>{namaMenu(menuCatalog, order.menu_id)}</span>
              {" "}
              <span>{order.qty} ×</span>
              {" "}
              <span>{formatRupiah(order.total)}</span>
              {" "}
              <span data-testid={`pesanan-${order.id}-status`}>
                {order.status}
              </span>
              {" "}
              {order.status === "baru" && (
                <button
                  data-testid={`pesanan-${order.id}-batal`}
                  type="button"
                  onClick={() => batalkan(order)}
                >
                  Batal
                </button>
              )}
            </li>
          ))}
        </ul>
      </section>

      <section aria-labelledby="add-menu-heading">
        <h2 id="add-menu-heading">Tambah Menu</h2>
        <form onSubmit={simpanMenu}>
          <label>
            Nama{" "}
            <input
              data-testid="form-nama"
              type="text"
              required
              value={newMenu.name}
              onChange={(event) =>
                setNewMenu((current) => ({ ...current, name: event.target.value }))
              }
            />
          </label>
          <label>
            {" "}Kategori{" "}
            <select
              data-testid="form-kategori"
              value={newMenu.category}
              onChange={(event) =>
                setNewMenu((current) => ({
                  ...current,
                  category: event.target.value,
                }))
              }
            >
              <option value="makanan">Makanan</option>
              <option value="minuman">Minuman</option>
            </select>
          </label>
          <label>
            {" "}Harga{" "}
            <input
              data-testid="form-harga"
              type="number"
              min="1000"
              max="50000"
              step="500"
              required
              value={newMenu.price}
              onChange={(event) =>
                setNewMenu((current) => ({ ...current, price: event.target.value }))
              }
            />
          </label>
          <label>
            {" "}Stok{" "}
            <input
              data-testid="form-stok"
              type="number"
              min="0"
              max="200"
              required
              value={newMenu.stock}
              onChange={(event) =>
                setNewMenu((current) => ({ ...current, stock: event.target.value }))
              }
            />
          </label>
          {" "}
          <button data-testid="form-simpan" type="submit" disabled={savingMenu}>
            {savingMenu ? "Menyimpan…" : "Simpan"}
          </button>
        </form>
        {error?.scope === "add-menu" && (
          <p className="error" data-testid="error" role="alert">
            {error.message}
          </p>
        )}
      </section>
    </main>
  );
}

function namaMenu(menus, menuId) {
  return menus.find((menu) => menu.id === menuId)?.name ?? `Menu ${menuId}`;
}

function gabungMenu(menus, incomingMenus) {
  const byId = new Map(menus.map((menu) => [menu.id, menu]));
  incomingMenus.forEach((menu) => {
    byId.set(menu.id, { ...byId.get(menu.id), ...menu });
  });
  return Array.from(byId.values());
}

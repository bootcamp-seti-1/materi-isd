import { useEffect, useState } from "react";
import {
  batalkanPesanan,
  createMenu,
  createOrder,
  getMenus,
  getOrders,
} from "./api";

function formatRupiah(amount) {
  const num = Number(amount) || 0;
  return `Rp${num.toLocaleString("id-ID")}`;
}

export default function App() {
  const [category, setCategory] = useState("");
  const [menus, setMenus] = useState([]);
  const [loadingMenus, setLoadingMenus] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [successMsg, setSuccessMsg] = useState("");

  const [quantities, setQuantities] = useState({});
  const [submittingOrderId, setSubmittingOrderId] = useState(null);

  const [orders, setOrders] = useState([]);
  const [cancellingOrderId, setCancellingOrderId] = useState(null);

  const [name, setName] = useState("");
  const [formCategory, setFormCategory] = useState("makanan");
  const [price, setPrice] = useState("");
  const [stock, setStock] = useState("");
  const [savingMenu, setSavingMenu] = useState(false);

  async function loadMenus(selectedCategory = category) {
    setLoadingMenus(true);
    setErrorMsg("");
    try {
      const data = await getMenus(selectedCategory);
      setMenus(Array.isArray(data) ? data : []);
      setQuantities((prev) => {
        const next = { ...prev };
        for (const item of data || []) {
          if (next[item.id] === undefined) {
            next[item.id] = 1;
          }
        }
        return next;
      });
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setLoadingMenus(false);
    }
  }

  async function loadOrders() {
    try {
      const data = await getOrders();
      setOrders(Array.isArray(data) ? data : []);
    } catch (err) {
      setErrorMsg(err.message);
    }
  }

  useEffect(() => {
    loadMenus(category);
    loadOrders();
  }, [category]);

  function handleQtyChange(menuId, value) {
    if (value === "") {
      setQuantities((prev) => ({
        ...prev,
        [menuId]: "",
      }));
      return;
    }

    const parsed = Number(value);
    setQuantities((prev) => ({
      ...prev,
      [menuId]: Number.isNaN(parsed) ? 1 : parsed,
    }));
  }

  async function handleOrder(menu) {
    if (submittingOrderId === menu.id) return;
    setErrorMsg("");
    setSuccessMsg("");
    setSubmittingOrderId(menu.id);

    const qty = Number(quantities[menu.id] ?? 1);
    try {
      const created = await createOrder(menu.id, qty);
      const total = created?.total ?? created?.total_price ?? menu.price * qty;
      setSuccessMsg(`Pesanan berhasil! Total: ${formatRupiah(total)}`);
      await Promise.all([loadMenus(category), loadOrders()]);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setSubmittingOrderId(null);
    }
  }

  async function handleCancelOrder(orderId) {
    if (cancellingOrderId === orderId) return;
    setErrorMsg("");
    setCancellingOrderId(orderId);
    try {
      await batalkanPesanan(orderId);
      await Promise.all([loadMenus(category), loadOrders()]);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setCancellingOrderId(null);
    }
  }

  async function handleCreateMenu(e) {
    e.preventDefault();
    if (savingMenu) return;
    setErrorMsg("");
    setSavingMenu(true);
    try {
      await createMenu({
        name: name.trim(),
        category: formCategory,
        price: Number(price),
        stock: Number(stock),
      });
      setName("");
      setFormCategory("makanan");
      setPrice("");
      setStock("");
      await loadMenus(category);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setSavingMenu(false);
    }
  }

  return (
    <main>
      <h1>Kantin Sekolah</h1>

      {errorMsg && <div data-testid="error">{errorMsg}</div>}
      {successMsg && <div data-testid="pesanan-sukses">{successMsg}</div>}

      <section>
        <h2>Daftar Menu</h2>
        <label htmlFor="filter-kategori">Kategori: </label>
        <select
          id="filter-kategori"
          data-testid="filter-kategori"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
        >
          <option value="">Semua</option>
          <option value="makanan">Makanan</option>
          <option value="minuman">Minuman</option>
        </select>

        {loadingMenus && <p data-testid="memuat">Memuat daftar menu...</p>}

        {!loadingMenus && menus.length === 0 && (
          <p data-testid="kosong">Belum ada menu.</p>
        )}

        {!loadingMenus && menus.length > 0 && (
          <ul>
            {menus.map((menu) => {
              const isOutOfStock = Number(menu.stock) <= 0;
              const isSubmitting = submittingOrderId === menu.id;
              const qtyValue = quantities[menu.id] ?? 1;

              return (
                <li key={menu.id} data-testid={`menu-${menu.id}`}>
                  <span data-testid={`menu-${menu.id}-nama`}>{menu.name}</span>{" "}
                  -{" "}
                  <span data-testid={`menu-${menu.id}-harga`}>
                    {formatRupiah(menu.price)}
                  </span>{" "}
                  -{" "}
                  <span data-testid={`menu-${menu.id}-stok`}>
                    {isOutOfStock ? "Habis" : `Stok: ${menu.stock}`}
                  </span>

                  <input
                    type="number"
                    data-testid={`menu-${menu.id}-qty`}
                    value={qtyValue}
                    onChange={(e) => handleQtyChange(menu.id, e.target.value)}
                    disabled={isOutOfStock || isSubmitting}
                  />

                  <button
                    type="button"
                    data-testid={`menu-${menu.id}-pesan`}
                    onClick={() => handleOrder(menu)}
                    disabled={isOutOfStock || isSubmitting}
                  >
                    Pesan
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </section>

      <section>
        <h2>Daftar Pesanan</h2>
        <ul data-testid="daftar-pesanan">
          {orders.map((order) => {
            const orderTotal = order.total ?? order.total_price ?? 0;
            const isBaru = order.status === "baru";
            const isCancelling = cancellingOrderId === order.id;

            return (
              <li key={order.id} data-testid={`pesanan-${order.id}`}>
                <span>
                  Pesanan #{order.id} - {formatRupiah(orderTotal)}
                </span>{" "}
                <span data-testid={`pesanan-${order.id}-status`}>
                  {order.status}
                </span>
                {isBaru && (
                  <button
                    type="button"
                    data-testid={`pesanan-${order.id}-batal`}
                    onClick={() => handleCancelOrder(order.id)}
                    disabled={isCancelling}
                  >
                    Batal
                  </button>
                )}
              </li>
            );
          })}
        </ul>
      </section>

      <section>
        <h2>Tambah Menu</h2>
        <form onSubmit={handleCreateMenu}>
          <div>
            <label htmlFor="form-nama">Nama Menu</label>
            <input
              id="form-nama"
              type="text"
              data-testid="form-nama"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>

          <div>
            <label htmlFor="form-kategori">Kategori</label>
            <select
              id="form-kategori"
              data-testid="form-kategori"
              value={formCategory}
              onChange={(e) => setFormCategory(e.target.value)}
            >
              <option value="makanan">makanan</option>
              <option value="minuman">minuman</option>
            </select>
          </div>

          <div>
            <label htmlFor="form-harga">Harga</label>
            <input
              id="form-harga"
              type="number"
              data-testid="form-harga"
              value={price}
              onChange={(e) => setPrice(e.target.value)}
            />
          </div>

          <div>
            <label htmlFor="form-stok">Stok</label>
            <input
              id="form-stok"
              type="number"
              data-testid="form-stok"
              value={stock}
              onChange={(e) => setStock(e.target.value)}
            />
          </div>

          <button
            type="submit"
            data-testid="form-simpan"
            disabled={savingMenu}
          >
            Simpan
          </button>
        </form>
      </section>
    </main>
  );
}
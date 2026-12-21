import { useEffect, useRef, useState } from "react";
import {
  batalkanPesanan,
  createMenu,
  createOrder,
  getMenus,
  getOrders,
} from "./api";

const rupiah = (nilai) =>
  new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    maximumFractionDigits: 0
  }).format(Number(nilai));

export default function App() {
  const [kategori, setKategori] = useState("");
  const [menus, setMenus] = useState([]);
  const [orders, setOrders] = useState([]);
  const [quantities, setQuantities] = useState({});
  const [memuatMenu, setMemuatMenu] = useState(true);
  const [error, setError] = useState("");
  const [pesananSukses, setPesananSukses] = useState("");
  const [busyOrder, setBusyOrder] = useState(new Set());
  const [busyCancel, setBusyCancel] = useState(new Set());
  const busyOrderRef = useRef(new Set());
  const busyCancelRef = useRef(new Set());
  const busyFormRef = useRef(false);
  const [form, setForm] = useState({
    name: "",
    category: "makanan",
    price: "",
    stock: "",
  });
  const [busyForm, setBusyForm] = useState(false);

  async function muatMenu(category = kategori) {
    setMemuatMenu(true);
    setError("");
    try {
      const data = await getMenus(category);
      setMenus(data);
    } catch (e) {
      setError(e.message);
      setMenus([]);
    } finally {
      setMemuatMenu(false);
    }
  }

  async function muatPesanan() {
    try {
      setOrders(await getOrders());
    } catch (e) {
      setError(e.message);
    }
  }

  useEffect(() => {
    muatMenu("");
    muatPesanan();
  }, []);

  async function ubahKategori(e) {
    const value = e.target.value;
    setKategori(value);
    await muatMenu(value);
  }

  async function pesan(menuId) {
    if (busyOrderRef.current.has(menuId)) return;

    busyOrderRef.current.add(menuId);
    setError("");
    setPesananSukses("");
    setBusyOrder((lama) => new Set(lama).add(menuId));
    const qty = Number(quantities[menuId] ?? 1);

    try {
      const pesanan = await createOrder(menuId, qty);
      setPesananSukses(`Pesanan berhasil. Total: ${rupiah(pesanan.total)}`);
      await Promise.all([muatMenu(kategori), muatPesanan()]);
    } catch (e) {
      setError(e.message);
    } finally {
      busyOrderRef.current.delete(menuId);
      setBusyOrder((lama) => {
        const baru = new Set(lama);
        baru.delete(menuId);
        return baru;
      });
    }
  }

  async function batalkan(id) {
    if (busyCancelRef.current.has(id)) return;

    busyCancelRef.current.add(id);
    setError("");
    setPesananSukses("");
    setBusyCancel((lama) => new Set(lama).add(id));
    try {
      await batalkanPesanan(id);
      await Promise.all([muatMenu(kategori), muatPesanan()]);
    } catch (e) {
      setError(e.message);
    } finally {
      busyCancelRef.current.delete(id);
      setBusyCancel((lama) => {
        const baru = new Set(lama);
        baru.delete(id);
        return baru;
      });
    }
  }

  async function simpanMenu(e) {
    e.preventDefault();
    if (busyFormRef.current) return;

    busyFormRef.current = true;
    setError("");
    setPesananSukses("");
    setBusyForm(true);
    try {
      await createMenu({
        name: form.name,
        category: form.category,
        price: Number(form.price),
        stock: Number(form.stock),
      });
      setForm({ name: "", category: "makanan", price: "", stock: "" });
      await muatMenu(kategori);
    } catch (e) {
      setError(e.message);
    } finally {
      busyFormRef.current = false;
      setBusyForm(false);
    }
  }

  return (
    <main>
      <header className="hero">
        <div className="hero-mark" aria-hidden="true">KS</div>
        <div>
          <p className="eyebrow">KANTIN SD HARAPAN</p>
          <h1>Kantin Sekolah</h1>
          <p className="hero-copy">Makan enak, semangat belajar!</p>
        </div>
      </header>

      <section className="menu-section">
        <div className="section-heading">
          <div>
            <p className="eyebrow">PILIHAN HARI INI</p>
            <h2>Menu kantin</h2>
          </div>
          <label className="filter-control" htmlFor="filter-kategori">
            <span>Kategori</span>
        <select
          id="filter-kategori"
          data-testid="filter-kategori"
          value={kategori}
          onChange={ubahKategori}
        >
          <option value="">Semua</option>
          <option value="makanan">Makanan</option>
          <option value="minuman">Minuman</option>
        </select>
          </label>
        </div>

      {error && <div className="error" data-testid="error">{error}</div>}
      {pesananSukses && (
        <div className="sukses" data-testid="pesanan-sukses">
          {pesananSukses}
        </div>
      )}

      {memuatMenu ? (
        <p className="state-message" data-testid="memuat">Memuat menu...</p>
      ) : menus.length === 0 ? (
        <p className="state-message" data-testid="kosong">Belum ada menu.</p>
      ) : (
        <div className="menu-grid">
          {menus.map((menu) => (
            <div className="kartu" key={menu.id} data-testid={`menu-${menu.id}`}>
              <div className="menu-card-top">
                <span className="menu-icon" aria-hidden="true">
                  {menu.category === "makanan" ? "M" : "D"}
                </span>
                <span className={`stock-badge ${menu.stock === 0 ? "out-of-stock" : ""}`} data-testid={`menu-${menu.id}-stok`}>
                {menu.stock === 0 ? "Habis" : `Stok: ${menu.stock}`}
              </span>
              </div>
              <div className="menu-card-info">
                <span className="nama" data-testid={`menu-${menu.id}-nama`}>
                  {menu.name}
                </span>
                <span className="menu-price" data-testid={`menu-${menu.id}-harga`}>
                  {rupiah(menu.price)}
                </span>
              </div>
              <div className="order-controls">
                <label className="quantity-control">
                  <span>Jumlah</span>
                  <input
                    type="number"
                    min="1"
                    max="10"
                    value={quantities[menu.id] ?? 1}
                    onChange={(e) =>
                      setQuantities((lama) => ({
                        ...lama,
                        [menu.id]: e.target.value,
                      }))
                    }
                    data-testid={`menu-${menu.id}-qty`}
                  />
                </label>
                <button
                  type="button"
                  disabled={menu.stock === 0 || busyOrder.has(menu.id)}
                  onClick={() => pesan(menu.id)}
                  data-testid={`menu-${menu.id}-pesan`}
                >
                  {busyOrder.has(menu.id) ? "Mengirim..." : "Pesan"}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
      </section>

      <section className="secondary-section">
        <div className="section-heading">
          <div>
            <p className="eyebrow">RIWAYAT TRANSAKSI</p>
            <h2>Daftar Pesanan</h2>
          </div>
        </div>
        <div className="order-list" data-testid="daftar-pesanan">
          {orders.map((order) => (
            <div className="kartu order-card" key={order.id} data-testid={`pesanan-${order.id}`}>
              <div>
                <span className="order-number">Pesanan #{order.id}</span>
                <span className="order-total">{rupiah(order.total)}</span>
              </div>
              <span className={`status-badge ${order.status === "batal" ? "cancelled" : ""}`} data-testid={`pesanan-${order.id}-status`}>{order.status}</span>
              {order.status === "baru" && (
                <button
                  type="button"
                  disabled={busyCancel.has(order.id)}
                  onClick={() => batalkan(order.id)}
                  data-testid={`pesanan-${order.id}-batal`}
                >
                  Batal
                </button>
              )}
            </div>
          ))}
        </div>
      </section>

      <section className="secondary-section add-menu-section">
        <div className="section-heading">
          <div>
            <p className="eyebrow">KELOLA KANTIN</p>
            <h2>Tambah Menu</h2>
          </div>
        </div>
        <form onSubmit={simpanMenu} className="kartu menu-form">
          <input
            type="text"
            placeholder="Nama menu"
            aria-label="Nama menu"
            value={form.name}
            onChange={(e) => setForm((lama) => ({ ...lama, name: e.target.value }))}
            data-testid="form-nama"
          />
          <select
            aria-label="Kategori menu"
            value={form.category}
            onChange={(e) => setForm((lama) => ({ ...lama, category: e.target.value }))}
            data-testid="form-kategori"
          >
            <option value="makanan">Makanan</option>
            <option value="minuman">Minuman</option>
          </select>
          <input
            type="number"
            placeholder="Harga"
            aria-label="Harga"
            value={form.price}
            onChange={(e) => setForm((lama) => ({ ...lama, price: e.target.value }))}
            data-testid="form-harga"
          />
          <input
            type="number"
            placeholder="Stok"
            aria-label="Stok"
            value={form.stock}
            onChange={(e) => setForm((lama) => ({ ...lama, stock: e.target.value }))}
            data-testid="form-stok"
          />
          <button type="submit" disabled={busyForm} data-testid="form-simpan">
            {busyForm ? "Menyimpan..." : "Simpan Menu"}
          </button>
        </form>
      </section>
    </main>
  );
}

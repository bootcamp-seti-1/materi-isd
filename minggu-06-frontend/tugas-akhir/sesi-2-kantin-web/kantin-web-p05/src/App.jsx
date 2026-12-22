// TODO: bangun halaman Kantin Sekolah sesuai README sesi 2.
// Aturan penamaan elemen (data-testid) ada di README. Penilaian otomatis mencarinya persis dengan nama itu.
// Contoh: <li data-testid="menu-1">...</li>

import { useEffect, useState } from "react";
import {
  getMenus,
  createOrder,
  getOrders,
  batalOrder,
  createMenu,
} from "./api";
// hapus: import "./App.css";

function rupiah(angka) {
  return "Rp" + Number(angka).toLocaleString("id-ID");
}

export default function App() {
  const [menus, setMenus] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [kategori, setKategori] = useState("");

  // qty per menu
  const [qty, setQty] = useState({});
  // id menu yang sedang dipesan (untuk disable tombol)
  const [memesanId, setMemesanId] = useState(null);
  const [sukses, setSukses] = useState(null);

  // orders
  const [orders, setOrders] = useState([]);
  const [membatalkanId, setMembatalkanId] = useState(null);

  // form tambah menu
  const [form, setForm] = useState({
    name: "",
    category: "makanan",
    price: "",
    stock: "",
  });
  const [menyimpan, setMenyimpan] = useState(false);

  function muatMenu() {
    setLoading(true);
    setError(null);
    getMenus({ category: kategori })
      .then((data) => {
        setMenus(data);
        // reset qty ke 1
        const q = {};
        data.forEach((m) => (q[m.id] = 1));
        setQty(q);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }

  function muatOrders() {
    getOrders()
      .then(setOrders)
      .catch((e) => setError(e.message));
  }

  useEffect(() => {
    muatMenu();
  }, [kategori]);

  useEffect(() => {
    muatOrders();
  }, []);

  async function pesan(id) {
    setError(null);
    setSukses(null);
    setMemesanId(id);
    const jumlah = Number(qty[id] ?? 1);
    try {
      const hasil = await createOrder({ menu_id: id, qty: jumlah });
      setSukses(`Pesanan berhasil! Total: ${rupiah(hasil.total)}`);
      muatMenu();
      muatOrders();
    } catch (e) {
      setError(e.message);
    } finally {
      setMemesanId(null);
    }
  }

  async function batalkan(id) {
    setError(null);
    setSukses(null);
    setMembatalkanId(id);
    try {
      await batalOrder(id);
      muatMenu();
      muatOrders();
    } catch (e) {
      setError(e.message);
    } finally {
      setMembatalkanId(null);
    }
  }

  async function simpanMenu(e) {
    e.preventDefault();
    setError(null);
    setSukses(null);
    setMenyimpan(true);
    try {
      await createMenu({
        name: form.name,
        category: form.category,
        price: Number(form.price),
        stock: Number(form.stock),
      });
      setForm({ name: "", category: "makanan", price: "", stock: "" });
      muatMenu();
    } catch (e) {
      setError(e.message);
    } finally {
      setMenyimpan(false);
    }
  }

  return (
    <main className="halaman">
      <h1>Kantin SD Harapan</h1>
      <p className="subjudul">Pesan makanan dan minuman</p>

      {error && (
        <p className="error" data-testid="error">
          ⚠ {error}
        </p>
      )}
      {sukses && (
        <p className="sukses" data-testid="pesanan-sukses">
          ✅ {sukses}
        </p>
      )}

      {/* Filter kategori */}
      <div className="bar">
        <label>
          Kategori:{" "}
          <select
            data-testid="filter-kategori"
            value={kategori}
            onChange={(e) => setKategori(e.target.value)}
          >
            <option value="">Semua</option>
            <option value="makanan">Makanan</option>
            <option value="minuman">Minuman</option>
          </select>
        </label>
      </div>

      {/* Daftar menu */}
      {loading && <p className="info" data-testid="memuat">Memuat…</p>}
      {!loading && !error && menus.length === 0 && (
        <p className="info" data-testid="kosong">Belum ada menu</p>
      )}
      {!loading && menus.length > 0 && (
        <ul className="daftar">
          {menus.map((m) => {
            const habis = m.stock === 0;
            return (
              <li key={m.id} className="task" data-testid={`menu-${m.id}`}>
                <div className="task-info">
                  <strong data-testid={`menu-${m.id}-nama`}>{m.name}</strong>
                  <small data-testid={`menu-${m.id}-harga`}>
                    {rupiah(m.price)}
                  </small>
                  <small data-testid={`menu-${m.id}-stok`}>
                    {habis ? "Habis" : `Stok: ${m.stock}`}
                  </small>
                </div>
                <input
                  type="number"
                  min="1"
                  max="10"
                  data-testid={`menu-${m.id}-qty`}
                  value={qty[m.id] ?? 1}
                  onChange={(e) =>
                    setQty({ ...qty, [m.id]: e.target.value })
                  }
                  disabled={habis}
                  style={{ width: "70px" }}
                />
                <button
                  data-testid={`menu-${m.id}-pesan`}
                  disabled={habis || memesanId !== null}
                  onClick={() => pesan(m.id)}
                >
                  {memesanId === m.id ? "Mengirim…" : "Pesan"}
                </button>
              </li>
            );
          })}
        </ul>
      )}

      {/* Form tambah menu */}
      <h2 style={{ marginTop: "24px" }}>Tambah Menu</h2>
      <form className="form" onSubmit={simpanMenu}>
        <input
          className="lebar"
          placeholder="Nama menu"
          data-testid="form-nama"
          value={form.name}
          onChange={(e) => setForm({ ...form, name: e.target.value })}
          required
        />
        <select
          data-testid="form-kategori"
          value={form.category}
          onChange={(e) => setForm({ ...form, category: e.target.value })}
        >
          <option value="makanan">Makanan</option>
          <option value="minuman">Minuman</option>
        </select>
        <input
          type="number"
          placeholder="Harga"
          data-testid="form-harga"
          value={form.price}
          onChange={(e) => setForm({ ...form, price: e.target.value })}
          required
        />
        <input
          type="number"
          placeholder="Stok"
          data-testid="form-stok"
          value={form.stock}
          onChange={(e) => setForm({ ...form, stock: e.target.value })}
          required
        />
        <button className="lebar" data-testid="form-simpan" disabled={menyimpan}>
          {menyimpan ? "Menyimpan…" : "Simpan"}
        </button>
      </form>

      {/* Daftar pesanan */}
      <h2 style={{ marginTop: "24px" }}>Daftar Pesanan</h2>
      <div className="daftar" data-testid="daftar-pesanan">
        {orders.length === 0 && <p className="info">Belum ada pesanan</p>}
        {orders.map((o) => (
          <div key={o.id} className="task" data-testid={`pesanan-${o.id}`}>
            <div className="task-info">
              <small>Pesanan #{o.id} — Total {rupiah(o.total)}</small>
              <small data-testid={`pesanan-${o.id}-status`}>
                {o.status}
              </small>
            </div>
            {o.status === "baru" && (
              <button
                className="hapus"
                data-testid={`pesanan-${o.id}-batal`}
                disabled={membatalkanId !== null}
                onClick={() => batalkan(o.id)}
              >
                {membatalkanId === o.id ? "Membatalkan…" : "Batal"}
              </button>
            )}
          </div>
        ))}
      </div>
    </main>
  );
}

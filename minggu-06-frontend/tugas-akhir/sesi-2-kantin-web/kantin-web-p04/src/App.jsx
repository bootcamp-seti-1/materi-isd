// TODO: bangun halaman Kantin Sekolah sesuai README sesi 2.
// Aturan penamaan elemen (data-testid) ada di README. Penilaian otomatis mencarinya persis dengan nama itu.
// Contoh: <li data-testid="menu-1">...</li>


import { useCallback, useEffect, useState } from "react";
import {
  getMenus, getOrders, createOrder, batalkanPesanan, createMenu,
} from "./api.js";
import { formatRupiah } from "./utils/format.js";
import FilterKategori from "./components/FilterKategori.jsx";
import MenuList from "./components/MenuList.jsx";
import OrderList from "./components/OrderList.jsx";
import MenuForm from "./components/MenuForm.jsx";

export default function App() {
  // ---- state menu ----
  const [kategori, setKategori] = useState("");
  const [menus, setMenus] = useState([]);
  const [memuat, setMemuat] = useState(false);

  // ---- state pesan global (error + sukses) ----
  const [error, setError] = useState("");
  const [sukses, setSukses] = useState("");

  // ---- state pesanan ----
  const [pesanan, setPesanan] = useState([]);
  const [sedangPesan, setSedangPesan] = useState({});   // { [menuId]: true }
  const [sedangBatal, setSedangBatal] = useState({});   // { [orderId]: true }

  // ---- loader ----
  const muatMenus = useCallback(async (kat) => {
    setMemuat(true);
    setError("");
    try {
      const data = await getMenus(kat);
      setMenus(data);
    } catch (e) {
      setMenus([]);
      setError(e.message);
    } finally {
      setMemuat(false);
    }
  }, []);

  const muatPesanan = useCallback(async () => {
    try {
      const data = await getOrders();
      setPesanan(data);
    } catch (e) {
      setError(e.message);
    }
  }, []);

  // ---- efek samping ----
  useEffect(() => { muatMenus(kategori); }, [kategori, muatMenus]);
  useEffect(() => { muatPesanan(); }, [muatPesanan]);

  // ---- aksi: pesan ----
  async function handlePesan(menuId, qty) {
    if (sedangPesan[menuId]) return;               // guard double click
    setSedangPesan((s) => ({ ...s, [menuId]: true }));
    setError("");
    setSukses("");
    try {
      const order = await createOrder(menuId, qty);
      setSukses(`Pesanan berhasil! Total: ${formatRupiah(order.total)}`);
      await Promise.all([muatMenus(kategori), muatPesanan()]);
    } catch (e) {
      setError(e.message);
    } finally {
      setSedangPesan((s) => {
        const n = { ...s };
        delete n[menuId];
        return n;
      });
    }
  }

  // ---- aksi: batal ----
  async function handleBatal(orderId) {
    if (sedangBatal[orderId]) return;
    setSedangBatal((s) => ({ ...s, [orderId]: true }));
    setError("");
    try {
      await batalkanPesanan(orderId);
      await Promise.all([muatMenus(kategori), muatPesanan()]);
    } catch (e) {
      setError(e.message);
    } finally {
      setSedangBatal((s) => {
        const n = { ...s };
        delete n[orderId];
        return n;
      });
    }
  }

  // ---- aksi: tambah menu ----
  async function handleTambahMenu(data) {
    setError("");
    try {
      await createMenu(data);
      await muatMenus(kategori);
      return true;
    } catch (e) {
      setError(e.message);
      return false;
    }
  }

  // ---- render ----
  return (
    <main>
      <h1>Kantin Sekolah</h1>

      {error && <div data-testid="error" className="error">{error}</div>}
      {sukses && <div data-testid="pesanan-sukses" className="sukses">{sukses}</div>}

      <FilterKategori value={kategori} onChange={setKategori} />

      {memuat && <p data-testid="memuat">Memuat menu…</p>}
      {!memuat && !error && menus.length === 0 && (
        <p data-testid="kosong">Belum ada menu.</p>
      )}
      {!memuat && menus.length > 0 && (
        <MenuList menus={menus} sedangPesan={sedangPesan} onPesan={handlePesan} />
      )}

      <h2>Daftar Pesanan</h2>
      <OrderList orders={pesanan} sedangBatal={sedangBatal} onBatal={handleBatal} />

      <h2>Tambah Menu</h2>
      <MenuForm onSubmit={handleTambahMenu} />
    </main>
  );
}
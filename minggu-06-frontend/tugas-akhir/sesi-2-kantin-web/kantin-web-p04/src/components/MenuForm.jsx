import { useState } from "react";

export default function MenuForm({ onSubmit }) {
  const [nama, setNama] = useState("");
  const [kategori, setKategori] = useState("makanan");
  const [harga, setHarga] = useState("");
  const [stok, setStok] = useState("");
  const [mengirim, setMengirim] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setMengirim(true);
    const ok = await onSubmit({
      name: nama,
      category: kategori,
      price: Number(harga),
      stock: Number(stok || 0),
    });
    if (ok) {
      // Reset form kalau sukses (requirement no.13)
      setNama("");
      setKategori("makanan");
      setHarga("");
      setStok("");
    }
    setMengirim(false);
  }

  return (
    <form onSubmit={handleSubmit} className="kartu">
      <input
        data-testid="form-nama"
        placeholder="Nama menu"
        value={nama}
        onChange={(e) => setNama(e.target.value)}
        required
      />
      <select
        data-testid="form-kategori"
        value={kategori}
        onChange={(e) => setKategori(e.target.value)}
      >
        <option value="makanan">Makanan</option>
        <option value="minuman">Minuman</option>
      </select>
      <input
        data-testid="form-harga"
        type="number"
        placeholder="Harga"
        value={harga}
        onChange={(e) => setHarga(e.target.value)}
        required
      />
      <input
        data-testid="form-stok"
        type="number"
        placeholder="Stok (opsional)"
        value={stok}
        onChange={(e) => setStok(e.target.value)}
      />
      <button data-testid="form-simpan" type="submit" disabled={mengirim}>
        Simpan
      </button>
    </form>
  );
}
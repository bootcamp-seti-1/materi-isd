export default function FilterKategori({ value, onChange }) {
  return (
    <select
      data-testid="filter-kategori"
      value={value}
      onChange={(e) => onChange(e.target.value)}
    >
      <option value="">Semua</option>
      <option value="makanan">Makanan</option>
      <option value="minuman">Minuman</option>
    </select>
  );
}
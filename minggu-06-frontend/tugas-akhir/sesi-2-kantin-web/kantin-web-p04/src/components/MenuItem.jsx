import { useState } from "react";
import { formatRupiah } from "../utils/format.js";

export default function MenuItem({ menu, disabled, onPesan }) {
    const [qty, setQty] = useState(1);
    const habis = menu.stock === 0;

    return (
        <li data-testid={`menu-${menu.id}`} className="kartu">
            <span data-testid={`menu-${menu.id}-nama`} className="nama">
                {menu.name}
            </span>
            <span data-testid={`menu-${menu.id}-harga`}>
                {formatRupiah(menu.price)}
            </span>
            <span
                data-testid={`menu-${menu.id}-stok`}
                data-habis={habis ? "true" : "false"}
            >
                {habis ? "Habis" : `Stok: ${menu.stock}`}
            </span>
            <input
                data-testid={`menu-${menu.id}-qty`}
                type="number"
                min={1}
                max={10}
                value={qty}
                onChange={(e) => setQty(Number(e.target.value) || 1)}
                disabled={habis || disabled}
            />
            <button
                data-testid={`menu-${menu.id}-pesan`}
                onClick={() => onPesan(menu.id, qty)}
                disabled={habis || disabled}
            >
                Pesan
            </button>
        </li>
    );
}
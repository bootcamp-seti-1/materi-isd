import { formatRupiah } from "../utils/format.js";

export default function OrderItem({ order, disabled, onBatal }) {
    return (
        <div data-testid={`pesanan-${order.id}`} className="kartu">
            <span>Pesanan #{order.id}</span>
            <span>{formatRupiah(order.total)}</span>
            <span
                data-testid={`pesanan-${order.id}-status`}
                data-status={order.status}
            >
                {order.status}
            </span>
            {order.status === "baru" && (
                <button
                    data-testid={`pesanan-${order.id}-batal`}
                    onClick={() => onBatal(order.id)}
                    disabled={disabled}
                >
                    Batal
                </button>
            )}
        </div>
    );
}
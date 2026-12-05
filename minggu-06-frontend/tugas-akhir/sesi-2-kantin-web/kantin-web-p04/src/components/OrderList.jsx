import OrderItem from "./OrderItem.jsx";

export default function OrderList({ orders, sedangBatal, onBatal }) {
  return (
    <div data-testid="daftar-pesanan">
      {orders.length === 0 ? (
        <p>Belum ada pesanan.</p>
      ) : (
        orders.map((o) => (
          <OrderItem
            key={o.id}
            order={o}
            disabled={!!sedangBatal[o.id]}
            onBatal={onBatal}
          />
        ))
      )}
    </div>
  );
}
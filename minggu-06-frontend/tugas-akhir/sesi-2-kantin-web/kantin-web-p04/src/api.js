const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function request(path, { method = "GET", body } = {}) {
  let res;
  try {
    res = await fetch(`${BASE_URL}${path}`, {
      method,
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error("Tidak bisa menghubungi server API. Sudah menyala di Terminal 1?");
  }
  if (!res.ok) {
    throw new Error(await bacaPesanError(res));
  }
  if (res.status === 204) return null;
  return res.json();
}

async function bacaPesanError(res) {
  try {
    const { detail } = await res.json();
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail.map((d) => `${d.loc.slice(1).join(".")}: ${d.msg}`).join("; ");
    }
  } catch { /* bukan JSON */ }
  return `Permintaan gagal (status ${res.status})`;
}

// ===== Fungsi endpoint =====
export async function getMenus(category) {
  const query = category ? `?category=${encodeURIComponent(category)}` : "";
  return request(`/v1/menus${query}`);
}

export async function createMenu(data) {
  return request("/v1/menus", { method: "POST", body: data });
}

export async function createOrder(menuId, qty) {
  return request("/v1/orders", {
    method: "POST",
    body: { menu_id: menuId, qty },
  });
}

export async function getOrders() {
  return request("/v1/orders");
}

export async function batalkanPesanan(id) {
  return request(`/v1/orders/${id}/batal`, { method: "POST" });
}


// TODO: tulis fungsi-fungsi di bawah dengan memanggil request(). Semua pemanggilan ke API harus lewat file ini.
//
// getMenus(category)         GET   /v1/menus            (category boleh kosong = semua menu)
// createMenu(data)           POST  /v1/menus
// createOrder(menuId, qty)   POST  /v1/orders           body: {"menu_id": 4, "qty": 2}
// getOrders()                GET   /v1/orders
// batalkanPesanan(id)        POST  /v1/orders/{id}/batal

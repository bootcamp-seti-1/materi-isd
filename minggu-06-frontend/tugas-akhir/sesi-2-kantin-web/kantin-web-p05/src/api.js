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
  if (res.status === 204) {
    return null;
  }
  return res.json();
}

async function bacaPesanError(res) {
  try {
    const { detail } = await res.json();
    if (typeof detail === "string") {
      return detail;
    }
    if (Array.isArray(detail)) {
      return detail.map((d) => `${d.loc.slice(1).join(".")}: ${d.msg}`).join("; ");
    }
  } catch {
    // isi balasan bukan JSON, pakai pesan umum di bawah
  }
  return `Permintaan gagal (status ${res.status})`;
}

// ===== Endpoint Kantin =====

export function getMenus({ category = "" } = {}) {
  const query = new URLSearchParams();
  if (category) {
    query.set("category", category);
  }
  const qs = query.toString();
  return request(`/v1/menus${qs ? `?${qs}` : ""}`);
}

export function createMenu(data) {
  return request("/v1/menus", { method: "POST", body: data });
}

export function createOrder(data) {
  return request("/v1/orders", { method: "POST", body: data });
}

export function getOrders() {
  return request("/v1/orders");
}

export function batalOrder(id) {
  return request(`/v1/orders/${id}/batal`, { method: "POST" });
}
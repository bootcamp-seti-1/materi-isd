// Server API Kantin Sekolah untuk Sesi 2 Minggu 6.
// Data disimpan di memori (tanpa MySQL). Matikan lalu nyalakan lagi untuk mengembalikan data awal.
//
// Nyalakan:  node server.js        (alamat: http://localhost:8000)
//
// Kontrak API sama dengan API Kantin Minggu 5. Jangan diubah.

import http from "node:http";

const PORT = Number(process.env.PORT ?? 8000);

const ATURAN = {
  namaMin: 3, namaMax: 50,
  hargaMin: 1000, hargaMax: 50000, kelipatanHarga: 500,
  stokMax: 200,
  qtyMin: 1, qtyMax: 10,
  batasDiskon: 50000, diskonPersen: 10,
};

function dataAwal() {
  const t = new Date().toISOString();
  const m = (id, name, category, price, stock) => ({ id, name, category, price, stock, created_at: t });
  return {
    menus: [
      m(1, "Nasi Goreng", "makanan", 12000, 20),
      m(2, "Mi Ayam", "makanan", 10000, 15),
      m(3, "Roti Bakar", "makanan", 8000, 0),
      m(4, "Es Teh", "minuman", 3000, 50),
      m(5, "Jus Jeruk", "minuman", 7000, 10),
      m(6, "Air Mineral", "minuman", 4000, 30),
    ],
    orders: [],
    menuBerikut: 7,
    pesananBerikut: 1,
  };
}

let db = dataAwal();

// ---------- Utilitas ----------

class ApiError extends Error {
  constructor(status, detail) {
    super(typeof detail === "string" ? detail : "validasi");
    this.status = status;
    this.detail = detail;
  }
}

const galat = (field, msg) => ({ type: "value_error", loc: ["body", field], msg });
const galatQuery = (field, msg) => ({ type: "value_error", loc: ["query", field], msg });

function kirim(res, status, body) {
  const teks = body === undefined ? "" : JSON.stringify(body);
  res.writeHead(status, {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET,POST,PATCH,DELETE,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    ...(teks ? { "Content-Type": "application/json" } : {}),
  });
  res.end(teks);
}

async function bacaBody(req) {
  const potongan = [];
  for await (const p of req) potongan.push(p);
  const teks = Buffer.concat(potongan).toString("utf8");
  if (!teks) throw new ApiError(422, [{ type: "missing", loc: ["body"], msg: "Field required" }]);
  try {
    const obj = JSON.parse(teks);
    if (obj === null || typeof obj !== "object" || Array.isArray(obj)) throw new Error("bukan objek");
    return obj;
  } catch {
    throw new ApiError(422, [{ type: "json_invalid", loc: ["body"], msg: "JSON decode error" }]);
  }
}

const bulat = (v) => typeof v === "number" && Number.isInteger(v);

// ---------- Validasi ----------

function cekMenu(body, { semua }) {
  const galatan = [];
  const boleh = ["name", "category", "price", "stock"];
  for (const k of Object.keys(body)) {
    if (!boleh.includes(k)) galatan.push(galat(k, "Extra inputs are not permitted"));
  }
  const hasil = {};

  if ("name" in body) {
    if (typeof body.name !== "string") galatan.push(galat("name", "Input should be a valid string"));
    else {
      const nama = body.name.trim();
      if (nama.length < ATURAN.namaMin) galatan.push(galat("name", `String should have at least ${ATURAN.namaMin} characters`));
      else if (nama.length > ATURAN.namaMax) galatan.push(galat("name", `String should have at most ${ATURAN.namaMax} characters`));
      else hasil.name = nama;
    }
  } else if (semua) galatan.push({ type: "missing", loc: ["body", "name"], msg: "Field required" });

  if ("category" in body) {
    if (body.category !== "makanan" && body.category !== "minuman")
      galatan.push(galat("category", "Input should be 'makanan' or 'minuman'"));
    else hasil.category = body.category;
  } else if (semua) galatan.push({ type: "missing", loc: ["body", "category"], msg: "Field required" });

  if ("price" in body) {
    if (!bulat(body.price)) galatan.push(galat("price", "Input should be a valid integer"));
    else if (body.price < ATURAN.hargaMin || body.price > ATURAN.hargaMax)
      galatan.push(galat("price", `Price must be between ${ATURAN.hargaMin} and ${ATURAN.hargaMax}`));
    else if (body.price % ATURAN.kelipatanHarga !== 0)
      galatan.push(galat("price", `Price must be a multiple of ${ATURAN.kelipatanHarga}`));
    else hasil.price = body.price;
  } else if (semua) galatan.push({ type: "missing", loc: ["body", "price"], msg: "Field required" });

  if ("stock" in body) {
    if (!bulat(body.stock)) galatan.push(galat("stock", "Input should be a valid integer"));
    else if (body.stock < 0 || body.stock > ATURAN.stokMax)
      galatan.push(galat("stock", `Stock must be between 0 and ${ATURAN.stokMax}`));
    else hasil.stock = body.stock;
  } else if (semua) hasil.stock = 0;

  if (galatan.length) throw new ApiError(422, galatan);
  return hasil;
}

function cekPesanan(body) {
  const galatan = [];
  for (const k of Object.keys(body)) {
    if (k !== "menu_id" && k !== "qty") galatan.push(galat(k, "Extra inputs are not permitted"));
  }
  if (!("menu_id" in body)) galatan.push({ type: "missing", loc: ["body", "menu_id"], msg: "Field required" });
  else if (!bulat(body.menu_id) || body.menu_id <= 0) galatan.push(galat("menu_id", "Input should be a valid integer greater than 0"));
  if (!("qty" in body)) galatan.push({ type: "missing", loc: ["body", "qty"], msg: "Field required" });
  else if (!bulat(body.qty) || body.qty < ATURAN.qtyMin || body.qty > ATURAN.qtyMax)
    galatan.push(galat("qty", `Qty must be between ${ATURAN.qtyMin} and ${ATURAN.qtyMax}`));
  if (galatan.length) throw new ApiError(422, galatan);
  return { menu_id: body.menu_id, qty: body.qty };
}

const cariMenu = (id) => {
  const menu = db.menus.find((m) => m.id === id);
  if (!menu) throw new ApiError(404, `Menu ${id} tidak ditemukan`);
  return menu;
};

const cariPesanan = (id) => {
  const o = db.orders.find((x) => x.id === id);
  if (!o) throw new ApiError(404, `Pesanan ${id} tidak ditemukan`);
  return o;
};

const namaSudahAda = (nama, kecuali) =>
  db.menus.some((m) => m.id !== kecuali && m.name.toLowerCase() === nama.toLowerCase());

// ---------- Penanganan permintaan ----------

async function tangani(req, res) {
  const url = new URL(req.url, "http://localhost");
  const path = url.pathname.replace(/\/+$/, "") || "/";
  const q = url.searchParams;
  const parts = path.split("/").filter(Boolean); // contoh: ["v1","menus","3"]
  const idDari = (s) => (/^\d+$/.test(s ?? "") ? Number(s) : NaN);

  if (req.method === "OPTIONS") return kirim(res, 204);

  if (path === "/" && req.method === "GET") return kirim(res, 200, { pesan: "Kantin Sekolah API (server soal) jalan" });
  if (path === "/__reset" && req.method === "POST") {
    db = dataAwal();
    return kirim(res, 200, { reset: true });
  }

  if (parts[0] !== "v1") throw new ApiError(404, "Not Found");

  // ----- menus -----
  if (parts[1] === "menus") {
    if (parts.length === 2 && req.method === "GET") {
      const galatan = [];
      const kategori = q.get("category");
      if (kategori !== null && kategori !== "makanan" && kategori !== "minuman")
        galatan.push(galatQuery("category", "Input should be 'makanan' or 'minuman'"));
      let limit = 10;
      if (q.has("limit")) {
        limit = Number(q.get("limit"));
        if (!Number.isInteger(limit) || limit < 1 || limit > 50) galatan.push(galatQuery("limit", "limit must be between 1 and 50"));
      }
      let offset = 0;
      if (q.has("offset")) {
        offset = Number(q.get("offset"));
        if (!Number.isInteger(offset) || offset < 0) galatan.push(galatQuery("offset", "offset must be 0 or more"));
      }
      if (galatan.length) throw new ApiError(422, galatan);
      const daftar = db.menus.filter((m) => !kategori || m.category === kategori);
      return kirim(res, 200, daftar.slice(offset, offset + limit));
    }
    if (parts.length === 2 && req.method === "POST") {
      const data = cekMenu(await bacaBody(req), { semua: true });
      if (namaSudahAda(data.name)) throw new ApiError(409, "Nama menu sudah ada");
      const baru = { id: db.menuBerikut++, ...data, created_at: new Date().toISOString() };
      db.menus.push(baru);
      return kirim(res, 201, baru);
    }
    if (parts.length === 3) {
      const id = idDari(parts[2]);
      if (Number.isNaN(id)) throw new ApiError(422, [galatQuery("menu_id", "Input should be a valid integer")]);
      if (req.method === "GET") return kirim(res, 200, cariMenu(id));
      if (req.method === "PATCH") {
        const menu = cariMenu(id);
        const body = await bacaBody(req);
        const kosong = Object.keys(body).filter((k) => body[k] === null);
        if (kosong.length) throw new ApiError(422, `Field ${kosong.join(", ")} tidak boleh null`);
        const data = cekMenu(body, { semua: false });
        if ("name" in data && namaSudahAda(data.name, id)) throw new ApiError(409, "Nama menu sudah ada");
        Object.assign(menu, data);
        return kirim(res, 200, menu);
      }
    }
  }

  // ----- orders -----
  if (parts[1] === "orders") {
    if (parts.length === 2 && req.method === "POST") {
      const { menu_id, qty } = cekPesanan(await bacaBody(req));
      const menu = db.menus.find((m) => m.id === menu_id);
      if (!menu) throw new ApiError(400, "Menu tidak ditemukan");
      if (menu.stock < qty) throw new ApiError(409, "Stok tidak cukup");
      const subtotal = menu.price * qty;
      const total = subtotal >= ATURAN.batasDiskon ? Math.floor((subtotal * (100 - ATURAN.diskonPersen)) / 100) : subtotal;
      menu.stock -= qty;
      const baru = { id: db.pesananBerikut++, menu_id, qty, total, status: "baru", created_at: new Date().toISOString() };
      db.orders.push(baru);
      return kirim(res, 201, baru);
    }
    if (parts.length === 2 && req.method === "GET") {
      const status = q.get("status");
      if (status !== null && status !== "baru" && status !== "batal")
        throw new ApiError(422, [galatQuery("status", "Input should be 'baru' or 'batal'")]);
      return kirim(res, 200, db.orders.filter((o) => !status || o.status === status));
    }
    if (parts.length >= 3) {
      const id = idDari(parts[2]);
      if (Number.isNaN(id)) throw new ApiError(422, [galatQuery("order_id", "Input should be a valid integer")]);
      if (parts.length === 3 && req.method === "GET") return kirim(res, 200, cariPesanan(id));
      if (parts.length === 4 && parts[3] === "batal" && req.method === "POST") {
        const order = cariPesanan(id);
        if (order.status === "batal") throw new ApiError(409, "Pesanan sudah dibatalkan");
        order.status = "batal";
        cariMenu(order.menu_id).stock += order.qty;
        return kirim(res, 200, order);
      }
    }
  }

  // ----- laporan -----
  if (parts[1] === "laporan" && parts.length === 2 && req.method === "GET") {
    const baru = db.orders.filter((o) => o.status === "baru");
    return kirim(res, 200, { jumlah_pesanan: baru.length, pendapatan: baru.reduce((s, o) => s + o.total, 0) });
  }

  throw new ApiError(404, "Not Found");
}

http
  .createServer(async (req, res) => {
    try {
      await tangani(req, res);
    } catch (e) {
      if (e instanceof ApiError) return kirim(res, e.status, { detail: e.detail });
      console.error(e);
      kirim(res, 500, { detail: "Terjadi masalah di server. Coba lagi nanti." });
    }
  })
  .listen(PORT, () => console.log(`Server Kantin jalan di http://localhost:${PORT}`));

// Server soal Sesi 1 Minggu 6 (kuis CTFd). API Sakura Tasks versi kecil, data di memori.
//
// Nyalakan:  node server.js        (alamat: http://localhost:8100)
// Kembalikan data awal: matikan (Ctrl+C), lalu nyalakan lagi.
//
// KHUSUS SOAL. Jangan diubah.

import http from "node:http";

const PORT = Number(process.env.PORT ?? 8100);
const ORIGIN_DIIZINKAN = "http://localhost:3000";

const t = (id, project_id, title, status, priority, due_date) => ({ id, project_id, title, status, priority, due_date });
const tasks = [
  t(1, 1, "Desain halaman utama", "done", 1, "2026-11-20"),
  t(2, 1, "Halaman daftar kue", "doing", 2, "2026-11-27"),
  t(3, 1, "Form pemesanan", "todo", 2, null),
  t(4, 2, "Integrasi pembayaran", "doing", 1, "2026-12-03"),
  t(5, 2, "Uji coba di HP", "todo", 3, null),
  t(6, 1, "Perbaiki logo", "done", 3, "2026-11-22"),
  t(7, 3, "Tulis panduan admin", "doing", 2, null),
  t(8, 3, "Pasang analitik", "todo", 1, "2026-12-10"),
  t(9, 2, "Optimasi gambar", "doing", 2, "2026-12-01"),
  t(10, 1, "Halaman kontak", "done", 2, "2026-11-25"),
  t(11, 3, "Cek aksesibilitas", "doing", 3, null),
  t(12, 2, "Rilis versi 0.1", "todo", 1, "2026-12-15"),
  t(13, 3, "Susun testimoni", "doing", 3, "2026-12-08"),
  t(14, 1, "Arsipkan desain lama", "done", 3, null),
];
let idBerikut = 15;

class ApiError extends Error {
  constructor(status, detail) {
    super("api");
    this.status = status;
    this.detail = detail;
  }
}

function kirim(res, status, body) {
  const teks = body === undefined ? "" : JSON.stringify(body);
  res.writeHead(status, {
    "Access-Control-Allow-Origin": ORIGIN_DIIZINKAN,
    Vary: "Origin",
    ...(teks ? { "Content-Type": "application/json" } : {}),
  });
  res.end(teks);
}

async function bacaBody(req) {
  const potongan = [];
  for await (const p of req) potongan.push(p);
  const teks = Buffer.concat(potongan).toString("utf8");
  try {
    const obj = JSON.parse(teks);
    if (obj === null || typeof obj !== "object" || Array.isArray(obj)) throw new Error("x");
    return obj;
  } catch {
    throw new ApiError(422, [{ type: "json_invalid", loc: ["body"], msg: "JSON decode error" }]);
  }
}

const galat = (field, msg) => ({ type: "value_error", loc: ["body", field], msg });

// Angka boleh dikirim sebagai teks angka ("3"), seperti Pydantic.
function keInt(v) {
  if (typeof v === "number" && Number.isInteger(v)) return v;
  if (typeof v === "string" && /^-?\d+$/.test(v.trim())) return Number(v.trim());
  return null;
}

function tanggalValid(s) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return false;
  const d = new Date(`${s}T00:00:00Z`);
  return !Number.isNaN(d.getTime()) && d.toISOString().slice(0, 10) === s;
}

function cekTugas(body) {
  const e = [];
  const boleh = ["project_id", "title", "status", "priority", "due_date"];
  for (const k of Object.keys(body)) if (!boleh.includes(k)) e.push(galat(k, "Extra inputs are not permitted"));

  const hasil = { status: "todo", priority: 2, due_date: null };

  if (!("project_id" in body)) e.push({ type: "missing", loc: ["body", "project_id"], msg: "Field required" });
  else {
    const p = keInt(body.project_id);
    if (p === null || p < 1) e.push(galat("project_id", "Input should be a valid integer greater than 0"));
    else hasil.project_id = p;
  }

  if (!("title" in body)) e.push({ type: "missing", loc: ["body", "title"], msg: "Field required" });
  else if (typeof body.title !== "string") e.push(galat("title", "Input should be a valid string"));
  else {
    const judul = body.title.trim();
    if (judul.length < 3 || judul.length > 80) e.push(galat("title", "String should have between 3 and 80 characters"));
    else hasil.title = judul;
  }

  if ("status" in body) {
    if (!["todo", "doing", "done"].includes(body.status)) e.push(galat("status", "Input should be 'todo', 'doing' or 'done'"));
    else hasil.status = body.status;
  }

  if ("priority" in body) {
    const p = keInt(body.priority);
    if (p === null || p < 1 || p > 3) e.push(galat("priority", "Input should be between 1 and 3"));
    else hasil.priority = p;
  }

  if ("due_date" in body && body.due_date !== null) {
    if (typeof body.due_date !== "string" || !tanggalValid(body.due_date)) e.push(galat("due_date", "Input should be a valid date (YYYY-MM-DD)"));
    else hasil.due_date = body.due_date;
  }

  if (e.length) throw new ApiError(422, e);
  return hasil;
}

async function tangani(req, res) {
  const url = new URL(req.url, "http://localhost");
  const parts = url.pathname.split("/").filter(Boolean);
  const q = url.searchParams;

  if (req.method === "OPTIONS") {
    res.writeHead(204, {
      "Access-Control-Allow-Origin": ORIGIN_DIIZINKAN,
      "Access-Control-Allow-Methods": "GET,POST,DELETE,OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
      Vary: "Origin",
    });
    return res.end();
  }

  if (parts.length === 0 && req.method === "GET") return kirim(res, 200, { pesan: "Server soal Sakura Tasks (Sesi 1 W6) jalan" });
  if (parts[0] !== "v1" || parts[1] !== "tasks") throw new ApiError(404, "Not Found");

  if (parts.length === 2 && req.method === "GET") {
    const status = q.get("status");
    if (status !== null && !["todo", "doing", "done"].includes(status))
      throw new ApiError(422, [{ type: "value_error", loc: ["query", "status"], msg: "Input should be 'todo', 'doing' or 'done'" }]);
    const limit = q.has("limit") ? Number(q.get("limit")) : 10;
    const offset = q.has("offset") ? Number(q.get("offset")) : 0;
    if (!Number.isInteger(limit) || limit < 1 || limit > 50)
      throw new ApiError(422, [{ type: "value_error", loc: ["query", "limit"], msg: "limit must be between 1 and 50" }]);
    if (!Number.isInteger(offset) || offset < 0)
      throw new ApiError(422, [{ type: "value_error", loc: ["query", "offset"], msg: "offset must be 0 or more" }]);
    const daftar = tasks.filter((x) => !status || x.status === status);
    return kirim(res, 200, daftar.slice(offset, offset + limit));
  }

  if (parts.length === 2 && req.method === "POST") {
    const data = cekTugas(await bacaBody(req));
    const baru = { id: idBerikut++, ...data };
    tasks.push(baru);
    return kirim(res, 201, baru);
  }

  if (parts.length === 3) {
    const id = /^\d+$/.test(parts[2]) ? Number(parts[2]) : NaN;
    if (Number.isNaN(id)) throw new ApiError(422, [{ type: "value_error", loc: ["path", "task_id"], msg: "Input should be a valid integer" }]);
    const i = tasks.findIndex((x) => x.id === id);
    if (req.method === "GET") {
      if (i < 0) throw new ApiError(404, `Tugas ${id} tidak ditemukan`);
      return kirim(res, 200, tasks[i]);
    }
    if (req.method === "DELETE") {
      if (i < 0) throw new ApiError(404, `Tugas ${id} tidak ditemukan`);
      tasks.splice(i, 1);
      return kirim(res, 204);
    }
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
      kirim(res, 500, { detail: "Terjadi masalah di server." });
    }
  })
  .listen(PORT, () => console.log(`Server soal jalan di http://localhost:${PORT}`));

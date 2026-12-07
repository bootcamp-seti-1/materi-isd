// Tiruan halaman daftar tugas. Tidak memanggil server sungguhan:
// setiap request hanya dicatat di array `catatan`.

const LIMIT = 5;
const catatan = [];

async function request(path) {
  catatan.push(path);
  return [];
}

// Persis seperti api.js di web Sakura Tasks
function getTasks({ status = "", limit = 10, offset = 0 } = {}) {
  const query = new URLSearchParams({ limit, offset });
  if (status) {
    query.set("status", status);
  }
  return request(`/v1/tasks?${query}`);
}

// ---- state dan aksi halaman ----
let halaman = 1;
let filter = "";

async function muat() {
  await getTasks({ status: filter, limit: LIMIT, offset: (halaman - 1) * LIMIT });
}

async function bukaHalaman() {
  halaman = 1;
  filter = "";
  await muat();
}

async function klikBerikutnya() {
  halaman += 1;
  await muat();
}

async function pilihFilter(nilai) {
  filter = nilai;
  halaman = 1; // pindah filter selalu kembali ke halaman 1
  await muat();
}

// ---- TODO: jalankan skenario dari soal di sini, lalu cetak request terakhir ----
await bukaHalaman();        // (1) buka halaman -> halaman=1, filter=""
await klikBerikutnya();       // (2) klik Berikutnya -> halaman=2, filter=""
await pilihFilter("doing");   // (3) pilih filter "doing" -> halaman=1, filter="doing"
await klikBerikutnya();       // (4) klik Berikutnya -> halaman=2, filter="doing"
await klikBerikutnya();       // (5) klik Berikutnya -> halaman=3, filter="doing"

console.log(catatan);
console.log("Request terakhir:", catatan.at(-1));
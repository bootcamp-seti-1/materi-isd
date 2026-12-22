import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { once } from "node:events";
import { createServer } from "node:net";
import { setTimeout as delay } from "node:timers/promises";
import { after, before, beforeEach, describe, it } from "node:test";
import { fileURLToPath } from "node:url";

const serverDirectory = fileURLToPath(
  new URL("../server-kantin/", import.meta.url),
);
const frontendDirectory = fileURLToPath(new URL("./", import.meta.url));

let serverProcess;
let baseUrl;
let serverOutput = "";

async function cariPortKosong() {
  const server = createServer();

  await new Promise((resolve, reject) => {
    const gagal = (error) => reject(error);
    server.once("error", gagal);
    server.listen(0, "127.0.0.1", () => {
      server.off("error", gagal);
      resolve();
    });
  });

  const alamat = server.address();
  if (!alamat || typeof alamat === "string") {
    throw new Error("Tidak bisa mendapatkan port sementara untuk API.");
  }

  await new Promise((resolve, reject) => {
    server.close((error) => (error ? reject(error) : resolve()));
  });

  return alamat.port;
}

async function mintaJson(path, options) {
  const response = await fetch(`${baseUrl}${path}`, options);
  return {
    response,
    data: await response.json(),
  };
}

async function resetData() {
  const { response } = await mintaJson("/__reset", { method: "POST" });
  assert.equal(response.status, 200, "API harus bisa di-reset sebelum tes");
}

describe("API Kantin", () => {
  before(async () => {
    const port = await cariPortKosong();
    baseUrl = `http://127.0.0.1:${port}`;
    serverProcess = spawn(process.execPath, ["server.js"], {
      cwd: serverDirectory,
      env: { ...process.env, PORT: String(port) },
      stdio: ["ignore", "ignore", "pipe"],
    });

    serverProcess.stderr.setEncoding("utf8");
    serverProcess.stderr.on("data", (bagian) => {
      serverOutput += bagian;
    });

    await new Promise((resolve, reject) => {
      serverProcess.once("spawn", resolve);
      serverProcess.once("error", reject);
    });

    const batasWaktu = Date.now() + 5000;
    let errorTerakhir;

    while (Date.now() < batasWaktu) {
      if (serverProcess.exitCode !== null) {
        throw new Error(`Server API berhenti saat mulai.\n${serverOutput}`);
      }

      try {
        const response = await fetch(`${baseUrl}/`);
        if (response.ok) {
          return;
        }
      } catch (error) {
        errorTerakhir = error;
      }

      await delay(50);
    }

    throw new Error(
      `Server API tidak siap dalam 5 detik. ${errorTerakhir ?? ""}\n${serverOutput}`,
    );
  });

  after(async () => {
    if (serverProcess && serverProcess.exitCode === null) {
      const selesai = once(serverProcess, "exit");
      serverProcess.kill();
      await selesai;
    }
  });

  beforeEach(resetData);

  it("mengambil semua menu dan memfilter kategori", async () => {
    const semua = await mintaJson("/v1/menus");
    assert.equal(semua.response.status, 200);
    assert.equal(semua.data.length, 6);
    assert.equal(
      semua.data.find((menu) => menu.id === 3).stock,
      0,
      "Roti Bakar seharusnya kehabisan stok",
    );

    const makanan = await mintaJson("/v1/menus?category=makanan");
    assert.equal(makanan.response.status, 200);
    assert.equal(makanan.data.length, 3);
    assert.ok(makanan.data.every((menu) => menu.category === "makanan"));

    const minuman = await mintaJson("/v1/menus?category=minuman");
    assert.equal(minuman.response.status, 200);
    assert.equal(minuman.data.length, 3);
    assert.ok(minuman.data.every((menu) => menu.category === "minuman"));
  });

  it("membuat pesanan, menghitung diskon, dan memperbarui stok", async () => {
    const dibuat = await mintaJson("/v1/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ menu_id: 4, qty: 2 }),
    });

    assert.equal(dibuat.response.status, 201);
    assert.equal(dibuat.data.status, "baru");
    assert.equal(dibuat.data.total, 6000);

    const menu = await mintaJson("/v1/menus/4");
    assert.equal(menu.data.stock, 48);

    const daftarPesanan = await mintaJson("/v1/orders");
    assert.equal(daftarPesanan.data.length, 1);
    assert.equal(daftarPesanan.data[0].id, dibuat.data.id);
  });

  it("memberi diskon 10% saat subtotal tepat Rp50.000", async () => {
    const dibuat = await mintaJson("/v1/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ menu_id: 2, qty: 5 }),
    });

    assert.equal(dibuat.response.status, 201);
    assert.equal(dibuat.data.total, 45000);
  });

  it("menolak jumlah tidak valid dan pesanan melebihi stok", async () => {
    const jumlahTidakValid = await mintaJson("/v1/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ menu_id: 4, qty: 11 }),
    });
    assert.equal(jumlahTidakValid.response.status, 422);

    const stokHabis = await mintaJson("/v1/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ menu_id: 3, qty: 1 }),
    });
    assert.equal(stokHabis.response.status, 409);
    assert.equal(stokHabis.data.detail, "Stok tidak cukup");

    const menu = await mintaJson("/v1/menus/3");
    assert.equal(menu.data.stock, 0, "Stok tidak berubah setelah pesanan gagal");
  });

  it("membatalkan pesanan, mengembalikan stok, dan menolak batal berulang", async () => {
    const dibuat = await mintaJson("/v1/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ menu_id: 4, qty: 2 }),
    });
    const idPesanan = dibuat.data.id;

    const dibatalkan = await mintaJson(`/v1/orders/${idPesanan}/batal`, {
      method: "POST",
    });
    assert.equal(dibatalkan.response.status, 200);
    assert.equal(dibatalkan.data.status, "batal");

    const menu = await mintaJson("/v1/menus/4");
    assert.equal(menu.data.stock, 50);

    const batalLagi = await mintaJson(`/v1/orders/${idPesanan}/batal`, {
      method: "POST",
    });
    assert.equal(batalLagi.response.status, 409);
  });

  it("menambahkan menu, menolak nama duplikat, dan memvalidasi harga", async () => {
    const menuBaru = await mintaJson("/v1/menus", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: "Kue Tes Otomatis",
        category: "minuman",
        price: 2500,
        stock: 8,
      }),
    });
    assert.equal(menuBaru.response.status, 201);
    assert.equal(menuBaru.data.stock, 8);

    const daftarMinuman = await mintaJson("/v1/menus?category=minuman");
    assert.ok(
      daftarMinuman.data.some((menu) => menu.id === menuBaru.data.id),
      "Menu baru harus muncul di daftar",
    );

    const duplikat = await mintaJson("/v1/menus", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: "kue tes otomatis",
        category: "minuman",
        price: 2500,
        stock: 8,
      }),
    });
    assert.equal(duplikat.response.status, 409);

    const hargaTidakValid = await mintaJson("/v1/menus", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: "Harga Tidak Valid",
        category: "makanan",
        price: 11250,
        stock: 1,
      }),
    });
    assert.equal(hargaTidakValid.response.status, 422);
  });
});

describe("Build frontend", () => {
  it("berhasil membuat bundle aplikasi", () => {
    const perintahNpm =
      process.platform === "win32"
        ? process.env.ComSpec ?? "cmd.exe"
        : "npm";
    const argumenNpm =
      process.platform === "win32"
        ? ["/d", "/s", "/c", "npm run build"]
        : ["run", "build"];
    const hasil = spawnSync(perintahNpm, argumenNpm, {
      cwd: frontendDirectory,
      encoding: "utf8",
      windowsHide: true,
    });

    assert.equal(
      hasil.error,
      undefined,
      `Perintah build gagal dijalankan: ${hasil.error ?? ""}`,
    );
    assert.equal(
      hasil.status,
      0,
      `Build frontend gagal.\n${hasil.stdout}\n${hasil.stderr}`,
    );
  });
});

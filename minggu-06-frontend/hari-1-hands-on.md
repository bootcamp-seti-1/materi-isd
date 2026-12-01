# Hari 1 — Hands-on: web React yang tersambung ke Sakura Tasks API

Ikuti langkahnya berurutan, ketik persis, dan cocokkan hasilmu di setiap titik cek. Penjelasan disampaikan trainer sambil mengetik.

**Minggu 6** (Frontend, JavaScript, dan Integrasi API) · Rabu, 2 Desember 2026

Di akhir minggu lalu Mas Bayu berkata:

> "Backend sudah jadi. Sekarang tim frontend bikin tampilan web Sakura Tasks. Tampilannya cuma boleh bicara dengan API, tidak boleh menyentuh database."

Minggu ini **kamu adalah tim frontend itu**. Hari ini targetnya: daftar tugas dari API-mu tampil di halaman web buatanmu. Besok halaman itu dibuat bisa menambah, mengubah, dan menghapus tugas.

## Hasil akhir yang dikejar hari ini

```text
minggu-05-backend/
  sakura-api-p00/
    main.py               + izin CORS untuk web
minggu-06-frontend/
  latihan-js-p00/
    latihan.js            latihan JavaScript dengan Node
  sakura-web-p00/
    .env                  alamat API (TIDAK di-push)
    .env.example          contoh isi .env (di-push)
    src/
      App.jsx             komponen utama dan state
      api.js              satu-satunya tempat yang memanggil API
      konstanta.js        daftar status
      components/
        TaskItem.jsx      satu baris tugas
```

Ganti `p00` dengan **ID-mu** (huruf kecil), misalnya `p08`.

---

## Persiapan: kerjakan SEBELUM hari Rabu (±15 menit)

Bagian ini hanya memasang dan menyalin. Kerjakan di rumah supaya waktu di kelas cukup. Kalau macet, tulis di grup hari itu juga.

### P1 — Ambil materi terbaru dan cek Node.js

**Ketik di terminal:**

```text
cd ~/seti-isd-materi
```

```text
git pull --rebase
```

```text
mkdir -p minggu-06-frontend
```

```text
cd minggu-06-frontend
```

```text
node -v
```

**Yang harus muncul di layar:** versi Node diawali `v22` (contoh `v22.12.0`). Kalau tidak ditemukan atau versinya lain:

**Memasang Node 22 lewat nvm** (hanya bila Node belum ada atau bukan versi 22). Di Ubuntu/WSL:

```text
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
```

Tutup lalu buka lagi terminal, kemudian:

```text
nvm install 22
```

```text
node -v
```

Kalau perintah `curl` gagal, cek versi terbaru skrip di halaman `github.com/nvm-sh/nvm`.

### P2 — Buat proyek web dengan Vite

**Folder:** `~/seti-isd-materi/minggu-06-frontend`

**Ketik di terminal** (ganti `p00` dengan ID-mu):

```text
npm create vite@latest sakura-web-p00 -- --template react
```

Kalau npm bertanya `Ok to proceed? (y)`, tekan `y` lalu Enter. Pertanyaan lain dijawab begini (tampilan bisa sedikit berbeda antar versi):

| Pertanyaan | Jawaban |
| --- | --- |
| Which linter to use? | **Oxlint** |
| Add Vite DevTools? | **No** |
| Install with npm and start now? | **No** |
| Select a variant (kalau ditanya) | **JavaScript** (bukan TypeScript) |

```text
cd sakura-web-p00
```

```text
npm install
```

```text
npm run dev
```

**Yang harus muncul di layar:** alamat `http://localhost:5173/`. Buka di browser: tampil halaman contoh berjudul **Get started**. Berhenti di sini dengan `Ctrl+C`.

### P3 — Ganti gaya (CSS)

CSS tidak dibahas di kelas, cukup disalin. Untuk tiap file: buka di VS Code, hapus isi lama (`Ctrl+A`, `Delete`), tempel, simpan (`Ctrl+S`).

**File:** `src/index.css`

**Isi file:**

```css
:root {
  font-family: system-ui, "Segoe UI", Roboto, sans-serif;
  line-height: 1.5;
  color: #1f2937;
  background: #fdf2f8;
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
}
```

**File:** `src/App.css`

**Isi file:**

```css
.halaman {
  max-width: 720px;
  margin: 0 auto;
  padding: 24px 16px 64px;
}

h1 {
  margin: 0;
  color: #be185d;
}

h2 {
  margin: 0;
  font-size: 1.1rem;
}

.subjudul {
  margin: 0 0 20px;
  color: #6b7280;
}

input,
select,
button {
  font: inherit;
  padding: 8px 10px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
}

button {
  background: #be185d;
  color: #fff;
  border-color: #be185d;
  cursor: pointer;
}

button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

button.hapus {
  background: #fff;
  color: #b91c1c;
  border-color: #fecaca;
}

.bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 0 0 12px;
}

.daftar {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 10px;
}

.task {
  display: flex;
  align-items: center;
  gap: 12px;
  background: #fff;
  border: 1px solid #fbcfe8;
  border-left-width: 6px;
  border-radius: 10px;
  padding: 10px 14px;
}

.task-todo {
  border-left-color: #9ca3af;
}

.task-doing {
  border-left-color: #f59e0b;
}

.task-done {
  border-left-color: #10b981;
}

.task-done strong {
  text-decoration: line-through;
  color: #6b7280;
}

.task-info {
  flex: 1;
  display: grid;
  gap: 2px;
}

.task-info small {
  color: #6b7280;
}

.terlambat small {
  color: #b91c1c;
  font-weight: 600;
}

.badge {
  background: #fce7f3;
  color: #9d174d;
  border-radius: 999px;
  padding: 2px 10px;
  font-size: 0.85rem;
}

.info {
  color: #6b7280;
}

.error {
  background: #fef2f2;
  color: #b91c1c;
  border: 1px solid #fecaca;
  border-radius: 8px;
  padding: 8px 12px;
}

.form {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  background: #fff;
  border: 1px solid #fbcfe8;
  border-radius: 10px;
  padding: 14px;
  margin: 0 0 24px;
}

.form .lebar {
  grid-column: 1 / -1;
}

.paging {
  display: flex;
  gap: 12px;
  align-items: center;
  justify-content: center;
  margin-top: 16px;
}
```

### Titik cek Persiapan

- [ ] `node -v` menampilkan `v22...`
- [ ] Folder `sakura-web-p00` ada dan `npm run dev` pernah berhasil
- [ ] `src/index.css` dan `src/App.css` sudah diganti
- [ ] Sakura Tasks API dari minggu 5 bisa dijalankan

---

## Peta Hari 1 (120 menit)

| Bagian | Isi | Menit |
| --- | --- | --- |
| A | Menyalakan API dan web | 15 |
| B | JavaScript kilat | 20 |
| C | CORS: mengizinkan web memanggil API | 10 |
| D | React: komponen, props, dan state | 30 |
| E | Menampilkan data dari API | 30 |
| F | Simpan ke Git dan GitHub | 5 |
| — | Cadangan | 10 |

## Aturan main

1. Ikuti bagian dari A sampai F, berurutan.
2. Ketik atau salin hanya isi kotak berlabel **Ketik** atau **Isi file**. Sisanya dibaca saja.
3. Setiap bagian ditutup **Titik cek**. Cocok? Lanjut.
4. Tertinggal? Pakai **Jalur kejar** di bagian bawah, tidak perlu menunggu siapa pun.
5. Stuck? Tulis di grup: ID, bagian, dan pesan error. Contoh: "P08 stuck di D2".

| Label | Artinya |
| --- | --- |
| **Folder** | Tempat kamu harus berada saat mengetik |
| **File** | Nama file beserta lokasinya. "Baru" berarti kamu yang membuatnya |
| **Isi file** | Teks yang ditempel ke dalam file di VS Code (hapus isi lama dulu), lalu simpan dengan `Ctrl+S` |
| **Yang harus muncul di layar** | Hanya dibaca. Jangan diketik |

Pakai **tiga terminal**:

| Terminal | Isinya | Alamat |
| --- | --- | --- |
| Terminal 1 | Server API | `http://localhost:8000` |
| Terminal 2 | Server web (`npm run dev`) | `http://localhost:5173` |
| Terminal 3 | Perintah lepas: `node`, `git`, `curl` | tidak ada |

---

## Bagian A — Menyalakan API dan web (15 menit)

### A1 — Nyalakan MySQL dan kembalikan data awal

Supaya hasilmu sama dengan lembar ini, tabel `projects` dan `tasks` dikembalikan ke data awal. **Perhatian:** task dan project yang kamu tambahkan di minggu 5 akan terhapus. Tabel lain tidak tersentuh. Password: `sakura123`.

**Ketik di terminal** (Terminal 3, ganti `p00` dengan ID-mu):

```text
sudo service mysql start
```

```text
cd ~/seti-isd-materi/minggu-03-database/sakura-tasks-p00
```

```text
mysql -u sakura_p00 -p sakura_db < db/schema.sql
```

```text
mysql -u sakura_p00 -p sakura_db < db/seed.sql
```

Kalau `seed.sql` tidak ada, isinya ada di `minggu-05-backend/hari-2-hands-on.md`, bagian **Jalur kejar**.

### A2 — Nyalakan API

**Ketik di terminal** (Terminal 1, ganti `p00` dengan ID-mu):

```text
cd ~/seti-isd-materi/minggu-05-backend/sakura-api-p00
```

```text
uv run --env-file .env fastapi dev main.py
```

**Yang harus muncul di layar:** `Application startup complete.`

API minggu 5-mu belum selesai? Pakai `minggu-05-backend/referensi-hari-2/sakura-api-p00`: salin `.env.example` menjadi `.env`, isi user dan password MySQL-mu, lalu jalankan dengan perintah yang sama.

### A3 — Nyalakan web

**Ketik di terminal** (Terminal 2):

```text
cd ~/seti-isd-materi/minggu-06-frontend/sakura-web-p00
```

```text
npm run dev
```

Buka `http://localhost:5173`. Biarkan Terminal 1 dan 2 menyala sampai selesai.

### Titik cek A

- [ ] `http://localhost:8000/v1/tasks` di browser menampilkan 8 tugas
- [ ] `http://localhost:5173` terbuka

---

## Bagian B — JavaScript kilat (20 menit)

React hanyalah JavaScript. Di sini kamu mencoba bagian yang paling sering dipakai.

### B1 — Array, spread, dan destructuring

**Ketik di terminal** (Terminal 3, ganti `p00` dengan ID-mu):

```text
mkdir -p ~/seti-isd-materi/minggu-06-frontend/latihan-js-p00
```

```text
cd ~/seti-isd-materi/minggu-06-frontend/latihan-js-p00
```

```text
code latihan.js
```

**File:** `latihan.js` (baru)

**Isi file:**

```js
const tasks = [
  { id: 1, title: "Desain halaman utama", status: "done", due_date: "2026-11-20" },
  { id: 2, title: "Halaman daftar kue", status: "doing", due_date: "2026-11-27" },
  { id: 3, title: "Form pemesanan", status: "todo", due_date: null },
];

// map mengubah tiap elemen, filter menyaring, find mengambil satu
console.log(tasks.map((t) => t.title).join(" | "));
console.log(tasks.filter((t) => t.status !== "done").length);
const tiga = tasks.find((t) => t.id === 3);
console.log(`Tugas ${tiga.id}: ${tiga.title}`);

// spread: salin lalu ganti, data asli tidak berubah
const baru = tasks.map((t) => (t.id === 3 ? { ...t, status: "doing" } : t));
console.log(baru[2].status, tasks[2].status);

// destructuring dan nilai cadangan untuk null
const { title, due_date } = tiga;
console.log(title, due_date ?? "tanpa tenggat");
```

```text
node latihan.js
```

**Yang harus muncul di layar:**

```text
Desain halaman utama | Halaman daftar kue | Form pemesanan
2
Tugas 3: Form pemesanan
doing todo
Form pemesanan tanpa tenggat
```

**Dibahas trainer:** `const` dan `let`, arrow function, `===`, template string, dan kenapa data di React disalin, bukan diubah langsung.

### B2 — `fetch`, `async`/`await`, dan error

**File:** `latihan.js` (ganti seluruh isinya)

**Isi file:**

```js
async function coba(url) {
  try {
    const res = await fetch(url);
    if (!res.ok) {
      const body = await res.json();
      console.log("Server menolak:", res.status, body.detail);
      return;
    }
    console.log("Berhasil:", res.status);
  } catch (e) {
    console.log("Tidak bisa menghubungi server:", e.message);
  }
}

async function main() {
  await coba("http://localhost:8000/v1/tasks/9999");
  await coba("http://localhost:8000/v1/tasks/1");
  await coba("http://localhost:8001/v1/tasks");
}

main();
```

```text
node latihan.js
```

**Yang harus muncul di layar:**

```text
Server menolak: 404 Task 9999 tidak ditemukan
Berhasil: 200
Tidak bisa menghubungi server: fetch failed
```

**Dibahas trainer:** `fetch` hanya melempar error kalau server tidak bisa dihubungi. Jawaban `404` atau `422` harus kita periksa sendiri lewat `res.ok`.

### Titik cek B

- [ ] Kedua latihan menghasilkan keluaran yang sama
- [ ] Aku bisa menjelaskan beda `map`, `filter`, dan `find`

---

## Bagian C — CORS: mengizinkan web memanggil API (10 menit)

### C1 — Lihat sendiri errornya

Buka `http://localhost:5173`, tekan **F12**, pilih tab **Console**, ketik baris ini lalu Enter:

```js
fetch("http://localhost:8000/v1/tasks").then((r) => r.json()).then(console.log)
```

**Yang harus muncul di layar (merah):** pesan yang memuat `has been blocked by CORS policy`.

Web (port 5173) dan API (port 8000) adalah dua **origin** berbeda. Browser menolak menyerahkan jawaban API kecuali API mengizinkan origin web.

### C2 — Izinkan origin web di API

**File:** `main.py` di folder API-mu

**Langkah 1.** Di bawah baris `from fastapi import FastAPI, Request`, tambahkan:

```python
from fastapi.middleware.cors import CORSMiddleware
```

**Langkah 2.** Tepat di bawah baris `app = FastAPI(...)`, tempel:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Simpan, lalu ulangi `fetch` di Console.

### Titik cek C

- [ ] Console menampilkan daftar `(8) [{…}, ...]`
- [ ] Aku bisa menjelaskan kenapa `curl` tidak terkena CORS

---

## Bagian D — React: komponen, props, dan state (30 menit)

| Istilah | Artinya |
| --- | --- |
| Komponen | Fungsi yang mengembalikan tampilan, ditulis dengan JSX |
| Props | Data atau fungsi yang dikirim induk ke komponen anak. Hanya dibaca |
| State | Data milik komponen. Diubah lewat fungsi setter, lalu tampilan digambar ulang |

Aturan JSX: `class` ditulis `className`, kode JavaScript di dalam `{ }`, harus ada satu elemen paling luar, semua tag ditutup.

### D1 — Konstanta dan komponen `TaskItem`

**Folder:** `sakura-web-p00` (Terminal 3)

**Ketik di terminal:**

```text
cd ~/seti-isd-materi/minggu-06-frontend/sakura-web-p00
```

```text
mkdir -p src/components
```

```text
code src/konstanta.js src/components/TaskItem.jsx
```

**File:** `src/konstanta.js` (baru)

**Isi file:**

```js
export const STATUS = ["todo", "doing", "done"];
```

**File:** `src/components/TaskItem.jsx` (baru)

**Isi file:**

```jsx
import { STATUS } from "../konstanta";

function formatTanggal(iso) {
  if (!iso) return "tanpa tenggat";
  return new Date(iso).toLocaleDateString("id-ID", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}

export default function TaskItem({ task, namaProject, onUbahStatus, onHapus }) {
  return (
    <li className={`task task-${task.status}`}>
      <div className="task-info">
        <strong>{task.title}</strong>
        <small>
          {namaProject} · prioritas {task.priority} · {formatTanggal(task.due_date)}
        </small>
      </div>
      <select value={task.status} onChange={(e) => onUbahStatus(task.id, e.target.value)}>
        {STATUS.map((s) => (
          <option key={s} value={s}>
            {s}
          </option>
        ))}
      </select>
      <button className="hapus" onClick={() => onHapus(task.id)}>
        Hapus
      </button>
    </li>
  );
}
```

### D2 — `App` yang menyimpan state

**File:** `src/App.jsx` (ganti seluruh isinya)

**Isi file:**

```jsx
import { useState } from "react";
import TaskItem from "./components/TaskItem";
import "./App.css";

const DATA_AWAL = [
  { id: 1, project_id: 1, title: "Desain halaman utama", status: "done", priority: 1, due_date: "2026-11-20" },
  { id: 2, project_id: 1, title: "Halaman daftar kue", status: "doing", priority: 1, due_date: "2026-11-27" },
  { id: 3, project_id: 1, title: "Form pemesanan", status: "todo", priority: 2, due_date: null },
];

export default function App() {
  const [tasks, setTasks] = useState(DATA_AWAL);

  function ubahStatus(id, statusBaru) {
    setTasks(tasks.map((t) => (t.id === id ? { ...t, status: statusBaru } : t)));
  }

  function hapus(id) {
    setTasks(tasks.filter((t) => t.id !== id));
  }

  const sisa = tasks.filter((t) => t.status !== "done").length;

  return (
    <main className="halaman">
      <h1>Sakura Tasks</h1>
      <p className="subjudul">{sisa} tugas belum selesai</p>
      <ul className="daftar">
        {tasks.map((t) => (
          <TaskItem
            key={t.id}
            task={t}
            namaProject={`Project ${t.project_id}`}
            onUbahStatus={ubahStatus}
            onHapus={hapus}
          />
        ))}
      </ul>
    </main>
  );
}
```

**Yang harus muncul di layar:** tiga kartu tugas dan teks `2 tugas belum selesai`. Ganti status atau klik **Hapus**: tampilan langsung berubah.

**Dibahas trainer:** props mengalir dari `App` ke `TaskItem`; `onHapus` adalah fungsi yang dikirim sebagai props; `key` harus unik; tulis `onClick={() => onHapus(task.id)}`, bukan `onClick={onHapus(task.id)}`.

### Titik cek D

- [ ] Mengubah status dan menghapus bekerja, angkanya ikut berubah
- [ ] Setelah halaman dimuat ulang, perubahan hilang (wajar, state hanya hidup di browser)
- [ ] Aku bisa menjelaskan beda props dan state

---

## Bagian E — Menampilkan data dari API (30 menit)

### E1 — Alamat API di `.env`

**Ketik di terminal** (Terminal 3, di folder `sakura-web-p00`):

```text
code .env .env.example
```

**File:** `.env` (baru, sejajar dengan `package.json`)

**Isi file:**

```text
VITE_API_URL=http://localhost:8000
```

**File:** `.env.example` (baru, isinya sama. File `.env` tidak ikut di-push, contohnya ikut)

**Isi file:**

```text
VITE_API_URL=http://localhost:8000
```

Lalu **restart web**: di Terminal 2 tekan `Ctrl+C`, ketik `npm run dev`.

### E2 — `api.js`: satu pintu ke API

**Ketik di terminal:**

```text
code src/api.js
```

**File:** `src/api.js` (baru)

**Isi file** (salin utuh):

```js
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

export function getProjects() {
  return request("/v1/projects");
}

export function getTasks({ status = "", limit = 10, offset = 0 } = {}) {
  const query = new URLSearchParams({ limit, offset });
  if (status) {
    query.set("status", status);
  }
  return request(`/v1/tasks?${query}`);
}

export function createTask(data) {
  return request("/v1/tasks", { method: "POST", body: data });
}

export function updateTask(id, perubahan) {
  return request(`/v1/tasks/${id}`, { method: "PATCH", body: perubahan });
}

export function deleteTask(id) {
  return request(`/v1/tasks/${id}`, { method: "DELETE" });
}
```

**Dibahas trainer:** komponen tidak memanggil `fetch` sendiri; server mati ditangkap `catch`, server menolak ditangkap `!res.ok`; balasan `204` tidak punya isi. Fungsi tambah, ubah, dan hapus dipakai besok.

### E3 — Ambil data di `App`

**File:** `src/App.jsx` (ganti seluruh isinya)

**Isi file:**

```jsx
import { useEffect, useState } from "react";
import { getProjects, getTasks } from "./api";
import TaskItem from "./components/TaskItem";
import "./App.css";

export default function App() {
  const [projects, setProjects] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    getProjects()
      .then(setProjects)
      .catch((e) => setError(e.message));
    getTasks({ limit: 100 })
      .then(setTasks)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  function ubahStatus(id, statusBaru) {
    setTasks(tasks.map((t) => (t.id === id ? { ...t, status: statusBaru } : t)));
  }

  function hapus(id) {
    setTasks(tasks.filter((t) => t.id !== id));
  }

  function namaProject(id) {
    return projects.find((p) => p.id === id)?.name ?? `Project ${id}`;
  }

  const sisa = tasks.filter((t) => t.status !== "done").length;

  return (
    <main className="halaman">
      <h1>Sakura Tasks</h1>
      {loading && <p className="info">Memuat tugas…</p>}
      {error && <p className="error">⚠ {error}</p>}
      {!loading && !error && (
        <>
          <p className="subjudul">{sisa} tugas belum selesai</p>
          <ul className="daftar">
            {tasks.map((t) => (
              <TaskItem
                key={t.id}
                task={t}
                namaProject={namaProject(t.project_id)}
                onUbahStatus={ubahStatus}
                onHapus={hapus}
              />
            ))}
          </ul>
        </>
      )}
    </main>
  );
}
```

**Yang harus muncul di layar:** 8 tugas dari API-mu, teks `6 tugas belum selesai`, dan nama project di tiap kartu (misalnya `Toko Online Kopi Nusantara`).

**Coba:** matikan API (Terminal 1, `Ctrl+C`), muat ulang web. Muncul kotak merah `⚠ Tidak bisa menghubungi server API...`. Nyalakan lagi API-nya.

**Dibahas trainer:** `useEffect(..., [])` dijalankan setelah komponen pertama tampil (di mode pengembangan terlihat dua kali). Setiap layar yang memanggil API punya tiga keadaan: memuat, gagal, berhasil.

### Titik cek E

- [ ] Daftar tampil dari API, lengkap dengan nama project
- [ ] Saat API mati, muncul pesan error yang jelas

---

## Bagian F — Simpan ke Git dan GitHub (5 menit)

**Ketik di terminal** (Terminal 3, ganti `p00` dengan ID-mu):

```text
cd ~/seti-isd-materi
```

```text
git status
```

**Periksa dulu:** daftar file **tidak boleh** memuat `.env` atau `node_modules`.

```text
git add minggu-06-frontend minggu-05-backend/sakura-api-p00
```

```text
git commit -m "Minggu 6 hari 1: React, CORS, dan data dari API"
```

```text
git pull --rebase
```

```text
git push
```

---

## Jika ada masalah

| Yang kamu lihat | Penyebab | Yang dilakukan |
| --- | --- | --- |
| `npm error ... package.json` / `ENOENT` | Perintah `npm` dijalankan di folder yang salah | `cd ~/seti-isd-materi/minggu-06-frontend/sakura-web-p00` |
| `Port 5173 is in use`, Vite pindah ke `5174` | Server web lama masih menyala | Tutup terminal lama. CORS hanya mengizinkan 5173 |
| `localhost:5173` tidak terbuka di browser Windows | Penerusan localhost WSL2 | Coba `http://127.0.0.1:5173` |
| `KeyError: 'DB_USER'` | API dijalankan tanpa `--env-file .env`, atau `.env` tidak ada | Lihat A2 |
| `Terjadi masalah di database` | MySQL mati, atau isi `.env` API salah | `sudo service mysql start`, baca `[DB ERROR]` di Terminal 1 |
| `blocked by CORS policy` | CORS belum dipasang, atau alamat web bukan `localhost:5173` | Ulangi C2 |
| `Tidak bisa menghubungi server API` | API mati atau `.env` web keliru | Cek Terminal 1. Setelah mengubah `.env`, restart web |
| Halaman putih | Ada error JavaScript | F12, tab Console, baca pesan merah pertama |
| `Failed to resolve import` | File belum dibuat atau nama salah huruf | `ls src/components`. Nama harus persis `TaskItem.jsx` |
| `Too many re-renders` | `onClick={hapus(1)}` | Tulis `onClick={() => hapus(1)}` |
| `git push` ditolak | Ada commit peserta lain | `git pull --rebase`, lalu `git push` |

### Jalur kejar

Salin file dari bagian yang tertulis, simpan, lalu lanjut. Dua syarat tetap harus ada: **Persiapan** selesai dan CORS dari C2.

| Posisi terakhirmu | Salin file-file ini |
| --- | --- |
| Belum selesai D | `src/konstanta.js` dan `src/components/TaskItem.jsx` (D1), `src/App.jsx` (D2) |
| Selesai D, belum E | `.env` (E1), `src/api.js` (E2), `src/App.jsx` (E3) |

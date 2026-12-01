# Hari 2 — Hands-on: tambah, ubah, dan hapus lewat API

Ikuti langkahnya berurutan, ketik persis, dan cocokkan hasilmu di setiap titik cek. Penjelasan disampaikan trainer sambil mengetik.

**Minggu 6** (Frontend, JavaScript, dan Integrasi API) · Kamis, 3 Desember 2026

Kemarin webmu sudah menampilkan data dari API, tetapi perubahanmu masih hilang saat halaman dimuat ulang. Hari ini semua aksi benar-benar dikirim ke API.

## Hasil akhir yang dikejar hari ini

```text
minggu-06-frontend/
  sakura-web-p00/
    src/
      App.jsx             + tambah, ubah, dan hapus lewat API
      components/
        TaskForm.jsx      formulir tambah tugas
```

## Persiapan sebelum mulai

- [ ] Hari 1 selesai: daftar tugas dari API tampil di web (kalau belum, pakai **Jalur kejar**)

## Peta Hari 2 (60 menit)

| Bagian | Isi | Menit |
| --- | --- | --- |
| G | Formulir tambah tugas (POST) | 25 |
| H | Ubah status dan hapus (PATCH, DELETE) | 20 |
| I | Simpan ke Git dan GitHub | 5 |
| — | Cadangan | 10 |

## Nyalakan dulu sebelum mulai

| Terminal | Folder (ganti `p00` dengan ID-mu) | Perintah |
| --- | --- | --- |
| 1 (API) | `~/seti-isd-materi/minggu-05-backend/sakura-api-p00` | `sudo service mysql start`, lalu `uv run --env-file .env fastapi dev main.py` |
| 2 (web) | `~/seti-isd-materi/minggu-06-frontend/sakura-web-p00` | `npm run dev` |
| 3 (perintah lepas) | `~/seti-isd-materi` | `git pull --rebase` (jalankan sebelum mengubah file) |

---

## Bagian G — Formulir tambah tugas (25 menit)

### G1 — Komponen `TaskForm`

**Ketik di terminal** (Terminal 3):

```text
cd ~/seti-isd-materi/minggu-06-frontend/sakura-web-p00
```

```text
code src/components/TaskForm.jsx
```

**File:** `src/components/TaskForm.jsx` (baru)

**Isi file:**

```jsx
import { useState } from "react";

export default function TaskForm({ projects, onTambah }) {
  const [title, setTitle] = useState("");
  const [projectId, setProjectId] = useState("");
  const [priority, setPriority] = useState("2");
  const [dueDate, setDueDate] = useState("");
  const [error, setError] = useState(null);
  const [mengirim, setMengirim] = useState(false);

  async function kirim(e) {
    e.preventDefault();
    setError(null);
    setMengirim(true);
    try {
      await onTambah({
        project_id: Number(projectId),
        title: title.trim(),
        priority: Number(priority),
        due_date: dueDate || null,
      });
      setTitle("");
      setDueDate("");
    } catch (err) {
      setError(err.message);
    } finally {
      setMengirim(false);
    }
  }

  return (
    <form className="form" onSubmit={kirim}>
      <h2 className="lebar">Tambah tugas</h2>
      <input
        className="lebar"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="Judul tugas"
        required
      />
      <select value={projectId} onChange={(e) => setProjectId(e.target.value)} required>
        <option value="">Pilih project…</option>
        {projects.map((p) => (
          <option key={p.id} value={p.id}>
            {p.name}
          </option>
        ))}
      </select>
      <select value={priority} onChange={(e) => setPriority(e.target.value)}>
        <option value="1">Prioritas 1 (tinggi)</option>
        <option value="2">Prioritas 2</option>
        <option value="3">Prioritas 3 (rendah)</option>
      </select>
      <input type="date" value={dueDate} onChange={(e) => setDueDate(e.target.value)} />
      <button disabled={mengirim}>{mengirim ? "Menyimpan…" : "Tambah"}</button>
      {error && <p className="error lebar">⚠ {error}</p>}
    </form>
  );
}
```

**Dibahas trainer:**

- **Formulir terkontrol:** nilai tiap kolom disimpan di state, diperbarui lewat `onChange`.
- `e.preventDefault()` mencegah halaman dimuat ulang saat formulir dikirim.
- Nilai kolom selalu teks, jadi angka dibungkus `Number(...)`. Tanggal kosong dikirim sebagai `null`.

### G2 — `App` menambah tugas

**File:** `src/App.jsx` (ganti seluruh isinya)

**Isi file:**

```jsx
import { useEffect, useState } from "react";
import { createTask, getProjects, getTasks } from "./api";
import TaskForm from "./components/TaskForm";
import TaskItem from "./components/TaskItem";
import "./App.css";

export default function App() {
  const [projects, setProjects] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [versi, setVersi] = useState(0);

  useEffect(() => {
    getProjects()
      .then(setProjects)
      .catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    getTasks({ limit: 100 })
      .then((data) => {
        setTasks(data);
        setError(null);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [versi]);

  function muatUlang() {
    setVersi((v) => v + 1);
  }

  async function tambah(data) {
    await createTask(data);
    muatUlang();
  }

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
      <p className="subjudul">{sisa} tugas belum selesai</p>
      <TaskForm projects={projects} onTambah={tambah} />
      {loading && <p className="info">Memuat tugas…</p>}
      {error && <p className="error">⚠ {error}</p>}
      {!loading && !error && (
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
      )}
    </main>
  );
}
```

### G3 — Coba formulir

1. Isi judul `Uji formulir`, pilih project, isi tanggal **hari ini atau sesudahnya**, klik **Tambah**. Tugas baru muncul di paling bawah.
2. Muat ulang halaman. Tugas itu **masih ada**.
3. Kirim judul `ab`. Muncul `title: String should have at least 3 characters`. Itu validasi minggu 5 bekerja.

**Dibahas trainer:** `versi` dipakai sebagai pemicu. Setiap `muatUlang()`, efek bertanda `[versi]` berjalan lagi dan daftar diambil ulang dari API, sumber kebenaran data.

### Titik cek G

- [ ] Menambah tugas berhasil dan bertahan setelah halaman dimuat ulang
- [ ] Pesan error dari API tampil di formulir

---

## Bagian H — Ubah status dan hapus (20 menit)

### H1 — Hubungkan ke `PATCH` dan `DELETE`

**File:** `src/App.jsx` (ganti seluruh isinya)

**Isi file:**

```jsx
import { useEffect, useState } from "react";
import { createTask, deleteTask, getProjects, getTasks, updateTask } from "./api";
import TaskForm from "./components/TaskForm";
import TaskItem from "./components/TaskItem";
import "./App.css";

export default function App() {
  const [projects, setProjects] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [errorAksi, setErrorAksi] = useState(null);
  const [versi, setVersi] = useState(0);

  useEffect(() => {
    getProjects()
      .then(setProjects)
      .catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    getTasks({ limit: 100 })
      .then((data) => {
        setTasks(data);
        setError(null);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [versi]);

  function muatUlang() {
    setVersi((v) => v + 1);
  }

  async function tambah(data) {
    await createTask(data);
    muatUlang();
  }

  async function ubahStatus(id, statusBaru) {
    setErrorAksi(null);
    try {
      await updateTask(id, { status: statusBaru });
      muatUlang();
    } catch (e) {
      setErrorAksi(e.message);
    }
  }

  async function hapus(id) {
    if (!window.confirm("Hapus tugas ini?")) return;
    setErrorAksi(null);
    try {
      await deleteTask(id);
      muatUlang();
    } catch (e) {
      setErrorAksi(e.message);
    }
  }

  function namaProject(id) {
    return projects.find((p) => p.id === id)?.name ?? `Project ${id}`;
  }

  const sisa = tasks.filter((t) => t.status !== "done").length;

  return (
    <main className="halaman">
      <h1>Sakura Tasks</h1>
      <p className="subjudul">{sisa} tugas belum selesai</p>
      <TaskForm projects={projects} onTambah={tambah} />
      {errorAksi && <p className="error">⚠ {errorAksi}</p>}
      {loading && <p className="info">Memuat tugas…</p>}
      {error && <p className="error">⚠ {error}</p>}
      {!loading && !error && (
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
      )}
    </main>
  );
}
```

### H2 — Coba

1. Ubah status satu tugas, muat ulang: statusnya **bertahan**.
2. Hapus tugas `Uji formulir`, klik **OK** saat diminta konfirmasi.
3. Buka tab **Network** (F12), ulangi ubah status dan hapus pada tugas lain. Temukan method `PATCH` (isi `{"status":"..."}`) dan `DELETE` (status `204`).

**Dibahas trainer:**

- `PATCH` hanya mengirim field yang berubah.
- `errorAksi` dipisah dari `error`, supaya gagal menghapus satu tugas tidak menyembunyikan seluruh daftar.
- Filter dan pagination: `getTasks` sudah menerima `status`, `limit`, dan `offset`, yang diteruskan ke API sebagai query parameter.

### Titik cek H

- [ ] Perubahan status bertahan setelah halaman dimuat ulang
- [ ] Menghapus tugas meminta konfirmasi dan benar-benar menghapus di API

---

## Bagian I — Simpan ke Git dan GitHub (5 menit)

**Ketik di terminal** (Terminal 3, ganti `p00` dengan ID-mu):

```text
cd ~/seti-isd-materi
```

```text
git add minggu-06-frontend
```

```text
git commit -m "Minggu 6 hari 2: tambah, ubah, dan hapus tugas"
```

```text
git pull --rebase
```

```text
git push
```

### Titik cek I

- [ ] `git push` selesai tanpa error
- [ ] Di GitHub, `sakura-web-p00` memuat folder `src` dan `.env.example`, tanpa `.env` dan `node_modules`

---

## Jika ada masalah

| Yang kamu lihat | Penyebab | Yang dilakukan |
| --- | --- | --- |
| `Tidak bisa menghubungi server API` | API mati atau `.env` web keliru | Cek Terminal 1 |
| Halaman putih | Ada error JavaScript | F12, tab Console, baca pesan merah pertama |
| Halaman memuat ulang saat formulir dikirim | Lupa `e.preventDefault()` | Salin ulang `TaskForm.jsx` |
| `due_date tidak boleh tanggal yang sudah lewat` | Aturan validasi minggu 5 | Pilih tanggal hari ini atau sesudahnya |
| `Terjadi masalah di database` | MySQL mati | `sudo service mysql start` |
| `git push` ditolak | Ada commit peserta lain | `git pull --rebase`, lalu `git push` |

### Jalur kejar

| Posisi terakhirmu | Salin file-file ini |
| --- | --- |
| Belum selesai Hari 1 | Selesaikan **Persiapan** dan C2 di [Hari 1](hari-1-hands-on.md), lalu salin `src/konstanta.js`, `src/components/TaskItem.jsx` (D1), `.env` (E1), `src/api.js` (E2), `src/App.jsx` (E3) |
| Belum selesai G | `src/components/TaskForm.jsx` (G1), `src/App.jsx` (G2) |
| Selesai G, belum H | `src/App.jsx` (H1) |

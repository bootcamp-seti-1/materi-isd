# Panduan Memahami Sakura Tasks (Frontend Hari 2)

Panduan ini menjelaskan isi proyek `sakura-web-p02` berdasarkan file yang ada, lalu membandingkannya dengan instruksi [Hari 2 — Hands-on](../hari-2-hands-on.md). Ini penting karena instruksi menjelaskan hasil akhir yang diharapkan, sedangkan kode di folder proyek ini belum menerapkan semua langkah tersebut.

## 1. Tujuan proyek dan target tugas

Sakura Tasks adalah aplikasi satu halaman untuk menampilkan daftar tugas (task) dan proyek (project). Frontend dibuat dengan React dan Vite. Data tidak disimpan permanen oleh browser: aplikasi berkomunikasi dengan API FastAPI, dan API membaca/menulis data ke MySQL.

Instruksi Hari 2 menargetkan tiga aksi yang tersimpan di API:

1. **Tambah tugas** dengan `POST`.
2. **Ubah status tugas** dengan `PATCH`.
3. **Hapus tugas** dengan `DELETE`.

Instruksi juga meminta perubahan tetap ada sesudah halaman dimuat ulang, pesan kesalahan API terlihat, serta hasil akhirnya didorong ke GitHub. Target tersebut adalah persyaratan latihan—bukan bukti bahwa semuanya sudah diterapkan di kode saat ini.

## 2. Alur program dari browser sampai database

Alur dasar saat halaman dibuka:

1. Browser membaca `index.html`, yang menyediakan elemen `<div id="root">`.
2. `src/main.jsx` membuat root React di elemen tersebut lalu merender komponen `App`.
3. `App` menjalankan `useEffect` ketika komponen dipasang. Di dalamnya, aplikasi meminta daftar project dan task melalui fungsi di `src/api.js`.
4. `api.js` mengirim HTTP request ke alamat dasar `VITE_API_URL` (bila tidak diatur, `http://localhost:8000`).
5. FastAPI menerima request pada router `/v1/projects` atau `/v1/tasks`. Router mengambil atau mengubah data melalui fungsi di `db.py`, yang menjalankan query MySQL.
6. API mengirim JSON kembali. React menyimpan hasilnya di state dan menggambar ulang tampilan.

Untuk operasi yang benar-benar persisten, alur perubahan harus berupa: **aksi pengguna → callback React → fungsi API (`POST`/`PATCH`/`DELETE`) → FastAPI → MySQL → respons API → ambil ulang daftar atau perbarui state dari respons**. Di frontend saat ini, callback ubah dan hapus belum melewati langkah request ke API; karena itu perubahan tersebut hanya tampak di layar sampai halaman dimuat ulang.

Frontend tidak terhubung langsung ke MySQL. Kredensial database tidak seharusnya dimasukkan ke aplikasi browser; koneksi database berada di backend.

## 3. File penting dan keterhubungannya

### Frontend

| File | Peran dan hubungan |
| --- | --- |
| `index.html` | Dokumen awal Vite. `#root` adalah tempat React dirender; memuat `src/main.jsx`. |
| `src/main.jsx` | Titik masuk React. Membungkus `App` dengan `StrictMode` dan memuat CSS dasar. |
| `src/App.jsx` | Komponen halaman utama: memuat data, menyimpan state, menghitung jumlah tugas yang belum selesai, dan merender daftar `TaskItem`. |
| `src/api.js` | Lapisan HTTP: membentuk URL, mengirim `fetch`, memeriksa status respons, dan menyediakan fungsi untuk endpoint project/task. |
| `src/components/TaskItem.jsx` | Komponen satu baris tugas. Menampilkan judul, project, prioritas, tenggat, pilihan status, dan tombol hapus. Aksi status/hapus diteruskan ke `App` lewat props. |
| `src/konstanta.js` | Daftar status yang diperbolehkan pada pilihan status: `todo`, `doing`, `done`. |
| `src/App.css`, `src/index.css` | Gaya halaman, daftar, kartu tugas, formulir, pesan error, dan elemen umum. Beberapa gaya formulir sudah tersedia walaupun komponen formulir belum ada. |
| `.env.example` | Contoh konfigurasi alamat API: `VITE_API_URL=http://localhost:8000`. |
| `package.json` | Dependensi dan perintah `dev`, `build`, `lint`, serta `preview`. |
| `vite.config.js` | Mengaktifkan plugin React untuk Vite. |

Folder `src/components/TaskForm.jsx` **belum ada**. README proyek saat ini hanya README bawaan template React + Vite, bukan penjelasan Sakura Tasks.

### Backend yang berhubungan

Backend untuk peserta `p02` berada di `minggu-05-backend/sakura-api-p02`:

| File | Peran |
| --- | --- |
| `main.py` | Membuat aplikasi FastAPI, memasang CORS untuk origin localhost Vite, menangani error MySQL, dan memasang router project/task. |
| `routers/tasks.py` | Endpoint daftar/detail/tambah/ubah/hapus task. Query diteruskan ke helper database. |
| `routers/projects.py` | Endpoint daftar/detail project, daftar task per project, dan ringkasan status project. |
| `schemas.py` | Model Pydantic untuk bentuk data dan validasi request/response. |
| `db.py` | Membaca konfigurasi koneksi dari environment dan menjalankan query MySQL. |

README backend yang diperiksa tidak berisi panduan, dan tidak ditemukan berkas `.sql` di dua folder proyek tersebut. Jadi definisi fisik tabel, indeks, serta foreign key MySQL **tidak dapat dipastikan dari file yang diperiksa**. Hubungan logis task-project terlihat dari `tasks.project_id`; backend juga memeriksa bahwa project yang dipilih ada.

## 4. Data yang mengalir

### Task

Dari schema API, sebuah task memiliki `id`, `project_id`, `title`, `status`, `priority`, `due_date`, dan `created_at`. Nilai status yang diakui adalah `todo`, `doing`, atau `done`. Tanggal tenggat boleh kosong (`null`).

### Project

Data project yang diberikan API memiliki `id`, `name`, dan `client`. Frontend saat ini memakai `id` dan `name`: `namaProject(id)` mencari project dengan ID tersebut. Jika tidak ditemukan, UI memakai teks cadangan `Project <id>`.

`project_id` pada task menghubungkan task dengan project. Dalam instruksi, pilihan project pada formulir dibangun dari daftar `projects`, lalu ID terpilih dikirim sebagai angka.

### State React di `App`

- `projects`: daftar project yang berhasil dimuat.
- `tasks`: daftar task yang ditampilkan.
- `loading`: penanda permintaan daftar task belum selesai.
- `error`: pesan kesalahan pemuatan project/task.

Instruksi Hari 2 menambahkan state `errorAksi` untuk kegagalan aksi ubah/hapus dan `versi` sebagai pemicu pemuatan ulang. Keduanya **belum ada** di `App.jsx` saat ini.

## 5. Penjelasan kode utama dan syntax penting

### `src/main.jsx`: memulai React

`createRoot(document.getElementById('root'))` mengambil elemen root dari HTML. Pemanggilan `.render(...)` memasang komponen. `StrictMode` membantu menemukan masalah tertentu selama pengembangan; efek pengembangan dapat tampak berjalan lebih dari sekali, jadi jangan menganggap satu pemanggilan efek di mode dev selalu berarti satu request.

### `src/App.jsx`: mengatur halaman

`useState(nilaiAwal)` membuat state dan fungsi pengubahnya. Contoh `useState([])` memulai daftar kosong. Saat `setTasks(...)` dipanggil, React merender ulang komponen dengan state terbaru.

`useEffect(() => { ... }, [])` menjalankan efek setelah komponen dipasang (dengan catatan perilaku pemeriksaan `StrictMode` saat development). Di dalam efek sekarang, `getProjects()` dan `getTasks({ limit: 100 })` berjalan tanpa menunggu satu sama lain. Keduanya memakai pola Promise:

- `.then(setProjects)` menyimpan hasil berhasil.
- `.catch((e) => setError(e.message))` menyimpan pesan gagal.
- `.finally(() => setLoading(false))` menandai pemuatan task selesai, baik sukses maupun gagal.

`ubahStatus(id, statusBaru)` membuat array baru dengan `.map()`. Operator ternary `kondisi ? nilaiJikaBenar : nilaiJikaSalah` memilih task yang akan diganti; `{ ...t, status: statusBaru }` menyalin properti task lalu mengganti statusnya. Fungsi ini saat ini hanya mengubah state lokal.

`hapus(id)` memakai `.filter()` untuk membuat daftar baru tanpa task dengan ID tersebut. Ini juga baru mengubah state lokal.

`namaProject(id)` memakai `.find()` untuk mencari project. `?.name` adalah optional chaining (tidak mencoba membaca `name` jika hasil pencarian tidak ada), sedangkan `??` memilih nilai cadangan hanya jika nilai di kiri `null` atau `undefined`.

`tasks.filter((t) => t.status !== "done").length` menghitung task yang belum selesai. JSX di dalam `return` membentuk UI. Ekspresi `{kondisi && <...>}` menampilkan elemen saat kondisi benar. `tasks.map(...)` menghasilkan satu `TaskItem` per task; `key={t.id}` membantu React mengenali item daftar.

### `src/components/TaskItem.jsx`: satu baris tugas

Komponen menerima object props yang dipecah langsung pada parameter:

`function TaskItem({ task, namaProject, onUbahStatus, onHapus })`

Inilah destructuring object. `task` adalah data tugas, `namaProject` adalah teks project, dan dua prop `on...` adalah callback dari `App`.

`className={\`task task-${task.status}\`}` memakai template literal untuk membentuk nama kelas berdasarkan status. `formatTanggal` menampilkan “tanpa tenggat” jika tanggal kosong; jika ada, tanggal diformat memakai locale Indonesia (`id-ID`) dan zona waktu UTC.

Elemen `<select value={task.status} onChange={...}>` adalah input terkontrol oleh nilai task. `STATUS.map(...)` membuat pilihan dari konstanta. Saat pengguna memilih status, `onUbahStatus(task.id, e.target.value)` memanggil callback dari `App`. Tombol hapus melakukan hal serupa dengan `onHapus(task.id)`.

### `src/api.js`: pembungkus request

`BASE_URL` mengambil konfigurasi Vite dari `import.meta.env.VITE_API_URL`, dengan nilai cadangan localhost. Fungsi `request(path, options)` menyusun `fetch`:

- `method` secara default adalah `GET`.
- Jika ada `body`, header JSON dipasang dan data diubah menjadi string dengan `JSON.stringify`.
- Jika fetch gagal tersambung, frontend melempar pesan “Tidak bisa menghubungi server API”.
- Jika `res.ok` bernilai false, `bacaPesanError` mencoba membaca `detail` dari JSON. Detail validasi berbentuk daftar dirangkai menjadi teks seperti `title: ...`.
- Status `204` berarti sukses tanpa isi, sehingga dikembalikan sebagai `null`; selain itu respons dibaca sebagai JSON.

Fungsi endpoint yang tersedia:

| Fungsi | Request |
| --- | --- |
| `getProjects()` | `GET /v1/projects` |
| `getTasks({ status, limit, offset })` | `GET /v1/tasks?...` |
| `createTask(data)` | `POST /v1/tasks` dengan JSON |
| `updateTask(id, perubahan)` | `PATCH /v1/tasks/{id}` dengan JSON perubahan |
| `deleteTask(id)` | `DELETE /v1/tasks/{id}` |

`URLSearchParams` mengodekan query string. Helper frontend mendukung filter `status`, `limit`, dan `offset`; backend juga menerima filter `priority`, tetapi helper ini belum meneruskan `priority`.

## 6. Validasi dan aturan bisnis

Aturan yang sudah tampak pada backend:

1. Task harus menunjuk `project_id` yang ada; bila tidak, backend memberi error `400`.
2. Judul task panjangnya 3–150 karakter. Model input menghapus spasi di awal/akhir dan menolak field tambahan.
3. Status harus salah satu dari `todo`, `doing`, `done`.
4. Prioritas harus 1–3; default backend adalah 2.
5. Tanggal tenggat tidak boleh sebelum tanggal hari ini; tanggal kosong diperbolehkan.
6. Parameter daftar task membatasi `limit` antara 1–100 dan `offset` minimal 0.
7. `PATCH` memeriksa task ada terlebih dahulu. Field yang tidak dikirim tidak diubah. Field selain `due_date` tidak boleh dikirim sebagai `null`.
8. Menghapus task yang tidak ada menghasilkan `404`. Penghapusan berhasil mengembalikan `204`.

`TaskItem` tidak memiliki konfirmasi sebelum hapus. Instruksi meminta dialog `window.confirm(...)`; ini belum diterapkan di kode sekarang. Validasi HTML seperti `required` dan konversi angka pada instruksi berlaku untuk formulir target, tetapi karena `TaskForm.jsx` belum ada, validasi tersebut juga belum berjalan di frontend.

## 7. Status implementasi: kode sekarang vs instruksi

| Bagian | Yang ada sekarang | Yang diminta instruksi |
| --- | --- | --- |
| Memuat project dan task | Sudah memanggil `GET` API pada saat halaman dibuka. Task diminta dengan `limit: 100`. | Tetap menjadi dasar aplikasi. |
| Menampilkan task dan project | Sudah memakai `TaskItem`, nama project, prioritas, tanggal, dan status. | Tetap digunakan. |
| Tambah task | Helper `createTask` sudah ada di `api.js`, tetapi belum dipanggil. Komponen `TaskForm` belum ada. | Buat formulir dan kirim `POST`; tampilkan error dari API. |
| Ubah status | UI memanggil `ubahStatus`, tetapi fungsi hanya memperbarui array lokal. `updateTask` sudah tersedia namun belum dipakai. | Kirim `PATCH`, lalu muat ulang dari API. |
| Hapus task | UI memanggil `hapus`, tetapi fungsi hanya memfilter array lokal. `deleteTask` sudah tersedia namun belum dipakai. | Konfirmasi, kirim `DELETE`, lalu muat ulang dari API. |
| Data persisten | Aksi ubah/hapus tidak persisten; setelah reload daftar diambil lagi dari backend sehingga perubahan lokal hilang. | Semua perubahan bertahan setelah reload. |
| Pesan error aksi | Hanya ada `error` untuk pemuatan data. | Tambahkan `errorAksi` agar kegagalan aksi tidak menggantikan daftar. |
| Routing halaman | Tidak ditemukan router React. | Instruksi Hari 2 juga tidak meminta routing; aplikasi saat ini satu halaman. |

Jadi, pembacaan kode menunjukkan proyek sudah mempunyai jalur baca API dan tampilan daftar, tetapi bagian G (form tambah) dan H (ubah/hapus melalui API) belum diselesaikan. Keberadaan helper API bukan berarti tombol sudah memakai endpoint tersebut.

## 8. Menjalankan dan menguji

Instruksi menyediakan tiga terminal: backend/API, frontend, dan terminal Git. Contoh perintah frontend adalah `npm run dev`; proyek menyediakan juga:

- `npm run build` untuk membuat build produksi Vite.
- `npm run lint` untuk pemeriksaan Oxlint.
- `npm run preview` untuk menyajikan hasil build secara lokal.

Perintah backend pada instruksi memakai format Linux/WSL (`sudo`, `~/...`, dan `uv`). Jalankan dalam lingkungan yang sesuai dengan setup kelas; jangan menganggap sintaks itu bisa langsung ditempel ke PowerShell. Pastikan API dan MySQL tersedia, dan `VITE_API_URL` menunjuk alamat API yang benar. `.env.example` hanya contoh; file `.env` lokal tidak dibaca atau disalin ke panduan ini.

Instruksi menguji POST dengan membuat task valid, memuat ulang halaman, dan mencoba judul terlalu pendek; kemudian menguji PATCH dan DELETE melalui UI serta memeriksa tab Network. Setelah implementasi selesai, tambahkan pula pemeriksaan kasus berikut:

- Daftar project/task gagal dimuat atau API mati: pesan error terlihat dan halaman tidak mengaku berhasil.
- Pilihan project kosong atau judul kosong: formulir menolak pengiriman.
- Judul 2 karakter dan 3 karakter: yang pertama ditolak API, yang kedua memenuhi batas panjang minimum.
- Tenggat kosong, hari ini, dan tanggal kemarin: kosong/hari ini dapat diterima; tanggal lampau ditolak.
- Ubah status ke masing-masing nilai yang didukung, lalu reload: nilai harus tetap sama.
- Hapus lalu pilih **Cancel** dan **OK**: Cancel tidak menghapus; OK menghapus secara permanen.
- Periksa Network: POST memakai JSON yang benar, PATCH hanya mengirim status yang berubah, dan DELETE sukses berstatus `204`.

Tidak ada script test otomatis di `package.json`. Pada pemeriksaan penyusunan panduan ini, perintah lint/build tidak dijalankan karena izin menjalankannya ditolak; hasilnya karena itu belum terverifikasi di sesi ini. Tes API nyata juga memerlukan backend dan MySQL berjalan.

## 9. Panduan mengerjakan bagian yang belum selesai

Kerjakan bertahap dan bandingkan hasil tiap langkah dengan titik cek instruksi. Jangan mulai dengan mengubah banyak file sekaligus.

### Langkah A — Buat `src/components/TaskForm.jsx` (Bagian G1)

1. Impor `useState` dari React.
2. Buat komponen yang menerima `projects` dan callback `onTambah` dari parent.
3. Sediakan state untuk judul, ID project, prioritas, tanggal tenggat, error, dan status sedang mengirim.
4. Buat formulir terkontrol: `value` membaca state dan `onChange` memperbaruinya. Pakai `required` untuk judul dan pilihan project.
5. Pada submit, cegah reload browser dengan `e.preventDefault()`. Kirim judul yang sudah di-`trim`, ID/prioritas dalam bentuk angka, dan `null` untuk tanggal kosong.
6. Tampilkan pesan error jika callback gagal, dan pulihkan tombol kirim pada blok `finally`.

**Hint:** nilai dari `<input>` dan `<select>` biasanya berupa string. API mengharapkan `project_id` dan `priority` sebagai angka. Jangan mengubah tanggal kosong menjadi string tanggal palsu—gunakan `null`.

### Langkah B — Sambungkan tambah task di `src/App.jsx` (Bagian G2)

1. Impor `createTask` dan `TaskForm`.
2. Tampilkan `<TaskForm projects={projects} onTambah={tambah} />`.
3. Buat fungsi `tambah(data)` yang menunggu `createTask(data)` sukses sebelum meminta daftar diperbarui.
4. Gunakan pemicu state seperti `versi` dan jadikan nilai itu dependency efek `getTasks`; naikkan nilainya setelah operasi sukses.
5. Pertahankan error formulir di komponen formulir agar server dapat menjelaskan validasi seperti judul terlalu pendek.

**Kasus cek:** buat task dengan project valid lalu reload. Task tetap harus ada karena server menyimpannya. Coba judul `ab`; pastikan pesan validasi muncul dan tombol kembali aktif.

### Langkah C — Ganti ubah/hapus lokal dengan request API (Bagian H1)

1. Impor `updateTask` dan `deleteTask`.
2. Untuk ubah status, kosongkan error aksi lama, kirim `updateTask(id, { status: statusBaru })`, lalu muat ulang daftar dari API setelah sukses.
3. Untuk hapus, tampilkan `window.confirm` terlebih dahulu. Jika pengguna membatalkan, jangan mengirim request. Jika setuju, panggil `deleteTask(id)` lalu muat ulang.
4. Tangkap error aksi dan tampilkan terpisah dari error pemuatan daftar. Kegagalan satu aksi tidak seharusnya menghilangkan seluruh daftar.
5. Jangan menghapus/mengubah state seolah request sukses sebelum server mengonfirmasi, kecuali sengaja menerapkan optimistic UI beserta mekanisme pemulihan bila gagal.

**Kasus cek:** ubah status, reload, dan pastikan nilainya bertahan; hapus dengan Cancel lalu OK; periksa Network untuk PATCH dan DELETE. Uji juga task ID yang tidak ditemukan atau API yang mati agar error tidak disamarkan sebagai sukses.

### Langkah D — Validasi hasil dan simpan pekerjaan (Bagian I)

Jalankan lint dan build jika lingkungan mengizinkan. Hidupkan API serta database untuk pengujian end-to-end. Ikuti langkah Git di instruksi (`git add`, commit, `git pull --rebase`, lalu push) hanya setelah meninjau perubahan dan memastikan file lokal rahasia seperti `.env` tidak ikut dikirim. Instruksi secara eksplisit mengharapkan `.env.example` ada, tetapi `.env` dan `node_modules` tidak masuk ke Git.

## Catatan kepastian

Penjelasan backend dibatasi pada file `main.py`, router, schema, dan helper database yang tersedia. Struktur tabel fisik MySQL tidak dijelaskan karena berkas SQL tidak ditemukan. Perilaku UI yang belum terhubung ke backend dijelaskan sebagai kondisi kode saat ini, bukan sebagai fitur yang sudah berhasil.

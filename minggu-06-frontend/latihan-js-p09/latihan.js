// // Membuat variabel array konstan bernama 'tasks' yang berisi kumpulan objek tugas (to-do list)
// const tasks = [
//   // Objek tugas pertama dengan properti id, judul (title), status pengerjaan, dan tenggat waktu (due_date)
//   { id: 1, title: "Desain halaman utama", status: "done", due_date: "2026-11-20" },
//   // Objek tugas kedua dengan status masih dikerjakan ("doing")
//   { id: 2, title: "Halaman daftar kue", status: "doing", due_date: "2026-11-27" },
//   // Objek tugas ketiga yang belum dikerjakan ("todo") dan belum memiliki tenggat waktu (null)
//   { id: 3, title: "Form pemesanan", status: "todo", due_date: null },
// ];

// // --- 1. Penggunaan .map(), .filter(), dan .find() ---

// // .map() mengambil properti 'title' dari setiap objek tugas menjadi array baru,
// // lalu .join(" | ") menggabungkan semua judul tersebut menjadi satu string yang dipisah tanda " | "
// console.log(tasks.map((t) => t.title).join(" | "));

// // .filter() menyaring tugas yang statusnya BUKAN "done" (!==),
// // lalu .length menghitung jumlah tugas yang tersisa (belum selesai)
// console.log(tasks.filter((t) => t.status !== "done").length);

// // .find() mencari dan mengembalikan SATU objek pertama yang memiliki id === 3
// const tiga = tasks.find((t) => t.id === 3);

// // Mencetak id dan title dari variabel 'tiga' menggunakan template literal (tanda backtick ` `)
// console.log(`Tugas ${tiga.id}: ${tiga.title}`);

// // --- 2. Penggunaan Spread Operator (...) untuk Immutability ---

// // Membuat array baru dengan menyalin semua isi objek tugas (...t);
// // khusus tugas dengan id === 3, properti 'status'-nya ditimpa menjadi "doing" tanpa mengubah array asli 'tasks'
// const baru = tasks.map((t) => (t.id === 3 ? { ...t, status: "doing" } : t));

// // Membandingkan status elemen indeks ke-2 (id: 3) pada array 'baru' ("doing") dan array asli 'tasks' (tetap "todo")
// console.log(baru[2].status, tasks[2].status);

// // --- 3. Object Destructuring dan Nullish Coalescing Operator (??) ---

// // Mengambil properti 'title' dan 'due_date' langsung dari objek 'tiga' ke dalam variabel terpisah
// const { title, due_date } = tiga;

// // Mencetak 'title' dan 'due_date'; karena 'due_date' bernilai null, operator '??' menampilkan teks cadangan "tanpa tenggat"
// console.log(title, due_date ?? "tanpa tenggat");

// Percobaan Ke 2 

// Mendefinisikan fungsi asynchronous bernama 'coba' yang menerima satu parameter berupa alamat 'url'
async function coba(url) {
  // Blok 'try' digunakan untuk mencoba menjalankan kode yang berpotensi menghasilkan error jaringan
  try {
    // Mengirim HTTP request ke 'url' menggunakan fetch() dan menunggu (await) hingga server merespons
    const res = await fetch(url);

    // Mengecek apakah status respons TIDAK sukses (di luar kode HTTP 200–299, misalnya 404 atau 500)
    if (!res.ok) {
      // Membaca dan mengurai body respons JSON dari server (misalnya {"detail": "Task 9999 tidak ditemukan"})
      const body = await res.json();
      // Mencetak kode status HTTP dan pesan detail error dari server ke konsol
      console.log("Server menolak:", res.status, body.detail);
      // Menghentikan eksekusi fungsi lebih awal agar tidak lanjut ke baris "Berhasil"
      return;
    }

    // Jika res.ok bernilai true (status 200–299), cetak status berhasil ke konsol
    console.log("Berhasil:", res.status);
  } catch (e) {
    // Blok 'catch' menangkap error tingkat jaringan (misalnya port salah, server mati, atau tidak ada internet)
    console.log("Tidak bisa menghubungi server:", e.message);
  }
}

// Mendefinisikan fungsi utama 'main' secara asynchronous agar bisa menggunakan 'await' secara berurutan
async function main() {
  // 1. Menguji request ke ID 9999 yang tidak ada -> server merespons dengan status 404 (masuk ke blok !res.ok)
  await coba("http://localhost:8000/v1/tasks/9999");

  // 2. Menguji request ke ID 1 yang tersedia -> server merespons dengan status 200 (berhasil)
  await coba("http://localhost:8000/v1/tasks/1");

  // 3. Menguji request ke port 8001 yang tidak aktif -> gagal terhubung ke server (masuk ke blok catch)
  await coba("http://localhost:8001/v1/tasks");
}

// Memanggil dan menjalankan fungsi utama main()
main();
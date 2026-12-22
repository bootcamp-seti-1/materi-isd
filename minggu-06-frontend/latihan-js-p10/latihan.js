// const tasks = [
//   { id: 1, title: "Desain halaman utama", status: "done", due_date: "2026-11-20" },
//   { id: 2, title: "Halaman daftar kue", status: "doing", due_date: "2026-11-27" },
//   { id: 3, title: "Form pemesanan", status: "todo", due_date: null },
// ];

// // map mengubah tiap elemen, filter menyaring, find mengambil satu
// console.log(tasks.map((t) => t.title).join(" | "));
// console.log(tasks.filter((t) => t.status !== "done").length);
// const tiga = tasks.find((t) => t.id === 3);
// console.log(`Tugas ${tiga.id}: ${tiga.title}`);

// // spread: salin lalu ganti, data asli tidak berubah
// const baru = tasks.map((t) => (t.id === 3 ? { ...t, status: "doing" } : t));
// console.log(baru[2].status, tasks[2].status);

// // destructuring dan nilai cadangan untuk null
// const { title, due_date } = tiga;
// console.log(title, due_date ?? "tanpa tenggat");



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
import { readFileSync } from "node:fs";

// Data sudah dibaca menjadi array of object. Tugasmu: olah array ini (filter, find, dan sebagainya).
const tugas = JSON.parse(readFileSync(new URL("./tugas.json", import.meta.url), "utf8"));

const jumlahDone = tugas.filter((item) => item.status === "done").length;

const tugasPrioritasSatu = tugas.find(
  (item) => item.status === "todo" && item.priority === 1
);

console.log("Jumlah tugas done:", jumlahDone);
console.log("Judul tugas todo priority 1 pertama:", tugasPrioritasSatu?.title);
console.log("Format jawaban CTFd:", `${jumlahDone},${tugasPrioritasSatu?.title ?? ""}`);
console.log("Jumlah seluruh tugas:", tugas.length);
// TODO: tulis kodemu di bawah, lalu jalankan: node soal.js

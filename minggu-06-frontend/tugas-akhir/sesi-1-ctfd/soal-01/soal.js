import { readFileSync } from "node:fs";

// Data sudah dibaca menjadi array of object. Tugasmu: olah array ini (filter, find, dan sebagainya).
const tugas = JSON.parse(readFileSync(new URL("./tugas.json", import.meta.url), "utf8"));

console.log("Jumlah seluruh tugas:", tugas.length);
// TODO: tulis kodemu di bawah, lalu jalankan: node soal.js

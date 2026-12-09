import { readFileSync } from "node:fs";

// Data sudah dibaca menjadi array of object. Tugasmu: olah array ini (filter, find, dan sebagainya).
const tugas = JSON.parse(readFileSync(new URL("./tugas.json", import.meta.url), "utf8"));

console.log("Jumlah seluruh tugas:", tugas.length);

const jumlahDone = tugas.filter((item) => item.status === "done").length;
const tugasTodoPrioritas1 = tugas.find(
  (item) => item.status === "todo" && item.priority === 1,
);

console.log("Jumlah tugas berstatus done:", jumlahDone);
console.log("Tugas pertama berstatus todo dengan priority 1:", tugasTodoPrioritas1.title);

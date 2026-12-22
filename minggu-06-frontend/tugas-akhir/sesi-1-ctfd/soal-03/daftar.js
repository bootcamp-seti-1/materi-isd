const menu = ["Nasi Goreng", "Mi Ayam", "Roti Bakar"];

menu.push("Es Teh");

try {
  menu = [];
} catch (e) {
  console.log("Error:", e.name);
}

console.log("Isi menu sekarang:", menu);
console.log("Panjang menu:", menu.length);

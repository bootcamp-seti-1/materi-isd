const tunda = (ms) => new Promise((selesai) => setTimeout(selesai, ms));

// Pura-pura mengambil harga dari API. Barang bernomor kecil lebih lambat dijawab server.
async function ambilHarga(id) {
  await tunda(50 * (4 - id));
  return id * 10000;
}

async function hitungTotal() {
  let total = 0;

  [1, 2, 3].forEach(async (id) => {
    total += await ambilHarga(id);
    console.log("masuk:", id);
  });

  console.log("TOTAL:", total);
}

hitungTotal();

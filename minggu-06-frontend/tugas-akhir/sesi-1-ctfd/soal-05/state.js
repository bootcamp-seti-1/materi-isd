// Tiruan kecil cara React memutuskan "perlu menggambar ulang atau tidak".
// React membandingkan nilai state yang lama dan yang baru dengan Object.is.
// Kalau keduanya objek/array yang SAMA PERSIS (alamat memori sama), React tidak menggambar ulang.
// "layar" adalah salinan data pada saat gambar ulang terakhir.

function buatState(awal) {
  let nilai = awal;
  let renderUlang = 0;
  let layar = JSON.stringify(awal);

  return {
    ambil: () => nilai,
    set(baru) {
      if (Object.is(nilai, baru)) return; // sama persis: tidak menggambar ulang
      nilai = baru;
      renderUlang += 1;
      layar = JSON.stringify(nilai);
    },
    info: () => ({ renderUlang, layar }),
  };
}

const tugas = buatState([
  { id: 1, status: "todo" },
  { id: 2, status: "todo" },
]);

// Aksi A: tombol "Selesai" pada tugas 1
{
  const daftar = tugas.ambil();
  daftar[0].status = "done";
  tugas.set(daftar);
}

// Aksi B: tombol "Selesai" pada tugas 2
{
  const daftar = tugas.ambil();
  tugas.set(daftar.map((t) => (t.id === 2 ? { ...t, status: "done" } : t)));
}

console.log(tugas.info());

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

# Hari 0 — Pasang Docker Engine di WSL2 (Windows)

Minggu 9 · Persiapan sebelum Sesi 1 · Senin 21 Desember 2026

Panduan ini untuk peserta yang sudah punya WSL2 + Ubuntu tetapi **belum** memasang Docker. Targetnya satu: perintah `docker run --rm hello-world` berhasil di terminal Ubuntu (WSL). Waktu pengerjaan sekitar 20–30 menit, sebagian besar menunggu unduhan.

## Syarat

- WSL2 dengan Ubuntu sudah terpasang
- Ruang disk kosong minimal 10 GB, dan RAM 8 GB atau lebih (bila 8 GB, kerjakan Langkah 6)
- Koneksi internet

Docker yang dipasang di sini adalah **Docker Engine di dalam Ubuntu (WSL2)**, bukan Docker Desktop. Lebih ringan untuk laptop dengan spesifikasi terbatas.

## Langkah 1 — Pastikan WSL2 dan Ubuntu sudah ada

Buka **PowerShell** dan jalankan:

```powershell
wsl -l -v
```

**Yang harus muncul:** Ubuntu dengan kolom `VERSION` bernilai `2`. Bila bernilai `1`, jalankan `wsl --set-version Ubuntu 2`. Bila WSL atau Ubuntu belum ada, minta bantuan trainer (atau jalankan `wsl --install -d Ubuntu` di PowerShell Administrator, lalu restart).

Lalu buka terminal Ubuntu. Semua perintah berikutnya dijalankan di sana.

## Langkah 2 — Perbarui paket Ubuntu

```bash
sudo apt update && sudo apt upgrade -y
```

## Langkah 3 — Pasang Docker Engine

Salin dan jalankan blok per blok.

```bash
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
```

Tambahkan sumber paket Docker (satu perintah panjang, salin utuh):

```bash
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
```

Lalu pasang:

```bash
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Jalan pintas (opsional): `curl -fsSL https://get.docker.com | sudo sh` melakukan hal yang sama dalam satu perintah. Boleh dipakai bila langkah di atas gagal, tetapi pelajari isinya dulu sebelum menjalankan skrip dari internet.

## Langkah 4 — Izinkan pemakaian tanpa `sudo`

```bash
sudo usermod -aG docker $USER
```

**Tutup jendela Ubuntu lalu buka lagi** (atau jalankan `wsl --shutdown` dari PowerShell, lalu buka Ubuntu). Tanpa ini, perintah `docker` akan menjawab `permission denied`.

## Langkah 5 — Jalankan Docker dan uji

Pada Ubuntu terbaru, Docker menyala otomatis. Bila belum, jalankan:

```bash
sudo service docker start
```

Uji:

```bash
docker --version
docker compose version
docker run --rm hello-world
```

**Yang harus muncul:** versi Docker dan Compose, lalu pesan `Hello from Docker!`. Bila itu muncul, kamu siap untuk Bagian A di Hari 1.

`--rm` artinya container dihapus otomatis setelah selesai berjalan, supaya tidak menumpuk sisa container bekas tes.

Bila setiap kali membuka Ubuntu perintah `docker` mengatakan tidak bisa terhubung, jalankan `sudo service docker start` dulu. Itu berarti systemd belum aktif; lihat tabel di bawah.

## Langkah 6 — Batasi memori WSL (khusus laptop 8 GB)

WSL secara bawaan boleh memakai separuh RAM. Agar Windows tidak tersendat saat tiga container berjalan, buat berkas `C:\Users\<nama-kamu>\.wslconfig` (di Notepad, simpan dengan nama persis `.wslconfig`) berisi:

```ini
[wsl2]
memory=4GB
processors=2
```

Terapkan dengan menjalankan `wsl --shutdown` di PowerShell, lalu buka Ubuntu lagi. Laptop 16 GB tidak perlu langkah ini.

## Satu aturan penting

Simpan dan kerjakan proyek **di dalam Ubuntu**, misalnya `~/sakura-tasks`, **bukan** di `/mnt/c/...` (drive Windows). Akses file lintas sistem itu lambat dan membuat build Docker serta `npm` jauh lebih lama. Folder Ubuntu bisa dibuka dari Windows lewat `\\wsl$\Ubuntu\home\<nama>` di File Explorer.

## Jika ada masalah

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `WSL 2 requires an update to its kernel component` | Komponen WSL lama | Di PowerShell: `wsl --update` |
| Error virtualisasi / `0x80070003` / `HCS_E_HYPERV_NOT_INSTALLED` | Virtualisasi mati di BIOS | Masuk BIOS, aktifkan Intel VT-x / AMD SVM (nama bervariasi: Virtualization Technology). Minta bantuan trainer |
| `wsl --install` hanya menampilkan daftar bantuan | Versi Windows terlalu lama | Perbarui Windows lewat Windows Update, ulangi |
| `permission denied ... /var/run/docker.sock` | Belum masuk grup `docker` atau belum membuka ulang terminal | Ulangi Langkah 4, tutup dan buka terminal |
| `Cannot connect to the Docker daemon` | Docker belum menyala | `sudo service docker start` |
| `Failed to connect to bus` / `systemd` tidak aktif | WSL lama tanpa systemd | Di Ubuntu: `sudo tee /etc/wsl.conf <<< $'[boot]\nsystemd=true'`, lalu di PowerShell `wsl --shutdown`, buka Ubuntu lagi |
| `apt update` gagal / tidak bisa resolve nama | DNS atau jaringan kantor/kampus | Coba jaringan lain (hotspot ponsel), ulangi |
| `docker: command not found` | Langkah 3 belum selesai | Ulangi `sudo apt install ...` di Langkah 3 dan baca pesan errornya |

Bila sudah mencoba dan masih tertahan, kirim ke trainer tangkapan layar **perintah terakhir beserta pesan error lengkapnya**.

## Titik cek

- [ ] `wsl -l -v` menunjukkan Ubuntu versi 2 (Langkah 1)
- [ ] `docker --version` dan `docker compose version` menampilkan versi
- [ ] `docker run --rm hello-world` berhasil tanpa `sudo`
- [ ] (laptop 8 GB) `.wslconfig` sudah dibuat

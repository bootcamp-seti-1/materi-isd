# Soal 7 — Kas Kantin Minus

**Tingkat:** Medium · **Poin:** 200
**Folder:** `~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-07`

**Cerita.** Saldo akhir buku kas kantin positif, tetapi Bu Siti bersikeras saldo **pernah minus**. Ada 500 transaksi; mustahil diperiksa satu per satu.

**Bahan.** `saldo.py`.

**Langkah awal.** Ketik di terminal Ubuntu, satu per satu:

```text
cd ~/seti-isd-materi/minggu-08-testing-debugging/tugas-akhir/sesi-1-ctfd/soal-07
```

```text
python3 saldo.py
```

Pakai debugger VS Code dengan **breakpoint bersyarat** (`saldo < 0`), atau cara lain yang kamu pahami.

**Pertanyaan.** Transaksi mana yang **pertama kali** membuat saldo negatif, dan berapa saldonya tepat setelah transaksi itu?

**Cara menjawab.** ID transaksi, lalu saldo, dipisah koma tanpa spasi. Contoh bentuknya: `TRX-0001,-500`. Kirim jawabannya ke CTFd.

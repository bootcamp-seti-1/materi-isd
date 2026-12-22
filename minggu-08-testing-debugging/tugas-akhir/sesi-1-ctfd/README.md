# Sesi 1 — Kuis CTFd Testing, Debugging, dan Logging (60 menit)

10 soal, jawaban berupa teks pendek yang dikirim ke CTFd. Tiap soal punya foldernya sendiri berisi `SOAL.md` dan berkas pendukung.

## Cara mengerjakan

1. Buka terminal Ubuntu, lalu ambil materi terbaru:

    ```text
    cd ~/seti-isd-materi
    ```

    ```text
    git pull --rebase
    ```

2. Buka `SOAL.md` di folder soal (mis. `soal-01`), baca ceritanya, lalu ikuti langkahnya.
3. Kirim jawaban ke CTFd: http://192.168.1.34:8000

Tidak ada server yang perlu dinyalakan dan tidak perlu MySQL. `uv` mengunduh pytest saat pertama kali dipakai, jadi butuh internet.

## Daftar soal

| No | Judul | Tingkat | Poin |
|----|-------|---------|------|
| 1 | Struk yang Meledak | Easy | 100 |
| 2 | Berapa yang Lulus? | Easy | 100 |
| 3 | Yang Lolos Saringan | Easy | 100 |
| 4 | Jejak di Log | Easy | 100 |
| 5 | Tes yang Terlalu Ramah | Medium | 200 |
| 6 | Sudut yang Gelap | Medium | 200 |
| 7 | Kas Kantin Minus | Medium | 200 |
| 8 | Siapa yang Merusak Diskon? | Hard | 300 |
| 9 | Tugas yang Hilang | Hard | 300 |
| 10 | Tes yang Saling Ganggu | Hard | 300 |

## Aturan

- Boleh membuka lembar Hari 1 dan Hari 2, internet, AI, dan bertanya ke trainer. Pahami jawabanmu, karena bisa ditanya.
- Jangan mengubah berkas soal kecuali diminta. Kalau terlanjur: `git checkout -- .` di folder soal itu.
- Jawaban salah boleh dicoba lagi, tapi jangan tebak-tebakan beruntun.

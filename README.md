# API Serving — Little's Law dan Amdahl's Law

Repo ini menjalankan API file statis dalam dua arsitektur sesuai `Kelompok1_APIServing.docx`:

1. **Tugas 1:** satu Node.js/Express pada `localhost:3001`, tanpa load balancer.
2. **Tugas 2:** tiga Node.js/Express di belakang Nginx pada `localhost:8080`.

## Prasyarat

Docker Desktop / Docker Compose, Python 3, dan [k6](https://grafana.com/docs/k6/latest/set-up/install-k6/) terpasang. Di Windows, pastikan Docker Desktop sudah berjalan. Skrip Python hanya menggunakan pustaka standar. Siapkan file uji dengan Node.js: `node dummy-files/generate.js`. File `.bin` diabaikan Git; dibuat ulang saat diperlukan.

## Jalankan eksperimen

Jalankan perintah dari direktori utama proyek. Setiap kombinasi file dan arsitektur memerlukan **5 menit 40 detik**; lima ukuran × dua arsitektur memerlukan sekitar **57 menit**. Jalankan berurutan, jangan dua pengujian beban sekaligus.

```powershell
# Tugas 1: satu node saja
docker compose up --build -d api
python scripts/run-matrix.py single

# Tugas 2: tiga node + load balancer
docker compose --profile lb up --build -d
python tests/verify-lb.py
python scripts/run-matrix.py lb

# Hentikan layanan proyek setelah selesai
docker compose --profile lb down
```

Jika `k6` belum ada di PATH, tambahkan `--k6 "C:\path\to\k6.exe"` pada kedua perintah `run-matrix.py`. Skrip juga menerima `--vus 20` untuk percobaan concurrency tambahan, dan `--sizes 1kb 10kb` bila hanya ingin sebagian ukuran. Setelan bawaan tetap 10 VU dan jeda 1 detik per VU, sesuai pengujian awal; `--think-time 0` menghilangkan jeda tetapi **mengubah beban dan tidak boleh dicampur** dengan hasil bawaan.

## Hasil dan interpretasi

- [`docs/little-law.md`](docs/little-law.md): arsitektur Tugas 1 dan cara menghitung `L = λW`.
- [`docs/amdahl-law.md`](docs/amdahl-law.md): arsitektur Tugas 2 dan cara menghitung speedup.
- [`docs/hasil-eksperimen.md`](docs/hasil-eksperimen.md): pengujian awal 1 KB pada Node.js lokal (bukan bagian matriks Docker).
- `docs/results/`: ringkasan mentah k6 (`.json`) dan tabel hasil (`.csv`) dari setiap arsitektur; log `.log` lokal tidak dilacak Git.
- `docs/hasil-tugas.md`: laporan ringkas perbandingan pengujian terbaru.

Angka pada DOCX lama berasal dari skenario uji berbeda. Jangan mencampurkannya dengan hasil baru atau mengklaim speedup tanpa pengukuran pada kedua arsitektur dengan skenario sama.

# Hasil eksperimen k6 — Tugas 1 Little's Law

Pengujian dilakukan pada 22 Desember 2026 di komputer lokal (Windows), menggunakan server Node.js tunggal pada `http://localhost:3001`, tanpa load balancer. Alat uji: k6 v2.4.0. Data lengkap ada di [`k6-1kb-summary.json`](k6-1kb-summary.json).

## Skenario yang dijalankan

- Skrip: `tests/little-law.js`, dengan `FILE_SIZE=1kb` (`GET /files/1kb.bin`).
- Jumlah pengguna virtual (VU): naik ke 10 selama 30 detik, tetap 10 selama 5 menit, turun ke 0 selama 10 detik. Total: **5 menit 40 detik**.
- Setiap VU menunggu `sleep(1)` (1 detik) setelah setiap request.
- Perintah: `k6 run --summary-export=docs/k6-1kb-summary.json -e FILE_SIZE=1kb tests/little-law.js`.

## Hasil

| Metrik | Nilai |
| --- | ---: |
| Total request | 3.198 |
| Throughput rata-rata (seluruh tes) | 9,404 request/detik |
| Latency rata-rata (`http_req_duration`) | 2,149 ms |
| Latency median | 1,747 ms |
| Latency p95 | 4,540 ms |
| Latency maksimum | 33,995 ms |
| Request gagal | 0 dari 3.198 (0%) |
| Threshold `http_req_failed < 5%` | Lulus |

Estimasi Little's Law untuk **request yang sedang diproses**: `L = λ × W = 9,403607 request/detik × 0,002149482 detik ≈ 0,0202 request`. Ini **bukan** berarti pengguna virtualnya hanya 0,0202: ada 10 VU, tetapi sebagian besar waktu mereka sedang `sleep(1)`, bukan menunggu request. Angka di atas juga merupakan rata-rata seluruh tes, termasuk tahap naik/turun, sehingga hanya ilustrasi awal, bukan pembuktian kondisi stabil yang ketat.

**Cakupan:** Ini baru satu percobaan dengan file 1 KB dan puncak 10 VU. Untuk membandingkan pengaruh ukuran file dan concurrency sesuai rencana di `docs/little-law.md`, perlu percobaan tambahan pada ukuran file lain dan variasi jumlah VU; hasilnya belum tersedia.

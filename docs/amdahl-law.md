# Tugas 2 — Tiga Node dan Nginx Load Balancer

## Arsitektur

`k6 → localhost:8080 (Nginx) → api:3001 / api2:3002 / api3:3003`. Tiga proses Express melayani file yang sama; Nginx memakai upstream round-robin dan memberi header `X-Upstream` untuk memverifikasi node tujuan. Konfigurasi ada di `compose.yaml` dan `nginx/default.conf`. Ketiga node tetap berada pada **satu komputer fisik** sehingga berbagi CPU, memori, dan I/O.

## Metode dan perhitungan

Untuk setiap ukuran file dan skenario VU yang identik, bandingkan throughput Tugas 1 (`λ1`) dengan Tugas 2 (`λ3`): **speedup terukur `S = λ3 / λ1`**. Bandingkan pula latency p90/p95, total request, dan error rate. Gunakan k6 `tests/little-law.js` selama 5 menit fase stabil pada kedua arsitektur; endpoint Tugas 2 adalah `http://localhost:8080`. Jangan jalankan kedua tes beban bersamaan.

Prediksi model Amdahl untuk 3 node ialah `S = 1 / ((1-P) + P/3)`, dengan `P` bagian kerja yang bisa diparalelkan. Jika pengukuran memberi `1 < S ≤ 3`, *perkiraan* `P = (1 - 1/S) / (1 - 1/3)` hanya berlaku bila asumsi model terpenuhi (beban identik, sumber daya independen, overhead tetap). Jika `S ≤ 1`, menurunnya kinerja menunjukkan overhead/bottleneck dan **tidak** berarti `P` negatif secara fisik. Meningkatkan jumlah node di satu mesin tidak otomatis menggandakan sumber daya fisik; hasil tersebut menguji batas penskalaan, bukan pembuktian nilai `P` yang pasti.

Jalankan `python tests/verify-lb.py` untuk melihat bahwa permintaan dapat mencapai ketiga node. Nilai hasil baru dirangkum di `docs/hasil-tugas.md`, sedangkan data k6 mentah ada di `docs/results/`. Tabel lama dalam DOCX adalah data historis, bukan hasil ulang yang sudah diverifikasi.

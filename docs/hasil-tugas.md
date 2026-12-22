# Hasil Tugas 1 & 2 — Pengujian Ulang

Sumber: data mentah `docs/results/single-*-10vu.json` dan `docs/results/lb-*-10vu.json`; ringkasan `single-10vu.csv` dan `lb-10vu.csv`. Ini **hasil pengukuran ulang**, bukan angka lama yang tercantum dalam `Kelompok1_APIServing.docx`.

Kedua arsitektur diuji bergiliran di komputer yang sama (Docker Desktop), dengan k6 v2.4.0, 10 VU puncak, `sleep(1)`, serta 30 detik ramp-up + 5 menit stabil + 10 detik ramp-down **per ukuran file**. Metrik k6 di bawah adalah rata-rata **seluruh** 5 menit 40 detik, termasuk ramp, bukan khusus 5 menit stabil. Setiap ukuran 1 KB, 10 KB, 100 KB, 1 MB, 10 MB diuji di kedua arsitektur.

## Tugas 1 — Satu node, port 3001

| File | Request | req/s (λ) | Rata-rata W (ms) | p90 (ms) | p95 (ms) | Gagal | L = λW |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1kb | 3153 | 9.25 | 16.715 | 28.007 | 50.011 | 0.00% | 0.1546 |
| 10kb | 3176 | 9.32 | 9.956 | 13.782 | 17.027 | 0.00% | 0.0928 |
| 100kb | 3161 | 9.295 | 14.248 | 21.194 | 24.924 | 0.00% | 0.1324 |
| 1mb | 2982 | 8.753 | 75.708 | 101.808 | 122.56 | 0.00% | 0.6627 |
| 10mb | 1760 | 5.171 | 824.216 | 1276.575 | 1791.78 | 0.00% | 4.262 |

Little's Law: `L = λ (request/detik) × W (detik)` memakai **rata-rata** `http_req_duration`, bukan p90/p95. Contoh pada file 1 KB: `9.25 × 0.016715 ≈ 0.1546` request dalam proses secara rata-rata. Angka ini tidak harus sama dengan 10 VU, sebab ada jeda 1 detik setelah tiap request.

## Tugas 2 — Tiga node + Nginx, port 8080

| File | Request | req/s (λ) | Rata-rata W (ms) | p90 (ms) | p95 (ms) | Gagal | L = λW |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1kb | 3150 | 9.257 | 17.069 | 17.883 | 25.481 | 0.00% | 0.158 |
| 10kb | 3090 | 9.064 | 34.944 | 93.168 | 151.825 | 0.00% | 0.3167 |
| 100kb | 3094 | 9.089 | 35.115 | 45.593 | 75.459 | 0.00% | 0.3191 |
| 1mb | 2969 | 8.706 | 81.181 | 138.754 | 181.204 | 0.00% | 0.7068 |
| 10mb | 1591 | 4.661 | 1022.868 | 2102.954 | 2429.004 | 0.00% | 4.7674 |

Pada pengujian fungsi, 12 request ke `:8080/status` didistribusikan 4/4/4 ke `api`, `api2`, dan `api3` (diverifikasi dari header `X-Upstream`). Pengujian itu memastikan tiga backend terpakai; bukan jaminan pembagian sempurna pada setiap uji beban.

## Perbandingan dan Amdahl's Law

| File | Satu node (req/s) | Tiga node + Nginx (req/s) | Speedup S = λ3/λ1 |
| --- | ---: | ---: | ---: |
| 1kb | 9.250 | 9.257 | 1.001× |
| 10kb | 9.320 | 9.064 | 0.973× |
| 100kb | 9.295 | 9.089 | 0.978× |
| 1mb | 8.753 | 8.706 | 0.995× |
| 10mb | 5.171 | 4.661 | 0.901× |

Speedup diukur dari throughput pada ukuran file dan parameter tes yang sama. Model ideal Amdahl untuk tiga sumber daya independen adalah `S = 1 / ((1-P) + P/3)` dan batas atasnya `3×`; tiga proses di komputer yang sama berbagi CPU/I/O serta menambah overhead Nginx. **Angka speedup terukur saja tidak membuktikan bagian paralel P**. Jika `S ≤ 1`, model paralelisasi sederhana tidak dapat dipakai untuk mengklaim `P` negatif.

### Batas interpretasi

- Jeda `sleep(1)` dan maksimum 10 VU dapat membatasi throughput sebelum server jenuh. Karena itu hasil ini membandingkan dua arsitektur **pada beban yang didefinisikan**, bukan mengukur kapasitas maksimum atau membuktikan speedup ideal.
- `λ × W` pada tabel memperkirakan request yang sedang diproses selama tes; tidak langsung mengukur jumlah request saat fase stabil, dan tidak identik dengan jumlah VU (yang juga sedang tidur).
- Angka di DOCX berasal dari tes lain (sekitar 90 detik dan throughput jauh lebih tinggi), sehingga **tidak boleh dicampur** dengan angka baru untuk menghitung speedup.

## Variasi jumlah pengguna virtual (file 1 MB)

| Arsitektur | VU | req/s | Rata-rata W (ms) | L = λW | Gagal |
| --- | ---: | ---: | ---: | ---: | ---: |
| single | 10 | 8.753 | 75.708 | 0.6627 | 0.00% |
| lb | 10 | 8.706 | 81.181 | 0.7068 | 0.00% |
| single | 20 | 15.934 | 179.866 | 2.8659 | 0.00% |
| lb | 20 | 15.826 | 188.178 | 2.9782 | 0.00% |

Perbandingan 10 vs 20 VU memakai file dan durasi yang sama; VU bukan jumlah request *in-flight* karena adanya `sleep(1)`.

# Tugas 1 — Bukti Little's Law

**Rumus yang dibuktikan:**
`Concurrency (L) = Throughput (λ) × Latency (W)`

---

## Arsitektur

Menjalankan **1 server tunggal (Single Node)** **tanpa Load Balancer**, yaitu langsung menembak port aplikasi `:3001`.

```
   [Alat uji beban]  ──►  http://localhost:3001   ──►   [Server API (Express)]
   (k6 / Locust / ab)          │                            serve file dummy
                               └── LANGSUNG ke port :3001, tidak lewat pintu lain
```

Ciri penting arsitektur ini:

1. **Satu titik saja.** Ada tepat satu server di port `3001`, tidak ada cadangan/backup.
2. **Tanpa Load Balancer.** Penguji beban mengakses langsung endpoint aplikasi. Tidak ada `:8080` (itu arsitektur Tugas 2 dengan Nginx).
3. **Kenapa murni sendirian?** Agar semua request menumpuk di satu server. Jika ada pembagi beban, concurrency (`L`) tidak menumpuk dan rumus Little's Law sulit dibuktikan.
4. **Yang diuji:** lima ukuran file (`1KB`, `10KB`, `100KB`, `1MB`, `10MB`) dan jumlah pengguna virtual. Perubahan throughput, latency, dan error harus dibaca dari hasil tes; file besar tidak otomatis berarti request di-*drop*.

---

## Metode pengujian

Server Express melayani file hasil `node dummy-files/generate.js`. Pengujian memakai `tests/little-law.js` dengan 30 detik naik ke 10 VU, 5 menit stabil, dan 10 detik turun (total 5 menit 40 detik) **per ukuran file**. Setiap VU menunggu 1 detik di antara request. Pengujian Tugas 1 memakai `http://localhost:3001` secara langsung; `nginx`, `api2`, dan `api3` harus dihentikan untuk menghindari beban tambahan.

Little's Law menggunakan **rata-rata** latency (detik) dan throughput (request/detik): `L = λ × W`. Hasilnya adalah rata-rata request yang sedang ada dalam sistem, **bukan** jumlah VU k6. Selama `sleep(1)`, VU tidak sedang menunggu respons server. p90/p95 berguna untuk membahas ekor latency tetapi tidak boleh disubstitusikan sebagai `W` rata-rata pada rumus ini. Untuk bukti yang lebih ketat, metrik harus dikumpulkan khusus fase stabil; CSV k6 yang disimpan saat ini adalah rata-rata seluruh percobaan termasuk ramp-up/ramp-down.

Hasil percobaan awal 1 KB di server lokal ada di [`hasil-eksperimen.md`](hasil-eksperimen.md). Hasil matriks terbaru tersimpan di `docs/results/` dan dirangkum di `docs/hasil-tugas.md` setelah pengujian kedua arsitektur selesai. Angka historis dalam `Kelompok1_APIServing.docx` berasal dari konfigurasi tes lain dan tidak dianggap hasil pengukuran ulang ini.

"""Build a comparison report from matched single-node and load-balanced k6 CSVs."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs" / "results"
SIZES = ("1kb", "10kb", "100kb", "1mb", "10mb")


def load(phase):
    path = RESULTS / f"{phase}-10vu.csv"
    with path.open(encoding="utf-8", newline="") as source:
        rows = {row["file"]: row for row in csv.DictReader(source)}
    if set(rows) != set(SIZES):
        raise ValueError(f"{path} must contain all five sizes: {SIZES}")
    for size, row in rows.items():
        if row["vus_max"] != "10" or row["exit_code"] != "0":
            raise ValueError(f"{path}: invalid/incomplete test for {size}")
    return rows


def table(rows):
    lines = [
        "| File | Request | req/s (λ) | Rata-rata W (ms) | p90 (ms) | p95 (ms) | Gagal | L = λW |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for size in SIZES:
        r = rows[size]
        lines.append(
            f"| {size} | {r['requests']} | {r['req_per_s']} | {r['avg_ms']} | "
            f"{r['p90_ms']} | {r['p95_ms']} | {100*float(r['error_rate']):.2f}% | "
            f"{r['in_flight_little']} |"
        )
    return "\n".join(lines)


def main():
    single, lb = load("single"), load("lb")
    compare = [
        "| File | Satu node (req/s) | Tiga node + Nginx (req/s) | Speedup S = λ3/λ1 |",
        "| --- | ---: | ---: | ---: |",
    ]
    for size in SIZES:
        a = float(single[size]["req_per_s"])
        b = float(lb[size]["req_per_s"])
        compare.append(f"| {size} | {a:.3f} | {b:.3f} | {b/a:.3f}× |")

    report = f"""# Hasil Tugas 1 & 2 — Pengujian Ulang

Sumber: data mentah `docs/results/single-*-10vu.json` dan `docs/results/lb-*-10vu.json`; ringkasan `single-10vu.csv` dan `lb-10vu.csv`. Ini **hasil pengukuran ulang**, bukan angka lama yang tercantum dalam `Kelompok1_APIServing.docx`.

Kedua arsitektur diuji bergiliran di komputer yang sama (Docker Desktop), dengan k6 v2.4.0, 10 VU puncak, `sleep(1)`, serta 30 detik ramp-up + 5 menit stabil + 10 detik ramp-down **per ukuran file**. Metrik k6 di bawah adalah rata-rata **seluruh** 5 menit 40 detik, termasuk ramp, bukan khusus 5 menit stabil. Setiap ukuran 1 KB, 10 KB, 100 KB, 1 MB, 10 MB diuji di kedua arsitektur.

## Tugas 1 — Satu node, port 3001

{table(single)}

Little's Law: `L = λ (request/detik) × W (detik)` memakai **rata-rata** `http_req_duration`, bukan p90/p95. Contoh pada file 1 KB: `{single['1kb']['req_per_s']} × {float(single['1kb']['avg_ms'])/1000:.6f} ≈ {single['1kb']['in_flight_little']}` request dalam proses secara rata-rata. Angka ini tidak harus sama dengan 10 VU, sebab ada jeda 1 detik setelah tiap request.

## Tugas 2 — Tiga node + Nginx, port 8080

{table(lb)}

Pada pengujian fungsi, 12 request ke `:8080/status` didistribusikan 4/4/4 ke `api`, `api2`, dan `api3` (diverifikasi dari header `X-Upstream`). Pengujian itu memastikan tiga backend terpakai; bukan jaminan pembagian sempurna pada setiap uji beban.

## Perbandingan dan Amdahl's Law

{chr(10).join(compare)}

Speedup diukur dari throughput pada ukuran file dan parameter tes yang sama. Model ideal Amdahl untuk tiga sumber daya independen adalah `S = 1 / ((1-P) + P/3)` dan batas atasnya `3×`; tiga proses di komputer yang sama berbagi CPU/I/O serta menambah overhead Nginx. **Angka speedup terukur saja tidak membuktikan bagian paralel P**. Jika `S ≤ 1`, model paralelisasi sederhana tidak dapat dipakai untuk mengklaim `P` negatif.

### Batas interpretasi

- Jeda `sleep(1)` dan maksimum 10 VU dapat membatasi throughput sebelum server jenuh. Karena itu hasil ini membandingkan dua arsitektur **pada beban yang didefinisikan**, bukan mengukur kapasitas maksimum atau membuktikan speedup ideal.
- `λ × W` pada tabel memperkirakan request yang sedang diproses selama tes; tidak langsung mengukur jumlah request saat fase stabil, dan tidak identik dengan jumlah VU (yang juga sedang tidur).
- Angka di DOCX berasal dari tes lain (sekitar 90 detik dan throughput jauh lebih tinggi), sehingga **tidak boleh dicampur** dengan angka baru untuk menghitung speedup.
"""
    extra_single = RESULTS / "single-20vu.csv"
    extra_lb = RESULTS / "lb-20vu.csv"
    if extra_single.exists() and extra_lb.exists():
        extra = []
        for phase, path in (("single", extra_single), ("lb", extra_lb)):
            with path.open(encoding="utf-8", newline="") as source:
                rows = list(csv.DictReader(source))
            if len(rows) != 1 or rows[0]["file"] != "1mb" or rows[0]["vus_max"] != "20" or rows[0]["exit_code"] != "0":
                raise ValueError(f"Unexpected 20-VU results in {path}")
            extra.append((phase, rows[0]))
        report += """
## Variasi jumlah pengguna virtual (file 1 MB)

| Arsitektur | VU | req/s | Rata-rata W (ms) | L = λW | Gagal |
| --- | ---: | ---: | ---: | ---: | ---: |
"""
        for phase, r in (("single", single["1mb"]), ("lb", lb["1mb"]), *extra):
            report += (f"| {phase} | {r['vus_max']} | {r['req_per_s']} | {r['avg_ms']} | "
                       f"{r['in_flight_little']} | {100*float(r['error_rate']):.2f}% |\n")
        report += "\nPerbandingan 10 vs 20 VU memakai file dan durasi yang sama; VU bukan jumlah request *in-flight* karena adanya `sleep(1)`.\n"
    out = ROOT / "docs" / "hasil-tugas.md"
    out.write_text(report, encoding="utf-8")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()

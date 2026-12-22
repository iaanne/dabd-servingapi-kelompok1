"""Run the five file sizes against one architecture using the 5-minute k6 test."""

import argparse
import csv
import json
import shutil
import subprocess
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SIZES = ("1kb", "10kb", "100kb", "1mb", "10mb")
FIELDS = (
    "file", "vus_max", "requests", "req_per_s", "avg_ms", "p90_ms",
    "p95_ms", "error_rate", "in_flight_little", "exit_code",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("single", "lb"))
    parser.add_argument("--k6", default=shutil.which("k6"), help="Path to k6.exe")
    parser.add_argument("--vus", type=int, default=10)
    parser.add_argument("--think-time", type=float, default=1)
    parser.add_argument("--sizes", nargs="+", choices=SIZES, default=SIZES)
    args = parser.parse_args()
    if not args.k6 or not Path(args.k6).is_file():
        parser.error("k6 not found: install it or pass --k6 PATH")
    if args.vus < 1 or args.think_time < 0:
        parser.error("--vus must be positive and --think-time non-negative")

    base = "http://localhost:3001" if args.phase == "single" else "http://localhost:8080"
    think_suffix = "" if args.think_time == 1 else f"-think{args.think_time:g}s"
    out = ROOT / "docs" / "results"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    try:
        for size in args.sizes:
            url = f"{base}/files/{size}.bin"
            with urlopen(Request(url, method="HEAD"), timeout=15) as response:
                if response.status != 200:
                    raise RuntimeError(f"{url}: HTTP {response.status}")
            name = f"{args.phase}-{size}-{args.vus}vu{think_suffix}"
            summary = out / f"{name}.json"
            log = out / f"{name}.log"  # ignored by git; raw summary JSON is retained
            command = [
                args.k6, "run", f"--summary-export={summary}",
                "-e", f"FILE_SIZE={size}", "-e", f"BASE_URL={base}",
                "-e", f"VUS={args.vus}", "-e", f"THINK_TIME={args.think_time}",
                str(ROOT / "tests" / "little-law.js"),
            ]
            print(f"Running {name} (5m40s): {url}", flush=True)
            with log.open("w", encoding="utf-8") as output:
                result = subprocess.run(command, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT)
            if not summary.exists():
                raise RuntimeError(f"No summary for {name}; inspect {log}")
            metrics = json.loads(summary.read_text(encoding="utf-8"))["metrics"]
            rate = metrics["http_reqs"]["rate"]
            avg = metrics["http_req_duration"]["avg"]
            row = dict(
                file=size, vus_max=args.vus, requests=metrics["http_reqs"]["count"],
                req_per_s=round(rate, 3), avg_ms=round(avg, 3),
                p90_ms=round(metrics["http_req_duration"]["p(90)"], 3),
                p95_ms=round(metrics["http_req_duration"]["p(95)"], 3),
                error_rate=round(metrics["http_req_failed"]["value"], 6),
                in_flight_little=round(rate * avg / 1000, 4),
                exit_code=result.returncode,
            )
            rows.append(row)
            print(row, flush=True)
            if result.returncode:
                raise RuntimeError(f"k6 failed ({result.returncode}) for {name}; inspect {log}")
    finally:
        if rows:
            csv_path = out / f"{args.phase}-{args.vus}vu{think_suffix}.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as output:
                writer = csv.DictWriter(output, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(rows)
            print(f"Saved {csv_path}", flush=True)


if __name__ == "__main__":
    main()

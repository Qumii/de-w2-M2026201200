import subprocess
import sys
import time
import statistics

student_id = sys.argv[1] if len(sys.argv) > 1 else "M2026201200"

def measure(command, label):
    times = []
    for i in range(3):
        start = time.perf_counter()
        result = subprocess.run(command, capture_output=True,encoding="utf-8", text=True)
        elapsed = time.perf_counter() - start
        if result.returncode != 0:
            print(result.stderr)
            raise SystemExit(result.returncode)
        times.append(elapsed)
    print(f"{label} vaxtları: {[round(x, 4) for x in times]} saniyə")
    print(f"{label} orta vaxt: {statistics.mean(times):.4f} saniyə")

measure([sys.executable, "clean_analysis.py", student_id], "Pandas")
measure([sys.executable, "polars_solution.py", student_id], "Polars")

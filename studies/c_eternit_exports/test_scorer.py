"""Runs score.py on made-up numbers in a temporary folder, to find crashes before the freeze. No real revenue or customs amount is read."""
import csv, os, random, shutil, subprocess, sys, tempfile
random.seed(1); d = tempfile.mkdtemp(); here = os.path.dirname(os.path.abspath(__file__)); shutil.copy(os.path.join(here, "score.py"), d)
def w(n, rows): csv.writer(open(os.path.join(d, n), "w", newline="")).writerows(rows)
Q = [f"{y}Q{k}" for y in range(2013, 2027) for k in range(1, 5)][:-1]
w("customs_reais.csv", [["month", "kg", "fob_usd", "rate"]] + [[f"{y}-{m:02d}", *(["", ""] if y < 2014 or (y == 2019 and 3 < m < 11) else [random.randint(5, 15) * 10**6, random.randint(3, 9) * 10**6]), 3 + random.random()] for y in range(2013, 2027) for m in range(1, 13)])
w("revenue.csv", [["quarter", "rm"]] + [[q, "" if q in ("2019Q2", "2019Q3") else random.randint(40, 120)] for q in Q])
w("tonnes.csv", [["quarter", "tonnes_k"]] + [[q, random.randint(20, 50)] for q in Q])
w("plan.csv", [["quarter", "reading", "tonnes_k"], ["2025Q2", "budget", 45]])
r = subprocess.run([sys.executable, "-X", "utf8", "score.py"], cwd=d, capture_output=True, text=True, encoding="utf8"); print(r.stdout[:3500], "\n...\n", r.stdout[-1500:], r.stderr); shutil.rmtree(d)

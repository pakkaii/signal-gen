"""Runs score.py's functions on made-up inputs, so that the scorer is proven before any real figure is tabled."""
import csv, pathlib, random, shutil, tempfile, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; random.seed(1)
root = pathlib.Path(tempfile.mkdtemp()); t = root / "c_tesla_stock"; t.mkdir(); shutil.copytree(H.parent / "c_tesla_revenue", root / "c_tesla_revenue", ignore=shutil.ignore_patterns("data"))
shutil.copy(H / "score.py", t)
QS = [f"{y}Q{q}" for y in range(2013, 2027) for q in (1, 2, 3, 4)][:-1]
def w(n, h, rows):
    with open(t / n, "w", newline="") as f: c = csv.writer(f); c.writerow(h); c.writerows(rows)
w("stock.csv", ["quarter", "value", "print_date", "source"], [[q, 1000 + 50 * i + random.randint(-99, 99), f"{int(q[:4]) + (q[5] == '4')}-{dict(zip('1234', ('05', '08', '11', '03')))[q[5]]}-01", "made up"] for i, q in enumerate(QS)])
w("cost.csv", ["quarter", "auto_cost", "days_of_supply", "source"], [[q, 1000 + 20 * i, 15 + i % 3 if q > "2019" else "", "x"] for i, q in enumerate(QS)])
w("extras.csv", ["quarter", "production", "prod_sx", "source"], [["2016Q1", 15000, 15000, "x"]]); w("guided_gap.csv", ["quarter", "gap", "words", "source"], [["2019Q1", 10000, "x", "x"]])
print(subprocess.run([sys.executable, "-X", "utf8", str(t / "score.py")], capture_output=True, text=True).stdout[:9000]); shutil.rmtree(root)

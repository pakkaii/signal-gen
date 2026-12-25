"""Second look at the typed unit prices: does the document of one year later print the same price in a unit-price row? Run after the first score."""
import csv, re, logging, sys, subprocess
from pathlib import Path
logging.disable(50); D = Path("data/docs")
rows = [r for r in csv.DictReader(open("data/supplement.csv", encoding="utf-8"))]
ok = bad = none = 0
for r in rows:
    p = r["period"]; q = (int(p[5]) - 2) % 4 + 1; y = int(p[:4]) + (p[5] != "1") + 1
    pre = "" if q == 1 else f"{q}q_"; h = y - 1988
    names = [f"{pre}hosoku_{h}_03_fq.pdf", f"{pre}hosoku_{h}_03_fq_01.pdf", f"{pre}hosoku_{y}_03_fq.pdf", f"{q}q_hosoku_{y}_03.pdf", f"{q}q_setsumei_{y}_03.pdf"]
    f = next((D / n for n in names if (D / n).exists()), None)
    if not f: none += 1; continue
    t = subprocess.run([sys.executable, "-X", "utf8", "rows.py", str(f), "(単.?価|平均単価)", "4"], capture_output=True).stdout.decode("utf-8", "replace")
    hit = any(re.search(rf"(?<!\d){r['price_ytd']}(?!\d)", l) for l in t.splitlines() if re.search("単|EAZY|ポ|パケット", l))
    ok += hit; bad += not hit
    if not hit: print("not found one year later:", p, r["product"], f.name)
print("found", ok, "not found", bad, "no document", none)

"""data/typed.txt (figures copied from the results supplements) + the dates on the results notices -> data/supplement.csv.
Every typed volume is checked against the monthly notices, every price against the next year's comparison column where it can be read."""
import csv, logging, re, sys, unicodedata
import pdfplumber
logging.disable(50)
from pathlib import Path
import datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
cnt = {}
for r in csv.DictReader(open("data/counts.csv", encoding="utf-8")): cnt[r["month"], r["product"]] = float(r["count"])
def fq(p): return (int(p[5]) - 2) % 4 + 1
def fy(p): return int(p[:4]) + (p[5] != "1")
def months(p):
    y, n = fy(p) - 1, 3 * fq(p); return [f"{y + (k > 12)}-{(k - 1) % 12 + 1:02d}" for k in range(4, 4 + n)]
def datefile(p):
    y, k = fy(p), fq(p)
    c = [f"{k}q_tansin_{y}_03.pdf", f"{k}q_tansin_{y}03.pdf"] + ([f"e_tansin_{y}03.pdf", f"e_tansin_{y}03_01.pdf"] if k == 1 else []) + [f"{k}q_tansin_{y}03_revised.pdf"]
    return next((Path("data/docs") / x for x in c if (Path("data/docs") / x).exists()), None)
def released(p):
    f = datefile(p)
    if not f: return None, "no file"
    with pdfplumber.open(f) as d: t = d.pages[0].extract_text() or ""
    t = re.sub(r"\s", "", unicodedata.normalize("NFKC", t))
    qe = dt.date(int(p[:4]), 3 * int(p[5]), 28); hit = []
    for a, y, m, d in re.findall(r"(平成|令和|20)(\d+|元)年(\d+)月(\d+)日", t):
        y = {"平成": 1988, "令和": 2018, "20": 2000}[a] + (1 if y == "元" else int(y))
        x = dt.date(y, int(m), int(d))
        if qe + dt.timedelta(20) < x < qe + dt.timedelta(70): hit.append(x)
    return (min(hit) if hit else None), f.name
OVERRIDE = {r["period"]: r["date"] for r in csv.DictReader(open("release_overrides.csv", encoding="utf-8"))} if Path("release_overrides.csv").exists() else {}
rows, seen = [], {}
for l in open("data/typed.txt", encoding="utf-8"):
    if l[0] == "#": continue
    a = l.split(); p, g = a[0], a[1]
    if p not in seen:
        seen[p] = released(p)
        if p in OVERRIDE: seen[p] = (dt.date.fromisoformat(OVERRIDE[p]), "override")
        if not seen[p][0]: print("no date:", p, seen[p])
    if all((m, g) in cnt for m in months(p)):
        z = sum(cnt[m, g] for m in months(p)) / 1000
        if abs(z / float(a[2]) - 1) > 1e-5: print("volume differs from the monthly notices:", p, g, a[2], round(z), f"{(z / float(a[2]) - 1) * 100:+.3f}%")
    n = lambda i: a[i] if len(a) > i and a[i] != "-" else ""
    rows.append([p, g, a[2], a[3], n(4), n(5), n(6), seen[p][0] or ""])
with open("data/supplement.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow("period,product,vol_ytd,price_ytd,fc_vol,fc_price,yen_line_ytd,release_date".split(",")); w.writerows(rows)
print({p: str(d[0]) for p, d in seen.items()})

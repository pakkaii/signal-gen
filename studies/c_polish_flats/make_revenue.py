"""data/revenue.csv: Lokum from its own report pages (running totals, first printed); Atal and Develia from the quarterly table of
biznesradar.pl, checked here against the running totals first printed in press articles on the results and on Atal's own pages."""
import csv, glob, html, re, sys
from text import plain
sys.stdout.reconfigure(encoding="utf8")
out = []
def fin(t):
    s = open(f"data/fin_br/raporty-finansowe-rachunek-zyskow-i-strat_{t}_q_0.html", encoding="utf8").read()
    T = s[s.find('class="report-table"'):]
    q = re.findall(r"20\d\d/Q\d", T.split("</tr>")[0])
    cells = lambda r: [re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", x))).strip() for x in re.findall(r'<td class="h[^"]*"[^>]*>(.*?)</td>', r, re.S)]
    rev = cells(re.search(r'data-field="IncomeRevenues".*?</tr>', T, re.S).group(0))
    row = re.search(r"Data publikacji.*?</tr>", T, re.S).group(0)
    d = re.findall(r"20\d\d-\d\d-\d\d", row)
    assert len(q) == len(rev) == len(d), (len(q), len(rev), len(d))
    num = lambda x: int(re.match(r"-?[\d ]+", x).group(0).replace(" ", "")) / 1000
    return {a.replace("/", ""): (num(b), c) for a, b, c in zip(q, rev, d)}
F = {"atal": fin("atal"), "develia": fin("dvl"), "lokum": fin("lkd")}
PRESS = __import__("json").load(open("data/press_totals.json", encoding="utf8"))     # typed from press articles; kept local
for c, s in PRESS.items():
    v = s.split(); bad = 0
    for q, y in zip(v[::2], v[1::2]):
        t = sum(F[c][q[:5] + str(k)][0] for k in range(1, int(q[-1]) + 1))
        if abs(t - float(y)) > max(.15, .006 * float(y) if float(y) == int(float(y)) else 0): bad += 1; print("DIFFERS", c, q, "table", round(t, 2), "first printed", y)
    print(c, len(v) // 2, "running totals checked,", bad, "differ")
lk = {}
for r in csv.DictReader(open("data/rev_ytd_lokum.csv")):
    k = (int(r["year"]), int(r["quarters"])); own = r["kind"] == "own"
    if k not in lk or (own and not lk[k][2]): lk[k] = (float(r["ytd"]), r["printed"], own)
bad = 0
for q in ("2015Q1", "2015Q2", "2015Q3", "2015Q4"): out.append(["lokum", q, *F["lokum"][q], "biznesradar quarterly table"])   # first printed; no figures on the web pages
for (y, k), (v, d, own) in sorted(lk.items()):
    if y == 2015: continue
    q = f"{y}Q{k}"
    if k > 1 and (y, k - 1) not in lk: continue
    x = v - (lk[(y, k - 1)][0] if k > 1 else 0)
    if q in F["lokum"] and abs(x - F["lokum"][q][0]) > .002: bad += 1; print("DIFFERS lokum", q, x, F["lokum"][q])
    out.append(["lokum", q, round(x, 3), d if own else F["lokum"][q][1], "own report page" + ("" if own else ", next year's comparative; date from biznesradar")])
print("lokum", len(out), "quarters against biznesradar,", bad, "differ")
for c in ("atal", "develia"):
    for q, (v, d) in sorted(F[c].items()):
        if q >= "2013Q1": out.append([c, q, v, d, "biznesradar quarterly table"])
with open("data/revenue.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("company,quarter,revenue,results_date,source".split(",")); w.writerows(out)

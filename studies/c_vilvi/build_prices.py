"""Turns the European Commission's spreadsheet (CC BY 4.0) into one row per quarter: prices_q.csv.
Products: mean of the weekly EU prices whose week-end date falls in the quarter (EUR per 100 kg).
Milk: mean of three months. milk = same three months as the quarter; milk_lag = the three months ending one month earlier."""
import csv, pathlib, warnings, collections, datetime as dt
import openpyxl
warnings.filterwarnings("ignore")
H = pathlib.Path(__file__).resolve().parent
wb = openpyxl.load_workbook(H / "data/mmo.xlsx", data_only=True)
raw = wb["Raw Milk Prices"]; rows = list(raw.iter_rows(values_only=True))
hdr = next(r for r in rows if r and "lt" in r and "lv" in r)
ilt, ilv = hdr.index("lt"), hdr.index("lv")
LT, LV = {}, {}
for r in rows:
    if r[0] and isinstance(r[0], str) and len(r[0]) == 7 and r[0][4] == "m":
        k = (int(r[0][:4]), int(r[0][5:]))
        for d, i in ((LT, ilt), (LV, ilv)):
            if isinstance(r[i], (int, float)) and r[i] > 0: d[k] = float(r[i])
pr = wb["Dairy Products Prices"]; prow = list(pr.iter_rows(values_only=True))
ph = next(r for r in prow if r and "EDAM" in r)
wk = collections.defaultdict(lambda: collections.defaultdict(list))
for r in prow:
    if isinstance(r[0], dt.datetime):
        q = (r[0].year, (r[0].month - 1) // 3 + 1)
        for n in ("BUTTER", "SMP", "EDAM", "GOUDA", "WHEYPOWDER"):
            v = r[ph.index(n)]
            if isinstance(v, (int, float)) and v > 0: wk[q][n].append(float(v))
def back(y, m, k):
    t = y * 12 + m - 1 - k
    return t // 12, t % 12 + 1
def mean(x): return sum(x) / len(x)
out = []
for y in range(2004, 2027):
    for q in range(1, 5):
        if (y, q) > (2026, 3): continue
        w = wk[(y, q)]
        assert all(len(w[n]) >= 12 for n in ("BUTTER", "SMP", "EDAM", "GOUDA", "WHEYPOWDER")), (y, q, {n: len(v) for n, v in w.items()})
        d = dict(quarter=f"{y}Q{q}", cheese=(mean(w["EDAM"]) + mean(w["GOUDA"])) / 2, butter=mean(w["BUTTER"]), whey=mean(w["WHEYPOWDER"]), smp=mean(w["SMP"]))
        for tag, lag in (("", 0), ("_lag", 1)):
            ms = [back(y, 3 * q, k + lag) for k in range(3)]
            a, b = mean([LT[m] for m in ms]), mean([LV[m] for m in ms])
            d["milk_lt" + tag], d["milk_lv" + tag] = a, b
            d["milk" + tag] = 0.8 * a + 0.2 * b
        out.append(d)
with open(H / "prices_q.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader()
    for d in out: w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()})
print(len(out), "quarters", out[0]["quarter"], out[-1]["quarter"])

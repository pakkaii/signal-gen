"""Works the main forecast and the plain last-quarter rival out again, straight from the saved day pages and the printed
totals, with none of score.py's or make_turnover.py's code."""
import csv, datetime as dt, glob, json, re
T = {}
for f in glob.glob("data/days/*.json"):
    d = dt.datetime.strptime(re.split(r"[\\/]", f)[-1][:8], "%Y%m%d")
    r = json.load(open(f, encoding="utf-8"))["data"]
    row = next(x["td"] for x in r if x["td"][0][0].startswith("Total turnover") and "dollars" in x["td"][0][0])
    for j in (2, 3):
        if d.strftime("%d/%m/%Y") in r[0]["td"][j][0]:
            q = f"{d.year}Q{(d.month + 2) // 3}"
            T[q] = T.get(q, 0) + int(re.sub(r"\D", "", row[j][0]))
P = {}
for r in csv.DictReader(open("prints.csv", encoding="utf-8")):
    P.setdefault(r["period"], []).append((r["printed"], float(r["value"])))
new = lambda p, d: sorted(x for x in P[p] if x[0] <= d)[-1][1]
res = dict(re.findall(r'"(\d{4}Q\d)": "(\d{4}-\d\d-\d\d)"', open("score.py", encoding="utf-8").read()))
prev = lambda q: f"{q[:4]}Q{int(q[5]) - 1}" if q[5] != "1" else f"{int(q[:4]) - 1}Q4"
def single(q, d):
    y, n = q[:4], q[5]
    if n == "1": return new(y + "Q1", d)
    if n == "2": return new(y + "H1", d) - new(y + "Q1", d)
    if n == "3": return new(y + "M9", d) - new(y + "H1", d)
    return new(y + "FY", d) - new(y + "M9", d)
m = l = w = 0
for q, day in res.items():
    act = 1972.371 - 1074.446 if q == "2018Q2" else single(q, day)
    cut = str(dt.date.fromisoformat(day) - dt.timedelta(5))
    last = single(prev(q), cut); f = last * T[q] / T[prev(q)]
    a, b = abs(f / act - 1), abs(last / act - 1); m += a; l += b; w += a < b
    print(q, f"{act:8.1f} {f:8.1f} {a:6.1%} {last:8.1f} {b:6.1%}")
print(f"main {m / len(res):.1%}, last quarter {l / len(res):.1%}, main closer in {w} of {len(res)}")

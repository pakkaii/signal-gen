"""Builds revenue.csv, tonnes.csv and seen.csv from the saved documents. No forecast is made here."""
import csv, re, pathlib
H = pathlib.Path(__file__).resolve().parent
D = H / "data/docs"
DOC = {r["file"]: r for r in csv.DictReader(open(H / "documents.csv", encoding="utf-8"))}
num = lambda s: float(s.replace(",", ""))
txt = lambda n: (D / (n + ".txt")).read_text(encoding="utf-8") if (D / (n + ".txt")).exists() else None
HALF = [f"{y}H{h}" for y in range(2014, 2027) for h in (1, 2)][:-1]
rev, ton = [], []

# ---- revenue as first printed, thousands -> millions
GOLD = {"2025H2": 31.124, "2026H1": 94.187}       # gold segment, revenue note of the accounts
for c, short in (("MMC", "MMC"), ("HIDILI", "HID")):
    cum = {}
    for p in HALF:
        t = txt(f"{short}_r_{p}")
        if not t:
            continue
        pg = 0
        for l in t.split("\n"):
            m = re.match(r"\[page (\d+)\]", l)
            pg = int(m[1]) if m else pg
            m = re.match(r"Revenue (?:\d+(?:\(a\))? )?([\d,]{6,}) ([\d,]{6,})$", l)
            if m and pg <= 3:
                cum[p] = (num(m[1]) / 1000, num(m[2]) / 1000, pg)
                break
        else:
            print("no revenue line:", c, p)
    for p, (v, prev, pg) in cum.items():
        y = int(p[:4])
        q = f"{y - 1}{p[4:]}"
        if q in cum and abs(cum[q][0] - prev) > .001:
            print("restated later:", c, q, "first", cum[q][0], "then", prev)
        if p[5] == "2":
            if f"{y}H1" not in cum:
                continue
            v = v - cum[f"{y}H1"][0]
        r = DOC[f"{short}_r_{p}"]
        rev.append([c, p, round(v, 3), GOLD.get(p, "") if c == "MMC" else "", "USD million" if c == "MMC" else "RMB million", r["date"], r["address"], pg])

# ---- Mongolian Mining tonnes (thousand), by quarter
qt, when = {}, {}
for y in range(2017, 2027):
    for k in range(1, 5):
        n = f"MMC_n_{y}Q{k}"
        t = txt(n)
        if not t:
            continue
        when[(y, k)] = DOC[n]["date"]
        m = re.search(r"(?i)(?:coal|product|products) sold kt ([\d,.]+) ([\d,.]+) (\S+)(?: ([\d,.]+) (\S+))?", t)
        a = [num(x) for x in m.groups() if x and re.fullmatch(r"[\d,.]+", x)]
        if y == 2017 and k <= 3:             # year-ago first, then this year
            got = {(y - 1, k): a[0], (y, k): a[1]}
        elif len(a) == 2:                    # this year, year ago
            got = {(y, k): a[0], (y - 1, k): a[1]}
        else:                                # three columns: this quarter, then last quarter and year ago in either order
            hd = {(y, k): a[0]}
            last = (y, k - 1) if k > 1 else (y - 1, 4)
            x, z = a[1], a[2]
            if last in qt and abs(qt[last] - z) < .06 and abs(qt[last] - x) > .06:
                x, z = z, x
            hd[last], hd[(y - 1, k)] = x, z
            got = hd
        for q, v in got.items():
            if q in qt and abs(qt[q] - v) > .06:
                print("tonnes differ between notices:", q, qt[q], v, "in", n)
            qt.setdefault(q, v)
FY16 = 119.313 / 77.2 * 1000 - 31.066 / 52.2 * 1000   # accounts: hard coal revenue / printed average price, year less first half
hq = lambda p, by: ([(int(p[:4]), 1), (int(p[:4]), 2)] if p[5] == "1" else [(int(p[:4]), 3), (int(p[:4]), 4)])
half = lambda p: sum(qt[q] for q in hq(p, 0)) if all(q in qt for q in hq(p, 0)) else None
G = {"2025H2": 7434 * 4153.25 / 1e6, "2026H1": (8527 * 4872 + 11709 * 4493) / 1e6}
SRC = {"2025H2": "Q4 2025 notice: 7,434 oz at 4,153.25 for the year (production began in September)", "2026H1": "Q1 and Q2 2026 notices"}


def nextday(d, bureau=None):
    import datetime as dt
    d = max(d, bureau) if bureau else d
    return (dt.date.fromisoformat(d) + dt.timedelta(1)).isoformat()


prevh = lambda p, n: HALF[HALF.index(p) - n]
for p in HALF[6:]:
    if half(p) is None or hq(p, 0)[1] not in when:
        continue
    lh = half(prevh(p, 1)) if p != "2017H1" else FY16
    ton.append(["MMC", p, round(half(p), 1), round(lh, 1) if lh else "", round(half(prevh(p, 2)), 1) if half(prevh(p, 2)) else "",
                round(G[p], 3) if p in G else "", when[hq(p, 0)[1]], nextday(when[hq(p, 0)[1]]), SRC.get(p, "") if p != "2017H1" else "last half from the 2016 accounts"])

# ---- Hidili clean coal made (thousand tonnes), cumulative notices
cl, wh = {}, {}
for y in range(2017, 2027):
    for h in (1, 2):
        n = f"HID_n_{y}H{h}"
        t = txt(n)
        if not t:
            continue
        s = t[re.search(r"(?i)production ?data", t).start():]
        s = s[re.search(r"(?i)clean ?coal", s).start():]
        l = re.search(r"(?i)group ?total (.*)", s)[1]
        a = [num(x) for x in re.findall(r"(?<![\d(])[\d,]+(?![\d%])", l)]
        cl[(y, h)], wh[(y, h)] = (a[-2], a[-1]), DOC[n]["date"]
        print(n, l, "->", a[-2:])
cum = {}
for (y, h), (a, b) in cl.items():
    cum[(y, h)] = a
for (y, h), (a, b) in cl.items():
    if (y - 1, h) in cum and cum[(y - 1, h)] != b:
        print("Hidili restated:", (y - 1, h), cum[(y - 1, h)], b)
    cum.setdefault((y - 1, h), b)
HH = {}
for (y, h), v in cum.items():
    HH[f"{y}H{h}"] = v if h == 1 else (v - cum[(y, 1)] if (y, 1) in cum else None)
BUREAU = {"2019H2": "2020-01-06"}                    # last December page after the notice of 3 January
for p in HALF[8:]:
    k = (int(p[:4]), int(p[5]))
    if k not in wh or not HH.get(p):
        continue
    ton.append(["HIDILI", p, HH[p], HH.get(prevh(p, 1)) or "", HH.get(prevh(p, 2)) or "", "", wh[k], nextday(wh[k], BUREAU.get(p)), ""])

for name, head, rows in (("revenue.csv", "company period revenue gold_revenue unit release address page", rev),
                         ("tonnes.csv", "company period tonnes tonnes_last_half tonnes_year_ago gold_sum notice_date forecast_date note", ton)):
    with open(H / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(head.split())
        w.writerows(sorted(rows))
with open(H / "seen.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerow(["company", "period"])
print(len(rev), "revenue rows,", len(ton), "tonnes rows")

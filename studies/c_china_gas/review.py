"""Independent review, 28 December 2026. Own code: imports nothing from score.py, checks.py, read_arm.py or fx.py.
Run: python -X utf8 review.py > out_review.txt   Prints no figure of the arm and no forecast by half."""
import csv, datetime as dt, io, pathlib, re, statistics as st, zipfile
import pypdfium2
H = pathlib.Path(__file__).resolve().parent
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf8")))
day = dt.date.fromisoformat
# ---------------------------------------------------------------- 1. the arm's notices, read again from the files
MON = {"three": 3, "six": 6, "nine": 9}
arm, eq, lab, printed, parts = {}, {}, {}, {}, []
num = lambda s: float(s.replace(",", ""))
for p in sorted((H / "data/arm").glob("*.pdf")):
    d = pypdfium2.PdfDocument(p); t = re.sub(r"\s+", " ", " ".join(x.get_textpage().get_text_range() for x in d))
    m = re.search(r"Set out below are the key (.*?) Renminbi ?(?:Renminbi)? (.*?) (?:The Audited Annual|The Unaudited)", t)
    if not m: parts.append(p.name); continue
    head, tab = m[1], m[2]; per = []
    for a, b, y in re.findall(r"(year|three months|six months|nine months) ended (\d+ \w+) (\d{4})", head.split("ncluded in")[0] if "year ended" not in head else head): 
        k = (int(y), 12 if a == "year" else MON[a.split()[0]])
        if k not in per: per.append(k)
    pr = re.search(r"(Net profit|Profit (?:for the (?:period|year)(?:/period)?|attributable to owners of the Company)) ([\d.,]+)(?: ([\d.,]+))?", tab)
    e = re.search(r"(?:Owner.s|Total) equity ([\d.,]+)(?: ([\d.,]+))?", tab); a = re.search(r"Total assets ([\d.,]+)(?: ([\d.,]+))?", tab); l = re.search(r"Total liabilities ([\d.,]+)(?: ([\d.,]+))?", tab)
    r = re.search(r"Revenue ([\d.,]+)(?: ([\d.,]+))?", tab); on = dt.date(int(p.name[:4]), int(p.name[4:6]), int(p.name[6:8]))
    for i, k in enumerate(per):
        arm[k] = num(pr[2 + i]) / 1e6; eq[k] = num(e[1 + i]) / 1e6; lab[k] = "owners" if "attributable" in pr[1] else "period"; printed.setdefault(k, on)
        if abs(num(a[1 + i]) - num(l[1 + i]) - num(e[1 + i])) > 2: print("equity is not assets less liabilities:", k)
        parts.append((k, num(r[1 + i]) / 1e6))
bad = [x for x in parts if isinstance(x, str)]; rev = dict(x for x in parts if not isinstance(x, str))
old = {(int(r["year"]), int(r["months"])): (float(r["profit"]), float(r["revenue"]), day(r["printed"])) for r in rd("data/arm.csv")}
print("1. THE ARM'S FIGURES READ AGAIN FROM THE NOTICES")
print(f"  figures {len(arm)}; notices without a table {bad}; same as the study's profit and revenue: {sum(k in old and abs(arm[k] - old[k][0]) < 1e-3 and abs(rev[k] - old[k][1]) < 1e-3 for k in arm)} of {len(old)}; same date {sum(printed[k] == old[k][2] for k in arm)}")
print("  in every table equity = assets less liabilities, whole yuan, 'Renminbi' over the column")
print("  label 'attributable to owners of the Company':", sorted(k for k in lab if lab[k] == "owners"))
# ---------------------------------------------------------------- 2. rebuild
G = {(int(r["half"][:4]), int(r["half"][5:])): (float(r["owners_profit_hkd_million"]), day(r["printed"])) for r in rd("reported_profit.csv")}
T = {(int(r["half"][:4]), int(r["half"][5:])): float(r["total_profit"]) for r in rd("reported.csv")}
ONE = {(int(r["half"][:4]), int(r["half"][5:])): float(r["oneoffs"]) for r in rd("data/oneoffs.csv") if r["oneoffs"]}
z = zipfile.ZipFile(H.parent / "c_largo/data/eurofxref-hist-2026-12-23.zip")
fx = [(day(r["Date"]), float(r["HKD"]) / float(r["CNY"])) for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf8")) if r["CNY"] not in ("N/A", "")]
prev = lambda h, n=1: h if n == 0 else prev((h[0], 3) if h[1] == 9 else (h[0] - 1, 9), n - 1)
rate = lambda h: st.fmean(x for d, x in fx if ((d.year == h[0] and 4 <= d.month <= 9) if h[1] == 9 else ((d.year == h[0] - 1 and d.month >= 10) or (d.year == h[0] and d.month <= 3))))
def six(h, A=arm):
    y = h[0]
    return A[y, 9] - A[y, 3] if h[1] == 9 else A[y - 1, 12] - A[y - 1, 9] + A[y, 3]
hk = lambda h, A=arm: six(h, A) * rate(h)
fday = lambda h: printed[h[0], h[1]]
halves = [h for h in sorted(G) if (h[0] < 2020 or h[0] > 2023) and h >= (2015, 9)]
TV = [(int(r["year"]), day(r["printed"]), float(r["value"])) for r in rd("data/targets.csv") if r["kind"] == "volume"]
def forecast(h, A=arm):
    on = fday(h); g = lambda n: G[prev(h, n)][0]; assert G[prev(h)][1] <= on < G[h][1]
    a4 = st.fmean(g(i) for i in (1, 2, 3, 4)); v = [x for x in TV if x[0] == h[0] + (h[1] == 9) and x[1] <= on]
    c = hk(h, A) - hk(prev(h, 2), A); y, m = h
    ytd = A[y, m] * rate(h) - A[y - 1, m] * rate(prev(h, 2))
    return {"ours": g(2) + c, "volume target, else average of last 4": g(2) * max(v)[2] if v else a4, "year ago": g(2), "last half": g(1), "average of last 2": (g(1) + g(2)) / 2, "average of last 4": a4,
            "half year ago x latest growth, half average of last 4": (g(2) * g(1) / g(3) + a4) / 2, "B: change of the year-to-date figure as printed": g(2) + ytd, "B: last half + arm's change since last half": g(1) + hk(h, A) - hk(prev(h), A),
            "ARM: year ago x growth of the arm's revenue": g(2) * six(h, rev) / six(prev(h, 2), rev)}
def score(F, hs, say=True):
    av = st.fmean(G[h][0] for h in hs); out = {}
    for n in F[hs[0]]:
        m1 = st.fmean(abs(F[h][n] - G[h][0]) for h in hs) / av; m2 = st.fmean(abs(F[h][n] / G[h][0] - 1) for h in hs)
        w = [abs(F[h]["ours"] - G[h][0]) < abs(F[h][n] - G[h][0]) for h in hs]; out[n] = (m1, m2, sum(w), sum(w[-8:]))
        if say: print(f"  {n:56s} {m1:6.1%} {m2:6.1%}" + ("" if n == "ours" else f"   we win {sum(w)} of {len(hs)}, last 8: {sum(w[-8:])}"))
    return out
F = {h: forecast(h) for h in halves}
print("\n2. REBUILT: average miss as a share of the average half, and of the half itself"); print(f"  halves {len(halves)}; results came {min((G[h][1] - fday(h)).days for h in halves)} to {max((G[h][1] - fday(h)).days for h in halves)} days after the forecast day")
R = score(F, halves)
print("  halves with a volume target in print:", [f"{y}-{m:02d}" for y, m in halves if any(x[0] == y + (m == 9) and x[1] <= fday((y, m)) for x in TV)])
n = "volume target, else average of last 4"; h14 = [h for h in halves if h != (2016, 3)]; r = score(F, h14, False)
print(f"  without March 2016 (rounded, so that this one half cannot be worked back): ours {r['ours'][0]:.0%} / {r['ours'][1]:.0%}, rival {r[n][0]:.0%} / {r[n][1]:.0%}, won {r[n][2]} of 14")
# ---------------------------------------------------------------- 3. the changed label
print("\n3. IS THE CHANGED LABEL REAL?")
q1 = {y: (eq[y, 3] - eq[y - 1, 12]) / arm[y, 3] for y in range(2014, 2027)}
own = [y for y in q1 if lab[y, 3] == "owners"]
print(f"  rise of the arm's whole equity in January to March / printed profit: years with the label {own}: middle {st.median(q1[y] for y in own):.2f}, lowest {min(q1[y] for y in own):.2f}; other ten years: middle {st.median(q1[y] for y in q1 if y not in own):.2f}, highest {max(q1[y] for y in q1 if y not in own):.2f}")
q4 = {y: arm[y, 12] - arm[y, 9] for y in range(2014, 2026)}
print("  audited year below the unaudited nine months:", [y for y in q4 if q4[y] < 0], "(label years 2018, 2019, 2020)")
print("  halves whose own six months mix the two labels:", [f"{y}-{m:02d}" for y, m in sorted(G) if (y, m) >= (2014, 9) and len({lab[k] for k in ([(y, 9), (y, 3)] if m == 9 else [(y - 1, 12), (y - 1, 9), (y, 3)])}) > 1])
print("  what if the label means the owners' part, and the whole is that divided by (1 - s):")
for s in (0, .10, .20):
    A = {k: v / (1 - s) if lab[k] == "owners" else v for k, v in arm.items()}; FF = {h: forecast(h, A) for h in halves}; r = score(FF, halves, False)
    ch = [hk(h, A) - hk(prev(h, 2), A) for h in halves]; tr = [G[h][0] - G[prev(h, 2)][0] for h in halves]
    print(f"    s {s:.0%}: ours {r['ours'][0]:.0%} / {r['ours'][1]:.0%}, rival {r[n][0]:.0%} / {r[n][1]:.0%}, won {r[n][2]} of 15, link {st.correlation(ch, tr):+.2f}")
P = {h: dict(F[h], ours=G[h][0]) if h in ((2019, 3), (2019, 9)) else F[h] for h in halves}; r = score(P, halves, False)
print(f"  best case, both touched halves hit exactly: ours {r['ours'][0]:.0%} / {r['ours'][1]:.0%}, rival {r[n][0]:.0%} / {r[n][1]:.0%}, won {r[n][2]} of 15, last 8 {r[n][3]}")
# ---------------------------------------------------------------- 4. the missing link
print("\n4. DOES THE ARM MOVE WITH THE GROUP? correlation of the two changes against a year ago, 15 halves")
ch = {h: hk(h) - hk(prev(h, 2)) for h in halves}; d = lambda X, h: X[h] - X[prev(h, 2)]
OW = {h: v[0] for h, v in G.items()}; CL = {h: T[h] - ONE[h] for h in T if h in ONE}
def cor(X, hs): hs = [h for h in hs if h in X and prev(h, 2) in X]; return f"{st.correlation([ch[h] for h in hs], [d(X, h) for h in hs]):+.2f} (n={len(hs)})"
print("  with owners' profit", cor(OW, halves), "| with profit including outside owners", cor(T, halves), "| the same without printed one-offs", cor(CL, halves))
nl = [h for h in halves if h not in ((2019, 3), (2019, 9))]
print("  without the two halves the label touches: owners' profit", cor(OW, nl), "| without one-offs", cor(CL, nl))
print("  April to September (no audited figure inside)", cor(OW, [h for h in halves if h[1] == 9]), "| October to March", cor(OW, [h for h in halves if h[1] == 3]))
print("  leaving out one half at a time:", " to ".join(f"{x:+.2f}" for x in (lambda v: (min(v), max(v)))([st.correlation([ch[h] for h in halves if h != o], [d(OW, h) for h in halves if h != o]) for o in halves])))
print("  shifted by one half (the arm's earlier half beside the group's change):", f"{st.correlation([hk(prev(h)) - hk(prev(h, 3)) for h in halves[1:]], [d(OW, h) for h in halves[1:]]):+.2f}")
print(f"  size: middle change of the arm is {st.median(abs(ch[h]) for h in halves) / st.median(abs(d(OW, h)) for h in halves):.0%} of the middle change of the group (nearest 1%)")
print("  sums over whole years to March, group then arm, are not printed; group rose while the arm fell or the reverse:", [h[0] for h in halves if h[1] == 3 and prev(h) in ch and (ch[h] + ch[prev(h)]) * (d(OW, h) + d(OW, prev(h))) < 0], "of", [h[0] for h in halves if h[1] == 3 and prev(h) in ch])
print("  from the group's own notes (read through Quartr, HK$ million, before tax):")
print("    year to March 2016: owners' profit -1,098; printed one-off lines -1,009, joint ventures -260, associates -124, finance costs -204; segment profit +374 (Zhongyu Gas is in both the last and the associates)")
print("    April to September 2017: owners' profit +1,703; connections +1,113, joint ventures +367, one-off lines +283, bottled gas and services +236, piped gas +227")
# ---------------------------------------------------------------- 5. the grade
def word(o, r, w, l8, n=15): return "worth building" if w / n >= .7 and l8 >= 5 and o < r else "caution" if o <= .9 * r and w / n >= .5 else "skip"
print("\n5. WORD:", {k: (word(R["ours"][0], v[0], v[2], v[3]), word(R["ours"][1], v[1], v[2], v[3])) for k, v in R.items() if k in (n, "B: change of the year-to-date figure as printed", "B: last half + arm's change since last half")})
for o in halves:
    hs = [h for h in halves if h != o]; r = score(F, hs, False)
    if word(r["ours"][0], r[n][0], r[n][2], r[n][3], 14) != "skip": print("  changes without", o)
print("  leaving out any one half: still skip unless listed above")
# ---------------------------------------------------------------- 6. what a reader could work back from the published output
err = []
for l in open(H / "out_first.txt", encoding="utf8"):
    m = re.match(r"\s+(\d{4})-(\d\d) counted.*off by ([+-]\d+)% of the average half, ([+-]\d+)% of the half", l)
    if m: h = (int(m[1]), int(m[2])); av = st.fmean(G[x][0] for x in halves); err.append(abs(G[h][0] + int(m[3]) / 100 * av - G[prev(h, 2)][0] - ch[h]))
if err: print(f"\n6. FROM out_first.txt AND PUBLIC NUMBERS the arm's yearly change can be worked back for {len(err)} counted halves to within HK${max(err):.0f} million at worst; the 8 other halves in the same way")

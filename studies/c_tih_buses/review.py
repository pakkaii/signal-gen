"""Independent review: rebuilds every forecast from the saved files with its own code (score.py is not used, only compared with at the end).
Reads data/results/*.pdf, data/vintages/*.csv, data/csv/table21_eng.csv. Writes nothing; the output is out_review.txt."""
import csv, datetime as dt, glob, json, os, random, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
OPS = ("KMB", "LWB"); D = dt.date
# ---------- 1. fare revenue, from the reports ----------
def text(f, *a): return subprocess.run(["pdftotext", "-enc", "UTF-8", *a, f, "-"], capture_output=True).stdout.decode("utf8", "replace")
num = lambda s: float(s.replace(",", ""))
cur, prior, rel = {}, {}, {}
for f in sorted(glob.glob("data/results/*.pdf")):
    d = os.path.basename(f)[:8]
    if d == "20230818": continue                      # the same paper filed again a day later
    y, half = int(d[:4]), d[4:6] == "08"; per = f"{y}H1" if half else f"{y - 1}FY"; t = re.sub(r"\s+", " ", text(f)); got = []
    for m in re.finditer(r"(?<!on-f)are revenue for (?:the year|20\d\d|the first half|the six months)", t):
        s = t[m.start():m.start() + 330]
        a = re.search(r"(?:to|was) HK\$([\d,]+\.\d) million", s); b = re.search(r"compared (?:with|to) HK\$([\d,]+\.\d) million", s)
        if a and b and a.start() < b.start(): got.append((num(a[1]), num(b[1])))
    assert len(got) == 2, (d, got)
    cur[per] = dict(zip(OPS, (g[0] for g in got))); prior[per] = dict(zip(OPS, (g[1] for g in got))); rel[per] = D(int(d[:4]), int(d[4:6]), int(d[6:]))
R, REL = {}, {}
for y in range(2012, 2027):
    a = cur[f"{y}H1"]; R[f"{y}H1"] = a; REL[f"{y}H1"] = rel[f"{y}H1"]
    if f"{y}FY" in cur: R[f"{y}H2"] = {o: round(cur[f"{y}FY"][o] - a[o], 1) for o in OPS}; REL[f"{y}H2"] = rel[f"{y}FY"]
theirs = {r["half"]: r for r in csv.DictReader(open("revenue.csv", encoding="utf-8"))}
bad = [h for h in R if any(abs(R[h][o] - float(theirs[h][o.lower()])) > .05 for o in OPS) or str(REL[h]) != theirs[h]["release_date"]]
print("1. FIGURES"); print(f"  {len(R)} halves read from {len(cur)} reports; differ from revenue.csv: {bad or 'none'}")
print("  figures reprinted changed a year later:", [(p, {o: (cur[q][o], prior[p][o]) for o in OPS}) for p in prior if (q := f"{int(p[:4]) - 1}{p[4:]}") in cur and any(abs(cur[q][o] - prior[p][o]) > .05 for o in OPS)])
# ---------- 2. passengers ----------
def table(f): return {(r["TTD_PTO_CODE"], int(r["YR_MTH"][:4]), int(r["YR_MTH"][4:])): float(r["PAX"]) for r in csv.DictReader(open(f, encoding="utf-8-sig")) if r["TTD_PTO_CODE"] in OPS}
VT = {os.path.basename(f)[:13]: table(f) for f in sorted(glob.glob("data/vintages/*.csv"))}; TODAY = table("data/csv/table21_eng.csv"); COPIES = list(VT); VT["today"] = TODAY
stamps = json.load(open("data/versions_table21_eng.csv.json"))["timestamps"]
prev = lambda h, n=1: (lambda i: f"{i // 2}H{i % 2 + 1}")(int(h[:4]) * 2 + int(h[5]) - 1 - n)
mm = lambda h: [(int(h[:4]), m) for m in (range(1, 7) if h[5] == "1" else range(7, 13))]
fd = lambda h: D(int(h[:4]), 8, 5) if h[5] == "1" else D(int(h[:4]) + 1, 3, 5)
nd = lambda y, m: (D(y + (m == 12), m % 12 + 1, 1) - D(y, m, 1)).days
def copy(h):
    if h < "2020H1": return min(COPIES)
    if h == "2026H1": return "20261029-2247"
    return max(v for v in COPIES if v[:8] <= fd(h).strftime("%Y%m%d"))
def riders(h, o, T, n=6, fill="year"):
    """n months known; the rest filled by last year's month x growth per day ('year'), or by the average day so far ('flat')"""
    M = mm(h); k = sum(T[o, *m] for m in M[:n])
    if n == 6: return k
    dk = sum(nd(*m) for m in M[:n]); ly = [(y - 1, m) for y, m in M]
    if fill == "flat": return k + k / dk * sum(nd(*m) for m in M[n:])
    g = (k / dk) / (sum(T[o, *m] for m in ly[:n]) / sum(nd(*m) for m in ly[:n]))
    return k + sum(T[o, *l] / nd(*l) * nd(*m) * g for l, m in zip(ly[n:], M[n:]))
# ---------- 3. fares, typed in by hand from the press releases ----------
STEPS = {"KMB": [(D(2013, 3, 17), .049), (D(2014, 7, 6), .039), (D(2021, 4, 4), .058), (D(2023, 6, 18), .039), (D(2025, 1, 5), .043)], "LWB": [(D(2023, 6, 18), .042)]}
GROSS = {"KMB": [(D(2013, 3, 17), .049), (D(2014, 7, 6), .039), (D(2021, 4, 4), .085), (D(2023, 6, 18), .055), (D(2025, 1, 5), .052)], "LWB": [(D(2023, 6, 18), .045)]}   # before help from the toll fund
J19 = {"KMB": sorted(STEPS["KMB"] + [(D(2019, 1, 20), .0107)]), "LWB": STEPS["LWB"]}
def level(h, o, S):
    M = mm(h); a = D(*M[0], 1); n = sum(nd(*m) for m in M); s = 0
    for i in range(n):
        v = 1
        for when, c in S[o]:
            if when <= a + dt.timedelta(i): v *= 1 + c
        s += v
    return s / n
tot = lambda h: sum(R[h].values())
def forecast(h, drop=0, fill="year", S=STEPS, cp=None):
    T = VT[cp or copy(h)]; n = (5 if h[5] == "1" else 6) - drop; o = {}; L, Y = prev(h), prev(h, 2)
    if (Y < "2013H1") and n < 6: fill = "flat"
    P = {x: riders(h, x, T, n, fill) for x in OPS}
    def split(b): return sum(P[x] * R[b][x] / riders(b, x, T) * level(h, x, S) / level(b, x, S) for x in OPS)
    fare = lambda b: sum(R[b][x] * level(h, x, S) / level(b, x, S) for x in OPS)          # revenue of b at today's fares
    pax = lambda b: sum(P.values()) / sum(riders(b, x, T) for x in OPS)
    o["ours"] = split(L); o["plain"] = fare(L) * pax(L); o["last x total pass."] = tot(L) * pax(L)
    o["last half"] = tot(L); o["last x fare"] = fare(L)
    if Y >= "2012H1": o["year ago"] = tot(Y); o["year ago x fare"] = fare(Y); o["half and half"] = (tot(L) + tot(Y)) / 2; o["half and half x fare"] = (fare(L) + fare(Y)) / 2
    if Y >= "2013H1":
        o["ours, year ago"] = split(Y); o["ours, average"] = (o["ours"] + o["ours, year ago"]) / 2
        o["plain, year ago"] = fare(Y) * pax(Y); o["plain, average"] = (o["plain"] + o["plain, year ago"]) / 2; o["year ago x total pass."] = tot(Y) * pax(Y)
    Z, W = prev(h, 3), prev(h, 4)
    if Z >= "2012H1":
        o["year ago x latest growth"] = tot(Y) * tot(L) / tot(Z)
        o["last x fare x last year's season"] = fare(L) * fare(Y) / fare(Z)               # added by the review: no passenger count, fare effects taken out of the season
    if W >= "2012H1": o["average of two years"] = (tot(Y) + tot(W)) / 2
    if Z >= "2013H1": o["year ago x last pass. growth x fare"] = fare(Y) * sum(riders(L, x, T) for x in OPS) / sum(riders(Z, x, T) for x in OPS)
    # added by the review: average season of the last three years or fewer, fares taken out, years touched by 2020 to 2023 passed over
    r = []; q = prev(h, 2)
    while q > "2012H1" and len(r) < 3:
        if not ("2020" <= q[:4] <= "2023" or "2020" <= prev(q)[:4] <= "2023"): r.append(fare(q) / fare(prev(q)))
        q = prev(q, 2)
    if r: o["last x fare x average season"] = fare(L) * sum(r) / len(r)
    return o
C = [f"{y}H{k}" for y in (2014, 2015, 2016, 2017, 2018, 2019, 2024, 2025, 2026) for k in (1, 2) if (y, k) != (2026, 2)]
F = {h: forecast(h) for h in C}
e = lambda h, k, G=None: abs((G or F)[h][k] / tot(h) - 1) * 100
def cmp(a, b, H=C, G=None):
    H = [h for h in H if a in (G or F)[h] and b in (G or F)[h]]; x = sum(e(h, a, G) for h in H) / len(H); y = sum(e(h, b, G) for h in H) / len(H)
    return x, y, sum(e(h, a, G) < e(h, b, G) for h in H), len(H)
def bar(a, b, H=C, G=None):
    x, y, w, n = cmp(a, b, H, G); H = [h for h in H if b in (G or F)[h]]; l8 = cmp(a, b, H[-8:], G)
    v = "too few" if n < 12 else "WORTH BUILDING" if x < y and w >= .7 * n and l8[2] >= 5 else "CAUTION" if x <= .9 * y and w >= n / 2 else "skip"
    return f"{x:.2f}% v {y:.2f}% ({(1 - x / y) * 100:+.0f}% smaller), won {w} of {n}, last eight {l8[2]} ({l8[0]:.2f}% v {l8[1]:.2f}%) -> {v}"
if __name__ == "__main__":
    print("\n2. SAME NUMBERS AS score.py?"); import score as s
    nm = {"ours": "MAIN", "ours, year ago": "S1", "ours, average": "S2", "plain": "last_x_passengers_x_fare", "plain, year ago": "year_ago_x_passengers_x_fare", "plain, average": "avg_x_passengers_x_fare", "last x total pass.": "last_x_passengers",
          "last half": "last_half", "last x fare": "last_x_fare", "year ago": "year_ago", "year ago x fare": "year_ago_x_fare", "half and half": "half_and_half", "year ago x total pass.": "year_ago_x_passengers",
          "year ago x latest growth": "year_ago_x_growth", "average of two years": "avg_two_years", "year ago x last pass. growth x fare": "year_ago_x_last_passenger_growth_x_fare"}
    d = [abs(F[h][a] - s.F[h][b]) for h in C for a, b in nm.items() if a in F[h] and b in s.F[h]]; print(f"  {len(d)} forecasts compared, largest gap HK${max(d):.3f}m; made by only one of the two: {[(h, a) for h in C for a, b in nm.items() if (a in F[h]) != (b in s.F[h])]}")
    yr = lambda y, o: sum(TODAY[o, y, m] for m in range(1, 13)) / 1000
    said = {2013: (952.8, 33.2), 2014: (955.2, 34.8), 2016: (None, 37.3), 2017: (1005.5, 39.1), 2018: (1022.3, 41.5), 2019: (1022.9, 45.8), 2020: (777.5, 28.2), 2021: (891.3, None), 2022: (805.4, 28.6), 2023: (923.6, 42.9), 2024: (940.3, 48.3), 2025: (923.0, None)}    # million journeys, read by eye in the yearly results
    print("  government count less the company's own yearly count, million journeys, largest gap:", max(abs(round(yr(y, o), 1) - x) for y, p in said.items() for o, x in zip(OPS, p) if x).__round__(2))
    print("  months that differ between dated copies and today's file:", sorted({k for v in COPIES for k, x in VT[v].items() if abs(x - TODAY[k]) > .0015}))
    print("\n3. EVERY FORECAST, counted halves (miss, ours on the same halves, ours closer, plain on the same, plain closer)")
    for k in sorted({k for h in C for k in F[h]}, key=lambda k: cmp(k, "ours")[0]):
        a, b, w, n = cmp("ours", k); p = cmp("plain", k); print(f"  {k:38s} {b:5.2f}%   ours {a:.2f}% {w:2d}/{n}   plain {p[0]:.2f}% {p[2]:2d}/{n}")
    print("\n4. THE FOUR SCORES")
    print("  ours  v hardest frozen rival (plain)          ", bar("ours", "plain")); print("  ours  v hardest without passengers (last x fare)", bar("ours", "last x fare"))
    print("  plain v hardest other frozen rival             ", bar("plain", "plain, year ago")); print("  plain v ours                                   ", bar("plain", "ours")); print("  plain v hardest without passengers (last x fare)", bar("plain", "last x fare"))
    print("  same, against no-passenger rivals the review adds:")
    for k in ("half and half x fare", "last x fare x last year's season", "last x fare x average season"):
        for a in ("ours", "plain"): print(f"    {a:6s} v {k:34s}", bar(a, k))
    for a in ("ours, year ago", "ours, average", "plain, year ago", "plain, average"): print(f"    {a:16s} v last x fare", bar(a, "last x fare")); 
    print("    ours, average v plain ", bar("ours, average", "plain")); print("    ours, average v plain, average", bar("ours, average", "plain, average"))
    print("\n5. TIMING")
    for h in C:
        if h >= "2020H1": v = copy(h); print(f"  {h} copy {v}: newest month {max(k[1:] for k in VT[v])}, forecast {fd(h)}, results {REL[h]}")
    late = []
    for y in range(2020, 2026):
        for when, need in ((D(y, 8, 5), (y, 5)), (D(y + 1, 3, 5), (y, 12))):
            c = [t for t in stamps if t[:8] <= when.strftime("%Y%m%d")]; late.append((str(when), max(c)))
    print("  last archive copy before each forecast date since 2020:", late)
    print("  months between the copy's date and its newest month's end (days):", [(v, (D(int(v[:4]), int(v[4:6]), int(v[6:8])) - D(m[1], m[2], nd(m[1], m[2]))).days) for v in COPIES for m in [max(VT[v], key=lambda k: k[1:])]])
    proven = ["2017H2", "2019H2", "2024H1", "2024H2", "2025H1", "2025H2"]
    print("  shortest gap from forecast to results:", min((REL[h] - fd(h)).days for h in C), "days; first revenue known before each forecast:", all(REL[prev(h)] < fd(h) for h in C))
    G1 = {h: forecast(h, 0 if h in proven else 1) for h in C}; G2 = {h: forecast(h, 1) for h in C}; G3 = {h: forecast(h, 2) for h in C}
    def four(G, H=C):
        for a, b in (("ours", "plain"), ("ours", "last x fare"), ("plain", "plain, year ago"), ("plain", "last x fare")): print(f"    {a:5s} v {b:16s}", bar(a, b, H, G))
    for n, G in (("one month less where the date is not proven", G1), ("one month less everywhere", G2), ("two months less everywhere", G3)): print(" ", n); four(G)
    print("\n6. ONE CHANGE AT A TIME")
    rev = {h: dict(v) for h, v in R.items()}
    for n, G in (("missing month = average day so far", {h: forecast(h, fill="flat") for h in C}), ("June known (hindsight)", {h: forecast(h, -1 if h[5] == "1" else 0, cp="today") for h in C}), ("today's passenger file throughout", None), ("fare rises before help from the toll fund", {h: forecast(h, S=GROSS) for h in C}), ("1.07% rise for KMB on 20 January 2019", {h: forecast(h, S=J19) for h in C}), ("no fare change at all", {h: forecast(h, S={"KMB": [], "LWB": []}) for h in C})):
        if G is None: G = {h: forecast(h, cp="today") for h in C}
        print(" ", n); four(G)
    R["2016H2"] = {"KMB": round(prior["2017FY"]["KMB"] - R["2016H1"]["KMB"], 1), "LWB": round(prior["2017FY"]["LWB"] - R["2016H1"]["LWB"], 1)}
    print("  2016 as restated (all of it put in July to December, as base only; not in print until March 2018)", ); four({h: forecast(h) for h in C if h != "2016H2"}, [h for h in C if h != "2016H2"]); print(f"    January to June 2017 then misses by {(forecast('2017H1')['ours'] / tot('2017H1') - 1) * 100:+.2f}% instead of {(F['2017H1']['ours'] / tot('2017H1') - 1) * 100:+.2f}%; its own figure is reprinted unchanged in August 2018: {prior['2018H1'] == R['2017H1']}"); R["2016H2"] = rev["2016H2"]
    for n, H in (("without all of 2019", [h for h in C if h[:4] != "2019"]), ("without July to December 2019", [h for h in C if h != "2019H2"]), ("2014 to 2019", C[:12]), ("2024 on", C[12:]), ("January to June", [h for h in C if h[5] == "1"]), ("July to December", [h for h in C if h[5] == "2"]), ("without January to June 2026 (seen)", C[:-1])): print(" ", n); four(F, H)
    print("  any one half left out:")
    for a, b in (("ours", "plain"), ("ours", "last x fare"), ("plain", "plain, year ago"), ("plain", "last x fare")):
        z = [(h, bar(a, b, [x for x in C if x != h]).split("-> ")[1]) for h in C]; c = [cmp(a, b, [x for x in C if x != h]) for h in C]
        print(f"    {a} v {b}: verdicts { {v: sum(q == v for _, q in z) for v in {q for _, q in z}} }, lead {min(1 - q[0] / q[1] for q in c) * 100:+.0f}% to {max(1 - q[0] / q[1] for q in c) * 100:+.0f}%, won {min(q[2] for q in c)} to {max(q[2] for q in c)} of 16; not the usual one:", [q for q in z if q[1] != max({v for _, v in z}, key=[v for _, v in z].count)])
    print("  largest gap between ours and plain:", f"{max(abs(F[h]['ours'] / F[h]['plain'] - 1) for h in C) * 100:.2f}%", "| halves decided by under 0.05 points:", sum(abs(e(h, "ours") - e(h, "plain")) < .05 for h in C))
    random.seed(1); N = 20000; k = {"ours v plain, 10% smaller": 0, "ours v last x fare, 10% smaller": 0, "ours v last x fare, 10% smaller and half won": 0, "ours v last x fare, 70% won": 0}
    for _ in range(N):
        H = random.choices(C, k=17); a = sum(e(h, "ours") for h in H); b = sum(e(h, "plain") for h in H); c = sum(e(h, "last x fare") for h in H); w = sum(e(h, "ours") < e(h, "last x fare") for h in H)
        k["ours v plain, 10% smaller"] += a <= .9 * b; k["ours v last x fare, 10% smaller"] += a <= .9 * c; k["ours v last x fare, 10% smaller and half won"] += a <= .9 * c and w >= 8.5; k["ours v last x fare, 70% won"] += w >= 11.9
    print("  halves drawn again at random, 20,000 times:", {a: f"{b / N * 100:.0f}%" for a, b in k.items()})
    print("\n7. HALF BY HALF: miss in points, + = too high"); print("  half     ours  plain  last x fare  half&half x fare  average season")
    for h in C: print(f"  {h} " + " ".join(f"{(F[h][k] / tot(h) - 1) * 100:+7.2f}" if k in F[h] else "      -" for k in ("ours", "plain", "last x fare", "half and half x fare", "last x fare x average season")))

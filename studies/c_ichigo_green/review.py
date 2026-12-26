"""Independent review. Reads the saved notices and weather pages itself; imports nothing from score.py or make_inputs.py.
Prints scores and counts only: no output, plan or sunshine table."""
import collections, csv, datetime as dt, itertools, logging, pathlib, re, sys
import numpy as np, pdfplumber
logging.disable(50); sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
def sh(m, k): y, q = map(int, m.split("-")); t = y * 12 + q - 1 + k; return f"{t//12}-{t%12+1:02d}"
def fund(m): return int(m[:4]) + (int(m[5:]) >= 7)
av = lambda v: float(np.mean(list(v)))
n0 = lambda s: int(s.replace(",", ""))

# ---------- 1. notices, read again from the PDF files
rows = [r for r in csv.DictReader(open(H / "notices.csv", encoding="utf-8")) if r["month"][0] != "?"]
nodate = 0; first, when, prints, planp, plant, panel, off, printed_date, curtailed = {}, {}, collections.defaultdict(list), collections.defaultdict(list), {}, {}, set(), 0, set()
for r in rows:
    m = r["month"]; q0 = int(m[5:])
    with pdfplumber.open(D / "pdf" / (r["date_in_file_name"] + ".pdf")) as p: t = "\n".join(x.extract_text() or "" for x in p.pages)
    d = re.search(r"(20\d\d|平成\d\d)年\s*(\d+)月\s*(\d+)\s*日", t); own = f"{int(d[1][2:]) + 1988 if d[1][0] == '平' else d[1]}-{int(d[2]):02d}-{int(d[3]):02d}" if d else r["notice_date"]; nodate += not d
    printed_date += own == r["notice_date"]
    if not re.search(rf"{m[:4]}年\s*{q0}月", t): off.add(m)
    if "出力制御" in t: curtailed.add(m)
    when[m] = own; hasplan = "予測発電量" in re.split(r"(?m)^\d{1,2}月 ", t)[0]
    for q, n, mw, rest in re.findall(r"^(\d{1,2})月 (\d+|[–-]) ([\d.]+|[–-]) (.+)$", t.split("発電所別")[0] , re.M):
        q = int(q); mm = f"{fund(m) - (q >= 7)}-{q:02d}"; v = [n0(x) for x in rest.split() if re.fullmatch(r"[\d,]+", x)]
        if hasplan:
            if not v: continue      # future months without a figure in the first notices
            planp[mm].append((own, v[0])); done = mm <= m and len(v) > 1
            if done: prints[mm].append((own, v[1]))
        elif mm <= m: prints[mm].append((own, v[0]))
        if mm == m: panel[m] = float(mw)
    if hasplan:
        tab = re.findall(r"^(?:いちご)?(\S+?) ([\d.]+) ([\d,]+) ([\d,]+) [+\-△▲−]?[\d,]+", t[t.find("発電所別"):].split("\n合計")[0], re.M)
        plant[m] = {re.sub(r"[（(]※.*", "", a): (float(b), n0(c), n0(e)) for a, b, c, e in tab if a != "合計"}
O = {m: v[0][1] for m, v in prints.items()}
PL = {m: v[0][1] for m, v in planp.items()}; PLd = {m: v[0][0] for m, v in planp.items()}
saved = {r["month"]: r for r in csv.DictReader(open(D / "output.csv", encoding="utf-8"))}; sp = {r["month"]: r for r in csv.DictReader(open(D / "plans.csv", encoding="utf-8"))}
print("1. NOTICES READ AGAIN FROM THE PDF FILES")
print("  date differs:", [(r["month"], when[r["month"]], r["notice_date"]) for r in rows if when[r["month"]] != r["notice_date"]]); print(f"  notices {len(rows)}; printed date equals the listed date in {printed_date - nodate}, no readable date in {nodate}; month named in the text in {len(rows)-len(off)}")
print(f"  first-printed output equals the tester's in {sum(O[m]==int(float(saved[m]['output_kwh'])) for m in saved)} of {len(saved)}; plan equals in {sum(PL[m]==int(float(sp[m]['plan_kwh'])) for m in sp)} of {len(sp)}")
ch = {m: 100 * max(abs(x / v[0][1] - 1) for _, x in v) for m, v in prints.items() if len(v) > 1}
print(f"  months printed again in later notices of the same fund year: {len(ch)}; changed later: { {m: round(c, 3) for m, c in ch.items() if c > 0} } (percent)")
lm = {r["saved_as"].split("/")[-1][:8]: r["last_modified"] for r in csv.DictReader(open(H / "requests_log.csv", encoding="utf-8")) if "Production_Data" in r["url"] and r["status"] == "200"}
g = collections.Counter(); late = []
for r in rows:
    x = lm.get(r["date_in_file_name"])
    if not x: g["no stamp"] += 1; continue
    k = (dt.datetime.strptime(x, "%a, %d %b %Y %H:%M:%S GMT") + dt.timedelta(hours=9)).date().isoformat()
    g["file stamp on the notice date" if k == r["notice_date"] else "other date"] += 1
    if k != r["notice_date"]: late.append((r["month"], k))
print("  file stamps on the fund's server:", dict(g)); lc = collections.Counter(k for _, k in late); mass = lc.most_common(1)[0][0]
print(f"    stamped {mass}, long after the notice (all files moved at once?): {lc[mass]}, of which counted months {sum(k == mass and '2018-07' <= m < '2020' for m, k in late)}; other later stamps: { {m: k for m, k in late if k != mass} }")
print("  plants per notice:", dict(collections.Counter(len(v) for v in plant.values())), "| same 15 names and sizes in every month from 2017-07:", len({tuple(sorted((a, b[0]) for a, b in plant[m].items())) for m in plant if m >= "2017-07"}) == 1)
print(f"  plant lines add up to the total (within 15 kWh, rounding) in {sum(abs(sum(x[2] for x in plant[m].values())-O[m])<=15 for m in plant)} of {len(plant)}")

# ---------- 2. sunshine, read again
SUN = {}
for f in D.glob("sun_*.html"):
    st = int(f.stem[4:])
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", f.read_text(encoding="utf-8"), re.S):
        c = re.findall(r">(\d{4})</a>", tr)[:1] + [re.sub(r"<[^>]+>|&nbsp;", "", x).strip() for x in re.findall(r'<td class="data[^>]*>(.*?)</td>', tr, re.S)]
        if len(c) > 12:
            for q, v in enumerate(c[1:13], 1):
                k = re.fullmatch(r"([\d.]+)( ?\))?", v)
                if k and int(c[0]) >= 2005: SUN[st, f"{c[0]}-{q:02d}"] = float(k[1])
NAME = {47624: "Maebashi", 47435: "Monbetsu", 47423: "Muroran", 47887: "Matsuyama", 47420: "Nemuro", 47424: "Tomakomai", 47417: "Obihiro", 47940: "Nago", 47891: "Takamatsu", 47829: "Miyakonojo", 47653: "Irago", 47784: "Yamaguchi", 47654: "Omaezaki"}
MAP = {"桐生奥沢": 47624, "元紋別": 47435, "室蘭八丁平": 47423, "遠軽清川": 47435, "遠軽東町": 47435, "伊予中山町出渕": 47887, "中標津緑ヶ丘": 47420, "安平遠浅": 47424, "豊頃": 47417,
       "名護二見": 47940, "高松国分寺町新居": 47891, "都城安久町": 47829, "豊川御津町佐脇浜": 47653, "山口秋穂西": 47784, "山口佐山": 47784}
W = {a: b[0] for a, b in plant["2018-07"].items()}; assert set(W) == set(MAP)
def norm(st, m, n=10): return av(SUN[st, x] for x in (sh(m, -12 * i) for i in range(1, n + 1)) if (st, x) in SUN and not (st == 47784 and x <= "2012-10"))
def fleet(mp, w=W, n=10):
    c = {}
    def s(m):
        if m not in c: c[m] = sum(w[p] * SUN[mp[p], m] / norm(mp[p], m, n) for p in w) / sum(w.values())
        return c[m]
    return s

# ---------- 3. forecasts, written from frozen_choices.json
tot = {y: sum(PL[m] for m in PL if fund(m) == y) for y in range(2018, 2028)}
def carry(m):
    y = fund(m)
    return PL[sh(m, -12)] * (tot[2026] / tot[2025] if y >= 2027 else tot[y - 1] / tot[y - 2] if y >= 2020 else .995)
def base(m): return PL[m] if fund(m) <= 2026 and PLd[m] < sh(m, 1) + "-01" else carry(m)
ser = {m: (PL[m] if fund(m) <= 2026 else carry(m)) for m in O if m >= "2017-07"}
Q = {m: O[m] / ser[m] for m in ser}
last = lambda m, n: [x for x in (sh(m, -i) for i in range(1, n + 1)) if x in Q]
big = lambda x: O[x] * 29.43 / panel[x]
same = lambda m, n: [big(x) for x in (sh(m, -12 * i) for i in range(1, n + 1)) if x in O]
def ours(m, s, now=None, cap=True):
    past = [x for x in Q if x < m]; X = np.array([s(x) - 1 for x in past]); Y = np.array([Q[x] for x in past])
    b = ((X - X.mean()) * (Y - Y.mean())).sum() / ((X - X.mean()) ** 2).sum(); k = min(1, max(0, b / (Y.mean() - b * X.mean())))
    lev = av(Q[x] / (1 + k * (s(x) - 1)) for x in last(m, 12)); now = s(m) if now is None else now
    return base(m) * lev * (1 + k * (now - 1)), k, base(m) * lev
def a24(m): return (base(m) * av(Q[x] for x in last(m, 24)) + av(same(m, 3))) / 2
ALL = [m for m in sorted(O) if m >= "2018-07"]; C = [m for m in ALL if not "2020" <= m[:4] <= "2023"]
S0 = fleet(MAP); OWN = {m: ours(m, S0)[0] for m in ALL}; A = {m: a24(m) for m in ALL}
e = lambda F, m: 100 * abs(F[m] / O[m] - 1); ms = lambda F, h: av(e(F, m) for m in h); wn = lambda F, G, h: sum(e(F, m) < e(G, m) for m in h)
def word(F, G, h=C, flip=0):
    w, l, a, b = wn(F, G, h) - flip, wn(F, G, h[-8:]) - flip, ms(F, h), ms(G, h)
    return ("worth building" if w >= .7 * len(h) and l >= 5 and a < b else "build with caution" if a <= .9 * b and w >= .5 * len(h) else "skip"), f"{w}/{len(h)}", f"last 8 {l}", f"{a:.2f} against {b:.2f}"
print("\n2. SCORE REBUILT"); print("  counted", len(C), "all", len(ALL)); print("  ours against A24:", *word(OWN, A)); print(f"  all months: {wn(OWN, A, ALL)}/{len(ALL)}, {ms(OWN, ALL):.2f} against {ms(A, ALL):.2f}; last 8 miss {ms(OWN, C[-8:]):.2f} against {ms(A, C[-8:]):.2f}")
tf = {l[:7]: (float(l[8:15]), float(l[15:26])) for l in (H / "out_first.txt").read_text(encoding="utf-8").splitlines() if re.match(r"20\d\d-\d\d", l)}
print("  largest gap to the tester's printed monthly misses:", round(max(max(abs(100 * (OWN[m] / O[m] - 1) - tf[m][0]), abs(100 * (A[m] / O[m] - 1) - tf[m][1])) for m in ALL), 3), "points (rounding is 0.05)")
print("  one win flipped:", *word(OWN, A, C, 1)); print("  one loss turned into a win:", *word(OWN, A, C, -1))
print("  each month removed:", dict(collections.Counter(word(OWN, A, [x for x in C if x != d])[0] for d in C)))
cl = sorted(C, key=lambda m: abs(e(OWN, m) - e(A, m)))[:8]; print("  closest calls (ours minus rival, points):", {m: round(float(e(OWN, m) - e(A, m)), 1) for m in cl})

print("\n3. TIMING")
le = {m: (dt.date.fromisoformat(when[m]) - dt.date.fromisoformat(sh(m, 1) + "-01")).days for m in C}; print("  days from the 1st to the notice:", dict(sorted(collections.Counter(le.values()).items())))
days = lambda m: (dt.date.fromisoformat(sh(m, 1) + "-01") - dt.date.fromisoformat(m + "-01")).days
dec = {}
for y in (2018, 2019, 2024, 2025, 2026):
    t = (D / f"review_nago_10d_{y}.html").read_text(encoding="utf-8"); q = 0; head = None
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        c = [re.sub(r"<[^>]+>|&nbsp;", "", x).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        i = next((i for i, x in enumerate(c) if x in ("上旬", "中旬", "下旬")), None)
        if i is None: continue
        if x_ := (c[0] if i else None): q = int(x_)
        dec[f"{y}-{q:02d}", c[i]] = c[i + 1:]
cand = [j for j in range(len(dec["2024-01", "上旬"]))]
def hrs(x):
    k = re.match(r"([\d.]+)( ?\))?$", x); return float(k[1]) if k else None
col = [j for j in cand if all((lambda v: None not in v and abs(sum(v) - SUN[47940, m]) < .15)([hrs(dec[m, z][j]) for z in ("上旬", "中旬", "下旬")]) for m in ("2024-01", "2024-03", "2024-06"))]; j = col[0]
end = {}
for m in C:
    v = [hrs(dec[m, z][j]) for z in ("上旬", "中旬", "下旬")]
    if None not in v: end[m] = v
print(f"  Nago by ten-day blocks (real, 5 pages): {len(end)} of {len(C)} counted months; blocks add up to the monthly figure in {sum(abs(sum(v)-SUN[47940,m])<.15 for m,v in end.items())}")
nd = {m: end[m][2] / SUN_N for m in end for SUN_N in [norm(47940, m)]}
fill = {m: S0(m) - W["名護二見"] / sum(W.values()) * (nd[m] - (days(m) - 20) / days(m)) for m in end}
N1 = {m: ours(m, S0, fill.get(m))[0] for m in C}; print("  REAL: the last 8 to 11 days at Nago (29% of size) unknown and set to normal, other stations full:", *word(N1, A))
rng = np.random.default_rng(20261226); hist = [sh("2015-01", i) for i in range(143)]
sd = {q: float(np.std([S0(x) for x in hist if int(x[5:]) == q], ddof=1)) for q in range(1, 13)}
rz = av(((nd[m] - (days(m) - 20) / days(m)) ** 2 for m in end)) ** .5; ns = av(np.std([SUN[47940, x] / norm(47940, x) for x in hist if int(x[5:]) == q], ddof=1) ** 2 for q in range(1, 13)) ** .5
print(f"  size of the real surprise in Nago's last block: {rz:.3f} of a month's normal; the square-root rule used below would give {ns * (10.4 / 30.4) ** .5:.3f}")
base_k = {m: ours(m, S0) for m in C}
def sim(d, real=False, n=4000):
    R = []
    for _ in range(n):
        F = {}
        for m in C:
            f = d / days(m); y = (S0(m) - 1) * f + rng.normal(0, sd[int(m[5:])] * (f * (1 - f)) ** .5)      # the missing days' share of the month's surprise, given the month's total
            F[m] = base_k[m][2] * (1 + base_k[m][1] * (S0(m) - y - 1))
        w, l, a = wn(F, A, C), wn(F, A, C[-8:]), ms(F, C); R.append((w, l, a, w >= 38 and l >= 5, a <= .9 * ms(A, C) and w >= 27))
    R = np.array(R, float); print(f"  SIMULATED: last {d} days unknown at every station, set to normal: miss {R[:,2].mean():.2f}, wins {np.percentile(R[:,0],5):.0f} to {np.percentile(R[:,0],95):.0f} (middle {np.median(R[:,0]):.0f}), last 8 {np.percentile(R[:,1],5):.0f} to {np.percentile(R[:,1],95):.0f}; at least caution in {100*R[:,4].mean():.0f}% of runs, worth building in {100*R[:,3].mean():.0f}%")
for d in (1, 2, 3, 10): sim(d)

print("\n4. STATIONS (looks after the score; they cannot raise the verdict)")
def alt(n, mp, w=W, nn=10): s = fleet(mp, w, nn); F = {m: ours(m, s)[0] for m in C}; print(f"  {n}:", *word(F, A))
alt("Toyokawa from Omaezaki instead of Irago", {**MAP, "豊川御津町佐脇浜": 47654}); alt("Abira from Muroran instead of Tomakomai", {**MAP, "安平遠浅": 47423}); alt("both Engaru plants from Nemuro", {**MAP, "遠軽清川": 47420, "遠軽東町": 47420})
alt("Iyo from Takamatsu", {**MAP, "伊予中山町出渕": 47891}); alt("Takamatsu from Matsuyama", {**MAP, "高松国分寺町新居": 47887}); alt("Nakashibetsu from Obihiro", {**MAP, "中標津緑ヶ丘": 47417}); alt("Kiryu from Irago (far)", {**MAP, "桐生奥沢": 47653})
for nn in (5, 7): alt(f"normal over {nn} years instead of 10", MAP, W, nn)
for st in sorted(set(MAP.values())): alt(f"without {NAME[st]}", MAP, {p: v for p, v in W.items() if MAP[p] != st})
brk = {}
for st in sorted(set(MAP.values())):
    r = lambda a, b: av(SUN[st, m] for m in hist if a <= m <= b)
    brk[NAME[st]] = round(100 * (r("2021-03", "2026-02") / r("2016-03", "2021-02") - 1), 1)
print("  sunshine, five years after March 2021 against five before, percent:", brk)

print("\n5. HARDER RIVALS WITHOUT SUNSHINE (named here, after the score)")
X = {}
X["same month's ratio over 3 years and last 24 months' ratio, weights learned from earlier months"] = {}
X["A24 moved by last month's own miss, strength learned"] = {}
X["each plant alone: half last 24 months' ratio, half 3-year average, added up"] = {}
X["same months' 3-year average moved by the size of the last 24 months' slide"] = {}
X["A24, but last year's same month alone from March to May (switch-off season)"] = {}
X["fund's plan, last 24 months' ratio and 3-year average, a third each"] = {}
X["half A24, half same month last year"] = {}
X["6-year average scaled by last 24 months' ratio / all earlier ratio"] = {}
def sr(m, n): v = [Q[x] for x in (sh(m, -12 * i) for i in range(1, n + 1)) if x in Q]; return av(v)
a24all = {m: a24(m) for m in ALL}; K = list(X)
for m in C:
    P = base(m); r24 = av(Q[x] for x in last(m, 24)); h = [x for x in ALL if x < m]
    if len(h) >= 12:
        Z = np.array([[1, av(Q[y] for y in last(x, 24)), sr(x, 3)] for x in h]); c = np.linalg.solve(Z.T @ Z + np.diag([.02] * 3), Z.T @ np.array([Q[x] for x in h]) + .02 * np.array([0, .5, .5])); X[K[0]][m] = P * float(c @ [1, r24, sr(m, 3)])
        u = {x: O[x] / a24all[x] - 1 for x in h}; pr = [(u[sh(x, -1)], u[x]) for x in h if sh(x, -1) in u]; b = sum(a * b for a, b in pr) / sum(a * a for a, _ in pr); X[K[1]][m] = A[m] * (1 + b * u[h[-1]])
    else: X[K[0]][m] = X[K[1]][m] = A[m]
    z = 0
    for p in W:
        rr = lambda x: plant[x][p][2] / plant[x][p][1] if fund(x) <= 2026 else plant[x][p][2] / (plant[sh(x, -12)][p][1] * tot[2026] / tot[2025])
        pp = plant[sh(m, -12)][p][1] * base(m) / PL[sh(m, -12)]; past = [plant[y][p][2] for y in (sh(m, -12 * i) for i in (1, 2, 3)) if y in plant and p in plant[y]]
        z += (pp * av(rr(x) for x in last(m, 24)) + av(past)) / 2
    X[K[2]][m] = z
    X[K[3]][m] = av(same(m, 3)) * r24 / av(Q[x] for x in last(m, 36)); X[K[4]][m] = O[sh(m, -12)] if m[5:] in ("03", "04", "05") else A[m]
    X[K[5]][m] = (P + P * r24 + av(same(m, 3))) / 3; X[K[6]][m] = (A[m] + O[sh(m, -12)]) / 2; X[K[7]][m] = av(same(m, 6)) * r24 / av(Q[x] for x in last(m, 999))
for k, F in X.items(): print(f"  {k}:", *word(OWN, F))

print("\n6. SWITCH-OFFS"); print("  notices that mention switch-offs by the grid company:", len(curtailed), "first", min(curtailed), "| counted months among them:", sum(m in curtailed for m in C))
for q in (("03", "04", "05"), ("12", "01", "02")): h = [m for m in C if m[5:] in q]; print("  months", "/".join(q), f"ours {ms(OWN, h):.1f} rival {ms(A, h):.1f}, won {wn(OWN, A, h)}/{len(h)}, average signed miss {av(100 * (OWN[m] / O[m] - 1) for m in h):+.1f}")
h = [m for m in C if m[5:] in ("03", "04", "05") and m >= "2026"]; print("  spring 2026 signed miss:", [round(float(100 * (OWN[m] / O[m] - 1)), 1) for m in h])

print("\n7. WORTH")
nag = lambda a, b: round(100 * sum(plant[m]["名護二見"][2] for m in plant if a <= m <= b) / sum(plant[m]["名護二見"][1] for m in plant if a <= m <= b), 0)
print("  Nago alone, output as percent of the plan printed beside it: 2018", nag("2018-01", "2018-12"), "| July 2025 to June 2026", nag("2025-07", "2026-06"), "(the 103 and 96 percent in results.md are for all 15 plants)")
yr = [m for m in O if fund(m) == 2026]; print(f"  what the better forecast saves in an average month, as a share of a year's output: {av(100 * (abs(A[m] - O[m]) - abs(OWN[m] - O[m])) for m in C) / sum(O[m] for m in yr):.2f} percent")

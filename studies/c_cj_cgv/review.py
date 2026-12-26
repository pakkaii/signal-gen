"""Independent review of CJ CGV (27 December 2026). Written from frozen_choices.json; own reading of the saved KOBIS pages.
Prints wins and average misses only: no per-quarter figure, no signed miss."""
import csv, datetime as dt, html, itertools, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
strip = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", s))).strip()
num = lambda s: float(re.sub(r"[^\d.]", "", s) or 0)

# ---- reported figures
rep, meta = {}, {}
for r in csv.DictReader(open(H / "revenue.csv", encoding="utf-8")):
    t = int(r["quarter"][:4]) * 4 + int(r["quarter"][-1]) - 1; rep[t] = float(r["value"]); meta[t] = r
name = lambda t: f"{t // 4}Q{t % 4 + 1}"; T = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
months = lambda t: [(t // 4, t % 4 * 3 + k) for k in (1, 2, 3)]

# ---- KOBIS pages, read again
WON, TIX = {}, {}
for f in (H / "data/month").glob("*.html"):
    for row in re.findall(r"<tr.*?</tr>", f.read_text("utf-8"), re.S):
        c = [strip(x) for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
        if c and re.fullmatch(r"\d{4}-\d\d", c[0]):
            k = (int(c[0][:4]), int(c[0][5:])); WON[k], TIX[k] = num(c[13]), num(c[14])
DAYS = {}
for f in (H / "data/chain").glob("*.html"):
    for part in re.split(r"<h4>", f.read_text("utf-8"))[1:]:
        m = re.match(r"(\d{4})년 (\d\d)월 (\d\d)일", part)
        if not m: continue
        rows = [[strip(x) for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)] for r in re.findall(r"<tr.*?</tr>", part.split("</table>")[0], re.S)]
        i = next((k for k, c in enumerate(rows) if "CGV" in c), None)
        if i is None: continue
        o = num(rows[i][rows[i].index("직영") + 2]); a = num(rows[i + 2][2]); z = num(next(c for c in rows[i:] if c and c[0] == "전체")[2])
        DAYS[dt.date(*map(int, m.groups()))] = (o, a, z)
mine = {k.isoformat(): v for k, v in DAYS.items()}
theirs = {r["day"]: (float(r["cgv_own"]), float(r["cgv_all"]), float(r["all"])) for r in csv.DictReader(open(H / "data/days.csv", encoding="utf-8"))}
tm = {tuple(map(int, r["month"].split("-"))): (float(r["won"]), float(r["tickets"])) for r in csv.DictReader(open(H / "data/month.csv", encoding="utf-8"))}
print("tables read again: days differing from the tester's file:", sum(mine.get(d) != v for d, v in theirs.items()), "of", len(theirs), "| months differing:", sum((WON.get(k), TIX.get(k)) != v for k, v in tm.items()), "of", len(tm))

def ownshare(ms, pick=None):
    d = [v for k, v in DAYS.items() if (k.year, k.month) in ms and (pick is None or pick(k))]; return sum(x[0] for x in d) / sum(x[2] for x in d), len(d)
def Sig(t, pick=None):
    out = 0
    for m in months(t):
        s = ownshare([m], pick) if any((k.year, k.month) == m for k in DAYS) else (0, 0)
        out += WON[m] * (s[0] if s[1] >= (4 if pick is None else 2) else ownshare(months(t), pick)[0])
    return out
W = lambda t: sum(WON[m] for m in months(t))

CNT = [t for t in sorted(rep) if meta[t]["target"] == "yes" and t - 4 in rep and not 2020 <= t // 4 <= 2023]
nd = [ownshare([m])[1] for t in CNT for m in months(t)]; print(f"counted {len(CNT)}; sampled days a month: {min(nd)} to {max(nd)}")
mean = lambda v: sum(v) / len(v)

def table(R=rep, cut2022=False, pick=None):
    """cut2022: any rival that needs 2020 to 2022 falls back, so that no 2024 rival leans on a depressed or redefined year."""
    X = {}
    def val(t): return None if cut2022 and 2020 <= t // 4 <= 2022 else R.get(t)
    for t in CNT:
        ya, l, l4, y8, l8 = val(t - 4), val(t - 1), val(t - 5), val(t - 8), val(t - 9); f = {}
        f["MAIN"] = ya * Sig(t, pick) / Sig(t - 4, pick); f["N1"] = ya * W(t) / W(t - 4)
        f["A1"] = l or ya; f["A2"] = ya; f["A3"] = ya * l / l4 if l and l4 else ya
        f["A4"] = l * (ya / l4 + y8 / l8) / 2 if l and l4 and y8 and l8 else f["A3"]
        p, o = [val(t - k) for k in range(1, 5)], [val(t - k) for k in range(5, 9)]
        f["A8"] = ya * sum(p) / sum(o) if all(p) and all(o) else f["A3"]; f["A9"] = (ya + y8) / 2 if y8 else ya
        f["A5"], f["A6"], f["A7"], f["A10"] = (f["A1"] + ya) / 2, (f["A1"] + f["A3"]) / 2, (ya + f["A3"]) / 2, (ya + f["A8"]) / 2
        for n in (3, 4, 6):                                       # the averages point 12 of the brief asks for
            v = [val(t - k) for k in range(1, n + 1)]; v = [x for x in v if x]; f[f"L{n}"] = mean(v)
            g = [val(t - k) / val(t - k - 4) for k in range(1, n + 1) if val(t - k) and val(t - k - 4)]; f[f"G{n}"] = ya * mean(g) if g else ya
        X[t] = f
    return X
def miss(X, m, hs, R=rep): return 100 * mean([abs(X[t][m] / R[t] - 1) for t in hs])
def wins(X, a, b, hs, R=rep): return sum(abs(X[t][a] - R[t]) < abs(X[t][b] - R[t]) - 1e-9 for t in hs)
def word(X, m, r, hs, flip=0, R=rep):
    w, l8, a, b = wins(X, m, r, hs, R) - flip, wins(X, m, r, hs[-8:], R) - flip, miss(X, m, hs, R), miss(X, r, hs, R)
    v = "too few" if len(hs) < 12 else "worth building" if w >= .7 * len(hs) - 1e-9 and l8 >= 5 and a < b else "caution" if a <= .9 * b and w >= .5 * len(hs) else "skip"
    return f"{v} ({w}/{len(hs)}, last 8 {l8}, {a:.2f} against {b:.2f})"
A = [f"A{k}" for k in range(1, 11)]; SM = [f"{p}{n}" for p in "LG" for n in (3, 4, 6)]
def report(title, X, hs, R=rep, flip=True):
    h = min(A, key=lambda n: miss(X, n, hs, R)); print(f"{title}: hardest named {h}: {word(X, 'MAIN', h, hs, 0, R)}" + (f"; one win flipped {word(X, 'MAIN', h, hs, 1, R)}" if flip else "")); return h
X = table()
print("\n(1) RIVALS"); report("as frozen", X, CNT)
for n in sorted(A + SM, key=lambda n: miss(X, n, CNT)): print(f"  {n:4s} miss {miss(X, n, CNT):5.2f}, last 8 {miss(X, n, CNT[-8:]):5.2f} | main wins {wins(X, 'MAIN', n, CNT)}/{len(CNT)}, last 8 {wins(X, 'MAIN', n, CNT[-8:])}")
def pairs(X, names, hs, R=rep):
    out = []
    for a, b in itertools.combinations(names, 2):
        k = f"{a}+{b}"
        for t in CNT: X[t][k] = (X[t][a] + X[t][b]) / 2
        out.append(k)
    return sorted(out, key=lambda k: miss(X, k, hs, R))
for t, names in (("half-and-half of any two of A1 to A10", A), ("same, with the averages of point 12", A + SM)):
    P = pairs(X, names, CNT); print(f"{t}: {len(P)} pairs; the five hardest:")
    for k in P[:5]: print(f"  {k:7s} {word(X, 'MAIN', k, CNT)}; one flipped {word(X, 'MAIN', k, CNT, 1)}")
    near = [k for k in P if miss(X, k, CNT) <= miss(X, 'A5', CNT)]; print(f"  pairs at least as hard as A5: {len(near)}; main reaches 70 percent against {sum(wins(X, 'MAIN', k, CNT) >= .7 * len(CNT) for k in near)} of them")
HARD = pairs(X, A, CNT)[0]
def both(t, X, hs, R=rep):
    report(t, X, hs, R, False); k = pairs(X, A, hs, R)[0]; print(f"    hardest pair {k}: {word(X, 'MAIN', k, hs, 0, R)}")
print("\n(2) REPORTED FIGURES")
wb = [t for t in CNT if meta[t - 4]["print"] == "later"]; print("quarters whose year-ago base is worked back:", len(wb)); both("without them", X, [t for t in CNT if t not in wb])
wb2 = [t for t in CNT if any(meta.get(t - k, {}).get("print") == "later" for k in range(1, 10))]; both(f"without the {len(wb2)} that touch a worked-back figure in any forecast", X, [t for t in CNT if t not in wb2])
for e in (-.005, .005):
    R2 = dict(rep); R2[T("2016Q4")] = 2489 / (1.13 + e); both(f"rate without decimals moved by {e:+.3f}", table(R2), CNT, R2)
R3 = dict(rep); R3[T("2018Q4")] = 2433.0; X3 = table(R3); F3 = {t: X[t] if t <= T("2018Q4") else X3[t] for t in CNT}
both("2018Q4 restated as base, first print as target", F3, CNT)
print("\n(3) SEEN BEFOREHAND")
seen = {T(s) for s in "2017Q2 2017Q3 2017Q4 2018Q1 2018Q2 2018Q4 2019Q1 2019Q2 2019Q3 2019Q4 2024Q1 2024Q2 2024Q3 2025Q1 2025Q2 2025Q3 2026Q1 2026Q2 2026Q3".split()}
print("seen by scout or checker:", len(seen & set(CNT)), "of", len(CNT), "| of the last 8:", len(seen & set(CNT[-8:])), "(one more follows from the year's total) | listed in frozen_choices.json: of the last 8: 1")
print("\n(4) SAMPLING")
for t, p in (("Fridays only", lambda d: d.weekday() == 4), ("Saturdays only", lambda d: d.weekday() == 5), ("odd weeks only", lambda d: d.isocalendar()[1] % 2 == 1), ("even weeks only", lambda d: d.isocalendar()[1] % 2 == 0)):
    both(t, table(pick=p), CNT)
for e in (-.01, .01):
    Y = table()
    for t in CNT: Y[t]["MAIN"] *= 1 + e
    both(f"takings of the scored quarter {100 * e:+.0f} percent at the time", Y, CNT)
print("\n(5) ERAS")
both("no rival may lean on 2020 to 2022", table(cut2022=True), CNT); both("without 2024", X, [t for t in CNT if t // 4 != 2024]); both("2017 to 2019", X, [t for t in CNT if t // 4 < 2020]); both("2024 on", X, [t for t in CNT if t // 4 > 2023])
print("one quarter out at a time, grades against the hardest named:", end=" ")
g = {}
for x in CNT:
    hs = [t for t in CNT if t != x]; h = min(A, key=lambda n: miss(X, n, hs)); w = word(X, "MAIN", h, hs).split(" (")[0]; g[w] = g.get(w, 0) + 1
print(g); g = {}
for x in CNT:
    hs = [t for t in CNT if t != x]; w = word(X, "MAIN", HARD, hs).split(" (")[0]; g[w] = g.get(w, 0) + 1
print(f"  against {HARD}:", g)
print("national takings alone (N1): against A5", word(X, "N1", "A5", CNT), "| against", HARD, word(X, "N1", HARD, CNT))
print("\n(6) THE SIMPLER VERSIONS (named only as rivals, so they cannot raise the verdict)")
d = lambda t: 1 / 3 + 2 / 3 * W(t) / W(t - 4)
for t in CNT:
    X[t]["N5"] = rep[t - 4] * d(t); X[t]["N11"] = X[t]["N5"] * (rep[t - 1] / (rep[t - 5] * d(t - 1)) if t - 1 in rep and t - 5 in rep else 1)
for n in ("N5", "N11"): print(f"{n}: against A5 {word(X, n, 'A5', CNT)} | against {HARD} {word(X, n, HARD, CNT)}, one flipped {word(X, n, HARD, CNT, 1)}; miss without the worked-back bases {miss(X, n, [t for t in CNT if t not in wb]):.2f}")
print("main against N5", word(X, "MAIN", "N5", CNT), "| against N11", word(X, "MAIN", "N11", CNT))

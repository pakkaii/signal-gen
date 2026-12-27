"""Independent review, 28 December 2026. Own code; does not import or copy score.py.
Reads the raw Alberta lists (zip files), the saved reports, the rigs-running table and World Bank prices. Prints to out_review.txt.
No rig-days of any contractor and no reported figure of the company are printed by period."""
import collections, csv, datetime as dt, io, pathlib, re, statistics, sys, zipfile
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; E = H.parent / "c_western_energy"
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(); T = dt.timedelta
mean = statistics.fmean


def date(s):
    d, m, y = s.split()[:3]; return dt.date(int(y), MON.index(m.title()) + 1, int(d))


def back(q, k):
    n = int(q[:4]) * 4 + int(q[5]) - 1 - k; return f"{n // 4}Q{n % 4 + 1}"


def span(q):
    n = back(q, -1); return dt.date(int(q[:4]), int(q[5]) * 3 - 2, 1), dt.date(int(n[:4]), int(n[5]) * 3 - 2, 1)


Q = [f"{y}Q{k}" for y in (2018, 2019, 2024, 2025, 2026) for k in (1, 2, 3, 4)][:-1]
INFO = [f"2023Q{k}" for k in (1, 2, 3, 4)]

# ---------- 1. the raw lists ----------
notice, runs, saved, bundle, unread = {}, set(), {}, {}, 0      # notice -> first list that carried it
LINE = re.compile(r"(\d\d \w{3} \d{4}) (\d\d:\d\d):\d\d ([AP]M)")


def packs():
    for f in sorted((E / "data/aer").glob("*.zip")):
        z = zipfile.ZipFile(f); inner = [i for i in z.infolist() if i.filename.lower().endswith(".zip")]
        if inner:
            for i in inner:
                y, m = re.search(r"(20\d\d)-?(\d\d)", i.filename).groups(); yield (int(y), int(m)), dt.date(*i.date_time[:3]), zipfile.ZipFile(io.BytesIO(z.read(i)))
        else:
            y, m = re.search(r"(20\d\d)-?(\d\d)", f.name).groups(); yield (int(y), int(m)), None, z


for ym, when, z in packs():
    bundle[ym] = when or max(dt.date(*i.date_time[:3]) for i in z.infolist())     # 2026: single monthly files, so the newest daily file inside
    for i in z.infolist():
        if not i.filename.lower().endswith(".txt"): continue
        t = z.read(i).decode("latin1"); m = re.search(r"Run Date:\s*(\d\d \w{3} \d{4})", t)
        if not m: continue
        run = date(m[1]); runs.add(run); saved.setdefault(run, dt.date(*i.date_time[:3])); edge = None
        for l in t.splitlines():
            if re.match(r"-{10,}\s+-{10,}", l): edge = [x.span() for x in re.finditer("-+", l)]; continue
            a = LINE.search(l)
            if not a: continue
            if not edge or not re.match(r"\S\S/\d\d-\d\d-\d\d\d-\d\d[Ww]\d", l): unread += 1; continue
            cell = [l[p:q].strip() for p, q in edge]
            if cell[4][:1].islower(): unread += 1; continue                # columns shifted on that line
            k = (date(a[1]), a[2] + a[3], cell[4], cell[5], cell[-1], cell[0], cell[2])          # day, time, contractor, rig, type, well, licence
            notice[k] = min(notice.get(k, run), run)
print(f"1. Raw lists read again: {len(runs)} run dates, {len(notice)} different notices, {unread} lines not readable")
rig = collections.defaultdict(list)
for (act, _, con, no, *_x), run in notice.items():
    rig[con, no].append((run, run if act > run + T(1) or act < run - T(45) else act))
OWN = "Horizon Drilling Inc."
print("   contractor names on the lists that hold 'Horizon' or 'Western Energy':", sorted({k[0] for k in rig if re.search("horizon|western energy|stoneham", k[0], re.I)}))


memo = {}
def days(q, cut, who="own", year=False, cap=30, drop=0):
    """rig-days: a rig works on a day if it had a notice that day or in the 29 days before. Day by day."""
    key = (q, cut, who, year, cap, drop)
    if key in memo: return memo[key]
    a, b = span(q); b -= T(drop); n = 0
    for (con, _), v in rig.items():
        if (who == "own") != (con == OWN) and who != "all": continue
        on = set()
        for run, act in v:
            if run > cut or act >= b or act <= a - T(cap) or year and act.year != a.year: continue
            on.update(act.toordinal() + j for j in range(cap))
        n += sum(1 for x in on if a.toordinal() <= x < b.toordinal())
    memo[key] = n; return n


def started(q, cut, year):
    a, b = span(q); first = {}
    for (act, _, con, no, typ, well, lic), run in notice.items():
        if run > cut or year and act.year != a.year: continue
        x = run if act > run + T(1) or act < run - T(45) else act
        first[con, well] = min(first.get((con, well), x), x)
    return sum(a <= x < b for x in first.values())


# ---------- 2. the company's figures, read by my own reader from the report text ----------
def nums(s): return [float(x.replace(",", "")) for x in re.findall(r"(?<![\w(])\d[\d,]*\.?\d*(?![\d%)])", s)]


def report(q):
    t = (E / f"data/reports/wes_{q}.txt").read_text(encoding="latin1").splitlines()
    def line(pat, nth=0, frm=0):
        hit = [i for i in range(frm, len(t)) if re.match(r"\s*" + pat, t[i])]
        ok = []
        for i in hit:
            s = re.sub(r"\(US\$?\)|\(\d\)", " ", t[i]); n = nums(s)
            if len(n) < 2 and re.search(r"\(\d\)\s*$", t[i]): n = nums(re.sub(r"\(\d\)", " ", t[i + 1]))
            if len(n) >= 2: ok.append(n)
        return ok[nth]
    seg = [i for i, l in enumerate(t) if re.fullmatch(r"\s*Contract Drilling\s*", l) and any("stated in thousands" in x for x in t[i:i + 9]) and not any("per share" in x for x in t[i:i + 9])][0]
    old = int(q[:4]) * 10 + int(q[5]) < 20193
    return dict(R=line("Total revenue " if old else "Revenue ", frm=seg), D=line(r"Operating Days(\(\d\))? \d", 0), DU=line(r"Operating Days(\(\d\))? \d", 1),
                P=line(r"(Operating )?Revenue per Operating Day(?! ?\(US)", 0), PU=line(r"(Operating )?Revenue per Operating Day ?\(US", 0), X=line("US dollar to Canadian dollar", 0),
                GAS=line("30 day Spot AECO", 0)[1:])          # the first number is the "30" of the label


rep = {q: report(q) for q in [f"{y}Q{k}" for y in (2016, 2017, 2018, 2019, 2022, 2023, 2024, 2025, 2026) for k in (1, 2, 3, 4)] if (E / f"data/reports/wes_{q}.txt").exists()}
F = {}
for q, r in rep.items():
    F[q] = {k: v[0] for k, v in r.items()}
    F.setdefault(back(q, 4), {k: v[1] for k, v in r.items()})
typed = {r["quarter"]: r for r in csv.DictReader(open(H / "revenue.csv", encoding="utf-8"))}
name = dict(R="segment_revenue", D="canada_days", DU="us_days", P="canada_revenue_per_day", PU="us_revenue_per_day_usd", X="cad_per_usd")
diff = [(q, k) for q in typed for k in name if F[q][k] != float(typed[q][name[k]])]
print(f"2. Reports: {len(typed)} quarters x 6 values read by my own reader; different from the tester's table: {len(diff)} {diff}")
re_st = [(back(q, 4), k) for q, r in rep.items() for k in ("R",) if back(q, 4) in rep and r[k][1] != rep[back(q, 4)][k][0]]
print("   segment revenue printed differently a year later:", re_st or "never")
R = {q: v["R"] / 1000 for q, v in F.items()}; U = {q: v["DU"] * v["PU"] * v["X"] / 1e6 for q, v in F.items()}
C = {q: R[q] - U[q] for q in R}; P = {q: v["P"] for q, v in F.items()}; D = {q: v["D"] for q, v in F.items()}
G = {q: rep[q]["P"][0] / rep[q]["P"][1] for q in rep}                                          # yearly change in price per day, one report
REL = {r["quarter"]: dt.date.fromisoformat(r["release_date"]) for r in csv.DictReader(open(E / "reported.csv", encoding="utf-8")) if r["company"] == "Western" and r["release_date"]}
stamp = {}
for q in rep:
    m = re.search(r"Date: (\w+) (\d+), (20\d\d)", (E / f"data/reports/wes_{q}.txt").read_text(encoding="latin1")); stamp[q] = date(f"{m[2]} {m[1][:3]} {m[3]}")
print("   days from the date on the report to the results date used:", sorted({(REL[q] - stamp[q]).days for q in Q}))
for q in INFO: REL.setdefault(q, stamp[q])
RUNS = {r["for_quarter"]: float(r["active"]) for r in csv.DictReader(open(E / "rigs_running.csv", encoding="utf-8")) if r["company"] == "Western" and r["active"]}
import openpyxl
W, col = collections.defaultdict(list), None
for r in openpyxl.load_workbook(H.parent / "c_mmg/data/CMO-Historical-Data-Monthly.xlsx", read_only=True)["Monthly Prices"].iter_rows(values_only=True):
    if col is None and "Crude oil, WTI" in r: col = r.index("Crude oil, WTI")
    if isinstance(r[0], str) and re.fullmatch(r"\d{4}M\d\d", r[0]) and isinstance(r[col], (int, float)): W[f"{r[0][:4]}Q{(int(r[0][5:]) + 2) // 3}"].append(r[col])
W = {q: mean(v) for q, v in W.items() if len(v) == 3}


# ---------- 3. the frozen rule and all rivals ----------
def forecasts(q, before=5, cap=30, drop=0):
    y, l, l5, y2 = back(q, 4), back(q, 1), back(q, 5), back(q, 8); cut = REL[q] - T(before); one = q in ("2018Q1", "2023Q1")
    s = lambda x, yr=False: days(x, cut, "own", yr, cap, drop)
    a = lambda x, yr=False: days(x, cut, "all", yr)
    o = lambda x: days(x, cut, "others")
    gS = s(q, one) / s(y, one); f = {"MAIN": C[y] * gS + U[l]}
    if (cap, drop, before) != (30, 0, 5):
        return f
    f["S1"], f["S2"], f["S3"] = R[y] * gS, C[y] * gS * G[l] + U[l] if l in G else None, C[l] * s(q) / s(l) + U[l]
    f["X1"] = (C[y] - 6.4 * (y == "2017Q1")) * gS + U[l]
    p = [back(q, k) for k in range(1, 9)]; has = lambda n: all(k in R for k in p[:n]); gA = a(q, one) / a(y, one)
    f["N1"], f["N2"] = R[l], R[y]
    f["N3"] = R[y] * R[l] / R[l5] if l5 in R else None
    st = [R[back(q, k)] / R[back(q, k + 1)] for k in (4, 8) if back(q, k) in R and back(q, k + 1) in R]
    f["N4"] = R[l] * mean(st) if st else None
    f["N5"] = (R[l] + R[y]) / 2; f["N6"] = (R[y] + R[y2]) / 2 if y2 in R else None; f["N7"] = (R[y] + f["N3"]) / 2 if f["N3"] else None
    for n in (3, 4, 6): f[f"M{n}"] = mean(R[k] for k in p[:n]) if has(n) else None
    f["N8"] = R[y] * RUNS[q] / RUNS[y] if q in RUNS and y in RUNS else None
    e = [RUNS[k] for k in p[:4] if k in RUNS]
    f["N9"] = f["M4"] * RUNS[q] / mean(e) if q in RUNS and len(e) > 2 and f["M4"] else None
    f["N10"] = (f["N3"] + f["N8"]) / 2 if f["N3"] and f["N8"] else None
    f["N11"] = C[y] + U[l]; f["N12"] = C[y] * G[l] + U[l] if l in G else None
    f["O1"], f["O2"], f["O3"], f["O4"] = R[y] * W[q] / W[y], R[y] * (1 + W[q] / W[y]) / 2, R[l] * W[q] / W[l], R[y] * (1 + W[l] / W[l5]) / 2
    f["I1"], f["I1s"] = R[y] * gA, C[y] * gA + U[l]; f["I1p"] = C[y] * gA * G[l] + U[l] if l in G else None
    f["I2"], f["I2s"] = R[l] * a(q) / a(l), C[l] * a(q) / a(l) + U[l]
    f["I3"] = (f["I1s"] + f["N3"]) / 2 if f["N3"] else None; f["I4"] = (f["I1s"] + f["I2s"]) / 2; f["I5"] = (f["I1s"] + f["N8"]) / 2 if f["N8"] else None
    f["I6"] = f["I1"] * R[l] / R[l5] / (a(l) / a(l5)) if l5 in R and a(l5) else None; f["I7"] = (f["I1"] + f["I6"]) / 2 if f["I6"] else None
    k_ = lambda n, w=a: sum(C[j] for j in p[:n]) / sum(w(j) for j in p[:n]) * w(q) if has(n) and all(w(j) for j in p[:n]) else None
    for n in (2, 3, 4): f[f"K{n}"] = k_(n) + U[l] if k_(n) else None
    f["J1"] = mean((f["I1s"], f["I2s"], f["K4"])) if f["K4"] else None; f["J2"] = (f["I1s"] + f["O2"]) / 2
    # the list in review_rivals.md
    a0, b0 = span(q); half = lambda x, z: (f[x] + f[z]) / 2 if f[x] and f[z] else None
    f["V1"] = RUNS[q] * (b0 - a0).days * R[l] / (F[l]["D"] + F[l]["DU"]) if q in RUNS else None
    f["V2"] = R[l] * RUNS[q] / RUNS[l] if q in RUNS and l in RUNS else None
    f["V3"] = R[y] * sum(R[k] for k in p[:4]) / sum(R[k] for k in p[4:8]) if has(8) else None
    s4 = [back(y, k) for k in range(4)]
    f["V4"] = sum(R[k] for k in p[:4]) * R[y] / sum(R[k] for k in s4) if all(k in R for k in s4) else None
    for v, n in (("V5", 2), ("V6", 3), ("V7", 4)):
        f[v] = sum(D[j] for j in p[:n]) / sum(a(j) for j in p[:n]) * a(q) * P[l] / 1e6 + U[l] if has(n) and all(a(j) for j in p[:n]) else None
    f["V8"] = (f["V6"] - U[l]) / P[l] * P[y] * G[l] + U[l] if f["V6"] and l in G else None
    f["V9"] = C[l] / a(l) * (C[y] / a(y)) / (C[l5] / a(l5)) * a(q) + U[l] if l5 in C and a(l5) > 1000 and a(y) else None
    n = 0
    while n < 6 and p[n] in R and a(p[n]) > 1000: n += 1
    f["V10"] = k_(n) + U[l]; f["V11"] = k_(3, o) + U[l] if has(3) and all(o(j) for j in p[:3]) else None
    f["V12"] = f["K3"] - U[l] + mean(U[k] for k in p[:3]) if f["K3"] else None; f["V13"] = f["K3"] - U[l] + U[y] if f["K3"] else None
    f["V14"], f["V15"] = half("K3", "I1s"), half("K3", "N8")
    v = [f[k] for k in ("N2", "N8", "I1s", "I2s", "K3") if f[k]]; f["V16"] = statistics.median(v)
    tp = 6.4 * (y == "2017Q1"); f["V17"] = (C[y] - tp) * gA + U[l]; f["V18"] = R[y] - tp
    f["V19"] = C[y] * started(q, cut, one) / started(y, cut, one) + U[l]; f["V20"] = R[y] * (1 + rep[q]["GAS"][0] / rep[q]["GAS"][1]) / 2
    f["V21"], f["T1"] = half("K3", "V3"), half("K3", "N9")
    return f


f_, gap = {}, {}
for q in INFO + Q:
    f = forecasts(q); gap[q] = [k for k, v in f.items() if v is None]
    f_[q] = {k: (f["I1"] if k[0] != "V" and k != "T1" else f["K3"] or f["I1"]) if v is None else v for k, v in f.items()}
ms = lambda k, qs=Q, t=f_: [abs(t[q][k] / R[q] - 1) for q in qs]


def word(m, o, flip=0):
    n, w = len(m), [a < b for a, b in zip(m, o)]
    if n < 12: return "too few to judge"
    if (sum(w) - flip) / n >= .7 and sum(w[-8:]) - flip >= 5 and mean(m) < mean(o): return "worth building"
    return "build with caution" if mean(m) <= .9 * mean(o) and (sum(w) - flip) / n >= .5 else "skip"


def show(tag, m, o, flips=""):
    w = [a < b for a, b in zip(m, o)]
    g = word(m, o)
    if g == "worth building" and word(m, o, 1) != g: g = "caution (70% won, but not with one win flipped)"
    print(f"   {tag:62} {100 * mean(m):5.2f}% / {100 * mean(o):5.2f}%  won {sum(w):2} of {len(w)}, last 8: {sum(w[-8:])}  {g}{flips}")


old = {r["quarter"]: r for r in csv.DictReader(open(H / "scores.csv", encoding="utf-8"))}; far = collections.defaultdict(float)
for q in f_:
    for k in old[q]:
        if k in f_[q]: far[k] = max(far[k], abs(f_[q][k] / float(old[q][k]) - 1))
print(f"3. Frozen rule and {len(far) - 4} rivals rebuilt. Biggest difference from the tester, any quarter: main {100 * far['MAIN']:.3f}%; largest others {[(k, f'{100 * v:.2f}%') for k, v in sorted(far.items(), key=lambda x: -x[1])[:4]]}")
frozen = [k for k in far if k[0] in "NMOIKJ" and k != "MAIN"]; h = min(frozen, key=lambda k: mean(ms(k))); M, K = ms("MAIN"), ms(h)
nolist = [k for k in frozen if k[0] in "NMO"]; hn = min(nolist, key=lambda k: mean(ms(k)))
print(f"   frozen rivals {len(frozen)}; hardest {h}; hardest without any list figure {hn}")
show(f"GRADE A against {h}", M, K, "; one win flipped: " + word(M, K, 1)); show("grade B against S3", M, ms("S3")); show("grade B against S1", M, ms("S1")); show(f"without any list figure, {hn}", M, ms(hn), "; one win flipped: " + word(M, ms(hn), 1))
print("4. Reviewer's rivals (list committed first, 618d797). Ours / theirs")
new = [k for k in f_[Q[0]] if k[0] == "V" or k == "T1"]
for k in sorted(new, key=lambda k: mean(ms(k))): show(k + ("  [filled in: " + ",".join(q for q in Q if k in gap[q]) + "]" if any(k in gap[q] for q in Q) else ""), M, ms(k))
bad = [k for k in frozen + new if word(M, ms(k)) == "skip"]; print("   rivals that would make it 'skip':", bad or "none", "| rivals that hold it at caution:", sum(word(M, ms(k), 1) != "worth building" for k in frozen + new), "of", len(frozen + new))
print(f"5. How firm (against {h})")
fr = lambda m, o: "worth building" if word(m, o) == word(m, o, 1) == "worth building" else "build with caution" if word(m, o) == "worth building" else word(m, o)
near = sorted((i for i in range(19) if M[i] >= K[i]), key=lambda i: M[i] - K[i])
for n in (1, 2): print(f"   {n} more won: {13 + n} of 19:", fr([0 if i in near[:n] else m for i, m in enumerate(M)], K))
print("   wins fewer:", {n: word(M, K, n) for n in (1, 2, 3, 4)})
sub = lambda qs: (ms("MAIN", qs), ms(h, qs))
show("before 2020", *sub(Q[:8])); show("since 2024", *sub(Q[8:])); show("2025 and 2026", *sub(Q[12:]))
show("second quarters", *sub([q for q in Q if q[5] == "2"])); show("all but second quarters", *sub([q for q in Q if q[5] != "2"]))
gain = sorted(Q, key=lambda q: ms(h, [q])[0] - ms("MAIN", [q])[0]); show(f"without our two best ({gain[-1]}, {gain[-2]})", *sub([q for q in Q if q not in gain[-2:]])); show(f"without our worst ({gain[0]})", *sub([q for q in Q if q != gain[0]]))
show("without three quarters whose days were known", *sub([q for q in Q if q not in ("2024Q1", "2025Q2", "2025Q4")])); show("without 2019Q4 (no January 2020 lists)", *sub([q for q in Q if q != "2019Q4"])); show("with 2023", *sub(INFO + Q))
print("   any one quarter removed:", dict(collections.Counter(fr(*sub([x for x in Q if x != q])) for q in Q)), "| at least 70% won but not with one flipped:", sum(word(*sub([x for x in Q if x != q])) == "worth building" for q in Q))
g = [b - a for a, b in zip(M, K)]; print(f"   mean gain {100 * mean(g):.1f} points, standard error {100 * statistics.stdev(g) / 19 ** .5:.1f}")
show("take-or-pay money of early 2017 out of our base", ms("X1"), K)
for c in (15, 20, 25, 35, 40, 45):
    t = {q: forecasts(q, cap=c) for q in Q}; show(f"limit of {c} days instead of 30", ms("MAIN", Q, t), K)
for d in (3, 10, 30): show(f"last {d} days of the quarter missing", ms("MAIN", Q, {q: forecasts(q, drop=d) for q in Q}), K)
print("6. Timing, cut-off five days before results")
late, mix = [], {}
lag = collections.Counter((saved[r] - r).days for r in runs)
print("   daily lists: days from run date to the date the file was saved:", dict(sorted(lag.items())) if len(lag) < 9 else {"same day or next": lag[0] + lag[1], "others": sum(lag.values()) - lag[0] - lag[1]})
for era, y in (("2017-19", (2017, 2018, 2019)), ("2022-26", (2022, 2023, 2024, 2025, 2026))):
    x = [(saved[r] - r).days for r in runs if r.year in y]; print(f"      {era}: {sum(0 <= v <= 1 for v in x)} of {len(x)} saved on the run date or the day after")
for q in Q:
    a, b = span(q); cut = REL[q] - T(5); end = [(a.year, m) for m in range(a.month, a.month + 3)]
    known = [bundle[m] for m in end[-1:]]
    mix[q] = "in hand" if max(known) <= cut else "saved after the cut-off but before results" if max(known) <= REL[q] else "saved after results"
print("   save date of the quarter's last monthly bundle:", {v: [q for q in Q if mix[q] == v] for v in sorted(set(mix.values()))})
have = max(runs); print("   the same dates, in days before (+) or after (-) results:", {q: (REL[q] - bundle[span(q)[0].year, span(q)[0].month + 2]).days for q in Q})
print("   run dates on disk reach past the quarter's end and to the cut-off:", [q for q in Q if max(r for r in runs if r <= REL[q] - T(5)) < REL[q] - T(6)] or "all", "<- quarters with a gap before the cut-off")
t = {}
for q in Q:                                             # leave out the months at the end of the quarter whose bundle was not yet saved; same days off the year-ago quarter
    a, b = span(q); cut, drop, m = REL[q] - T(5), 0, a.month + 2
    while m >= a.month and bundle[a.year, m] and bundle[a.year, m] > cut:
        drop += (dt.date(a.year + (m == 12), m % 12 + 1, 1) - dt.date(a.year, m, 1)).days; m -= 1
    t[q] = forecasts(q, drop=drop) if drop else {"MAIN": f_[q]["MAIN"]}; t[q]["d"] = drop
print("   days that bundles alone would leave out:", {q: t[q]["d"] for q in Q if t[q]["d"]})
show("our forecast from bundles saved by the cut-off only", ms("MAIN", Q, t), K)
print("7. Direction against a year ago right in", sum((f_[q]["MAIN"] > R[back(q, 4)]) == (R[q] > R[back(q, 4)]) for q in Q), "of 19")
d_ = {r["quarter"]: r for r in csv.DictReader(open(E / "scores.csv", encoding="utf-8")) if r["company"] == "Western"}
dm = [float(d_[q]["MAIN"]) / float(d_[q]["reported"]) - 1 for q in Q]; rm = [f_[q]["MAIN"] / R[q] - 1 for q in Q]
print(f"   sister test: signed misses of days and of revenue, correlation {statistics.correlation(dm, rm):.2f}; same sign in {sum(a * b > 0 for a, b in zip(dm, rm))} of 19")

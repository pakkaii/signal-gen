"""Independent review of the MTR test. Own code: nothing is imported from score.py.   python -I -X utf8 review.py > out_review.txt
Needs the local files data/, periods.csv and out_first.txt. Prints agreement counts, averages and scores only: no passenger figure and no single forecast."""
import calendar, csv, datetime as D, gzip, itertools, pathlib, random, re, statistics as st, subprocess, zlib
P = pathlib.Path(__file__).resolve().parent
def rows(f): return list(csv.DictReader(open(P / f, encoding="utf-8")))
def say(*a): print(*a)

# ---------- passengers ----------
SRV = ("domestic", "airport", "cross", "lightrail_bus", "hsr"); MN = {m: i for i, m in enumerate(calendar.month_name) if m}
pax, raw = {}, {}
for line in csv.reader((P / "data/patronage_export.bin").read_text("utf-8-sig").splitlines()):
    w = (line[0] if line else "").split()
    if len(w) == 2 and w[0] in MN and w[1].isdigit():
        k = int(w[1]) * 12 + MN[w[0]] - 1; raw[k] = [line[i].replace(",", "") for i in (1, 3, 5, 7, 9)]
        pax[k] = {s: 0.0 if v in ("-", "") else float(v) for s, v in zip(SRV, raw[k])}
assert sorted(pax) == list(range(min(pax), max(pax) + 1))
# a half is numbered 2*year (January to June) or 2*year+1 (July to December)
num = lambda h: 2 * int(h[:4]) + int(h[5]) - 1; nam = lambda i: f"{i // 2}H{i % 2 + 1}"
six = lambda i: [i * 6 + j for j in range(6)]
fday = lambda i: D.date(i // 2, 7, 31) if i % 2 == 0 else D.date(i // 2 + 1, 2, 20)
def cnt(i, s, n=6):
    ks = six(i); got = sum(pax[k][s] for k in ks[:n])
    if n == 6: return got
    old = sum(pax[k - 12][s] for k in ks[:n])
    return got + (sum(pax[k - 12][s] for k in ks[n:]) * got / old if old else got / n * (6 - n))

# ---------- fares and revenue ----------
KEEP = []
def fares(shift=0, ael25=None, old18=False):
    out = []; KEEP.append(out)      # kept alive: the memo below uses id()
    for r in rows("fares.csv"):
        d = D.date.fromisoformat(r["effective"]); c = float(r["change_pct"])
        if d.year in (2013, 2014): d += D.timedelta(shift)
        if ael25 and d.year == 2025: c = ael25
        if old18 and d.year == 2018: d = D.date(2018, 6, 3)
        out.append((d, r["group"], 1 + c / 100))
    return out
FA = fares()
def lvl(i, g, F=None):
    a = D.date(i // 2, 1 + 6 * (i % 2), 1); b = D.date(i // 2, 7, 1) if i % 2 == 0 else D.date(i // 2 + 1, 1, 1); n = (b - a).days; t = 1.0; out = 0.0
    ev = sorted((d, c) for d, gg, c in (F or FA) if gg == g)
    for q in range(n):
        x = 1.0
        for d, c in ev:
            if d <= a + D.timedelta(q): x *= c
        out += x
    return out / n
memo = {}
def step(i, b, s, F=None):
    g = {"airport": "airport", "hsr": None}.get(s, "controlled")
    if g is None: return 1.0
    k = (i, b, g, id(F)); 
    if k not in memo: memo[k] = lvl(i, g, F) / lvl(b, g, F)
    return memo[k]
COL = SRV + ("intercity", "other"); REV, REL = {}, {}
for r in rows("revenue.csv"): i = num(r["half"]); REV[i] = {c: float(r[c] or 0) for c in COL + ("total",)}; REL[i] = D.date.fromisoformat(r["release_date"])
USED = {num(r["half"]): int(r["months_used"]) for r in rows("timing.csv")}

# ---------- forecasts ----------
def main(i, base=1, n=None, F=None, R=REV):
    n = n or USED[i]; tot = 0
    for s in SRV:
        p = cnt(i, s, n)
        if p == 0: continue
        b = i - base
        if not (b in R and R[b][s]): b = i - 1
        while b in R and cnt(b, s) == 0: b -= 1
        if not (b in R and R[b][s]) or REL[b] >= fday(i): return None
        tot += p * R[b][s] / cnt(b, s) * step(i, b, s, F)
    return tot + R[i - base]["other"] + R[i - base]["intercity"]
tp = lambda i, n=6: sum(cnt(i, s, n) for s in SRV)
def fr(i, b): x = REV[b]; t = x["total"]; return 1 + sum(x[s] * (step(i, b, s) - 1) for s in SRV) / t
def allf(i, n=None):
    n = n or USED[i]; T = lambda j: REV[j]["total"]; L, Y = i - 1, i - 2; ok = lambda j: j in REV and REL[j] < fday(i); o = {}
    if not ok(L): return None
    o["MAIN"] = main(i, 1, n)
    if ok(Y): o["S1"] = main(i, 2, n); o["S2"] = (o["MAIN"] + o["S1"]) / 2 if o["MAIN"] and o["S1"] else None
    o["S3"] = main(i, 1, 6); o["last_half"] = T(L); o["last_x_total_passengers"] = T(L) * tp(i, n) / tp(L); o["last_x_total_passengers_x_fare"] = o["last_x_total_passengers"] * fr(i, L)
    if ok(Y):
        o["year_ago"] = T(Y); g = tp(i, n) / tp(Y); o["year_ago_x_passengers"] = T(Y) * g; o["year_ago_x_fare"] = T(Y) * fr(i, Y); o["year_ago_x_passengers_x_fare"] = T(Y) * g * fr(i, Y)
        if ok(i - 3): o["year_ago_x_growth"] = T(Y) * T(L) / T(i - 3)
        if ok(i - 4): o["avg_two_years"] = (T(Y) + T(i - 4)) / 2
    return {k: v for k, v in o.items() if v}
F = {i: allf(i) for i in sorted(REV) if i >= num("2011H1")}
C = [i for i in F if i >= num("2012H1") and not 2020 <= i // 2 <= 2023 and i != num("2018H2")]
VER = ("MAIN", "S1", "S2", "S3"); RIV = ("last_half", "year_ago", "year_ago_x_growth", "avg_two_years", "year_ago_x_passengers", "year_ago_x_fare", "year_ago_x_passengers_x_fare", "last_x_total_passengers", "last_x_total_passengers_x_fare")
err = lambda i, v: abs(v / REV[i]["total"] - 1) * 100
E = lambda k, H=C: [err(i, F[i][k]) for i in H]
mean = st.fmean

say("1. REBUILD")
seen = bad = 0; gap = 0; per = {num(r["half"]): r for r in rows("periods.csv")}
for i in F:
    for k in VER + RIV:
        a, b = per[i][k], F[i].get(k)
        if (a == "") != (b is None): bad += 1; continue
        if b is not None: seen += 1; d = abs(float(a) - b); gap = max(gap, d); bad += d > .0501
say(f"forecasts compared {seen}, disagreeing beyond rounding {bad}, largest gap HK${gap:.3f}m (periods.csv is rounded to 0.1); halves {len(F)}, counted {len(C)}")
txt = (P / "out_first.txt").read_text("utf-8"); pub = (P / "out_first_public.txt").read_text("utf-8")
def group(t, name): return re.search(r"== " + re.escape(name) + r".*?\n(.*?)(?:\n\n|\Z)", t, re.S)[1]
GR = {"COUNTED": C, "last 8 counted": C[-8:], "2012 to 2019": [i for i in C if i // 2 < 2020], "2024 on": [i for i in C if i // 2 > 2023], "2020 to 2023": [i for i in F if 2020 <= i // 2 <= 2023],
      "June half": [i for i in C if i % 2 == 0], "December half": [i for i in C if i % 2], "without 2019": [i for i in C if i // 2 != 2019], "without 2026H1": [i for i in C if i != num("2026H1")]}
ok = no = 0
for t in (txt, pub):
    for g, H in GR.items():
        for l in group(t, g).splitlines():
            m = re.match(r"\s+(\w+)\s+n=\s*(\d+)\s+average miss\s+([\d.]+)%.*halves\s+([\d.]+)%, MAIN closer in (\d+)", l)
            if m:
                e, o = E(m[1], H), E("MAIN", H); w = sum(x < y for x, y in zip(o, e)); good = (int(m[2]), m[3], m[4], int(m[5])) == (len(H), f"{mean(e):.2f}", f"{mean(o):.2f}", w); ok += good; no += not good
        for m in re.finditer(r"(\w+) against (\w+): won (\d+) of (\d+), ([\d.]+)% v ([\d.]+)%", group(t, g)):
            a, b = E(m[1], H), E(m[2], H); good = (int(m[3]), int(m[4]), m[5], m[6]) == (sum(x < y for x, y in zip(a, b)), len(H), f"{mean(a):.2f}", f"{mean(b):.2f}"); ok += good; no += not good
say(f"score lines in out_first.txt and out_first_public.txt: agree {ok}, disagree {no}")

say("\n2. INPUTS AGAINST THE SAVED DOCUMENTS")
def text(f):
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf-8", "replace"); u = subprocess.run(["pdftotext", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    return re.sub(r"(?<=\d) ?, ?(?=\d{3})", ",", t + "\n" + u)
DOC = {f.stem: text(f) for f in sorted((P / "data/results").glob("*.pdf"))}
PR = rows("printed.csv"); hit = tot = 0; lost = []
has = lambda t, s: re.search(rf"(?<![\d,.]){re.escape(s)}(?![\d,]|\.\d)", t)
for r in PR:
    t = DOC[r["announced"].replace("-", "")]
    for c in COL + ("total",):
        if r[c] and float(r[c]): tot += 1; g = bool(has(t, f"{float(r[c]):,.0f}")); hit += g; lost += [] if g else [f"{r['period']} {c}"]
say(f"typed revenue figures (not zero): {tot}; printed in the announcement credited: {hit}; not printed there (worked out or combined): {lost}")
bad = 0
for r in PR:
    s = sum(float(r[c] or 0) for c in COL); bad += abs(s - float(r["total"])) > 1.5
say(f"announcements where the services do not add up to the total within HK$1.5m: {bad} of {len(PR)}")
fy = {r["period"]: r for r in PR}; bad = 0
for i in REV:
    y, k = i // 2, i % 2; q = fy.get(f"{y}FY"); h = fy.get(f"{y}H1"); v = float(q["total"]) - float(h["total"]) if k else float(h["total"]); bad += abs(v - REV[i]["total"]) > .01
    if k: bad += sum(abs(float(q[c] or 0) - float(h[c] or 0) - REV[i][c]) > .01 for c in COL if not (y == 2012 and c in ("lightrail_bus", "intercity")))
say(f"July to December = full year less January to June, first prints: {bad} mismatches in {len(REV)} halves")
re_ok = re_no = 0; chg = []
for r in PR:
    nx = f"{int(r['period'][:4]) + 1}{r['period'][4:]}"
    if nx in fy and float(r["total"]) and r["period"] not in ("2010H1", "2011H1"):
        g = bool(has(DOC[fy[nx]["announced"].replace("-", "")], f"{float(r['total']):,.0f}")); re_ok += g; re_no += not g; chg += [] if g else [r["period"]]
say(f"first-printed total repeated unchanged a year later: {re_ok}; not found there: {chg}")
mon = "January February March April May June July August September October November December".split(); g = 0
for r in PR:
    d = D.date.fromisoformat(r["announced"]); g += bool(re.search(rf"{d.day}\s+{mon[d.month - 1]},?\s+{d.year}", DOC[d.isoformat().replace('-', '')]))
say(f"announcement date printed inside the document: {g} of {len(PR)}")
lst = {r["date"]: r for r in rows("documents.csv") if r["kind"] == "results"}; say("dates and links equal to the exchange's list:", sum(lst.get(r["announced"], {}).get("link") == r["link"] for r in PR), "of", len(PR), "; times", min(lst[r["announced"]]["time_hkt"] for r in PR), "to", max(lst[r["announced"]]["time_hkt"] for r in PR))
h = n = near = lr = lrn = 0; ms = []
for r in PR:
    y = int(r["period"][:4]); I = [2 * y] if r["period"].endswith("H1") else [2 * y, 2 * y + 1]; t = DOC[r["announced"].replace("-", "")]
    for s in SRV:
        v = sum(cnt(i, s) for i in I) / 1000
        if v < .05: continue
        if s == "lightrail_bus": lrn += 1; lr += any(-.11 < v - float(x.replace(",", "")) < .02 * v for x in re.findall(r"(?<![\d,.])\d[\d,]*\.\d(?![\d%])", t)); continue
        n += 1; g = bool(has(t, f"{v:,.1f}")); h += g
        if not g: ms.append(f"{r['period']} {s}"); near += any(has(t, f"{v + e:,.1f}") for e in (-.1, .1))
say(f"passengers, half-year and yearly sums of today's table against the boardings printed at the time (millions, 1 decimal): {h} of {n} found; the other {len(ms)} ({', '.join(ms)}) within 0.1m of a printed number: {near}")
say(f"  Light Rail and Bus column (today's table adds Intercity, most papers do not): a printed number equal or up to 2% lower in {lr} of {lrn}; a weak check")

say("\n3. MONTHS IN PRINT")
CP = {}
for f in sorted((P / "data/snaps").glob("*.html")):
    b = f.read_bytes(); b = zlib.decompressobj(47).decompress(b) if b[:2] == b"\x1f\x8b" else b; t = b.decode("utf-8", "replace"); m = re.search(r"Patronage Figures for\s+(\w+)\s+(\d{4})", t)
    if not m: continue
    CP[f.stem] = int(m[2]) * 12 + MN[m[1]] - 1, [x.replace(",", "") for x in re.findall(r"<td>\s*([\d,]+)\s*</td>", t)]
lead = lambda c: D.datetime.strptime(c, "%Y%m%d%H%M%S") + D.timedelta(hours=8)
say(f"copies read {len(CP)}; newest month equal to copies.csv: {sum(CP[r['copy_taken_utc']][0] == int(r['newest_month_shown'][:4]) * 12 + int(r['newest_month_shown'][5:]) - 1 for r in rows('copies.csv'))}")
rev = [c for c, (k, v) in CP.items() if not set(x for x in raw[k][:4]) <= set(v)]; say("copies whose four main counts differ from today's table:", rev, "; High Speed Rail count different (timing.py does not compare this column):", [c for c, (k, v) in CP.items() if raw[k][4] not in ("-", "") and raw[k][4] not in v])
early, direct, fifth = [], [], []
for i in C:
    b = [k for c, (k, v) in CP.items() if lead(c).date() <= fday(i)]; new = max(b, default=0); last = six(i)[5]
    if USED[i] == 6 and new < last: early.append(nam(i))
    (direct if new >= six(i)[USED[i] - 1] else fifth).append(nam(i))
say("counted halves using a month no dated copy shows:", early or "none", "\n  last month used is itself shown by a copy on time:", len(direct), "of", len(C), "; rests on the timetable:", len(fifth), fifth)
aft = []
for i in C:
    late = [c for c, (k, v) in CP.items() if k == six(i)[5] - 1 and fday(i) < lead(c).date() <= REL[i]]; aft += [nam(i)] if late else []
say("  halves where a copy after the forecast date still lacks the last month:", aft or "none")
say("  base half's results out before the forecast date:", all(REL[i - 1] < fday(i) for i in C), "; lead", min((REL[i] - fday(i)).days for i in C), "to", max((REL[i] - fday(i)).days for i in C), "middle", st.median((REL[i] - fday(i)).days for i in C))

say("\n4. THE VERDICT")
M = E("MAIN"); X = num("2019H1"); X2 = num("2019H2"); NOH = SRV[:4]; T = lambda j: REV[j]["total"]
def line(name, f, H=C, main_=None):
    e = [err(i, f(i)) for i in H]; o = main_ or E("MAIN", H); w = sum(a < b for a, b in zip(o, e)); w8 = sum(a < b for a, b in zip(o[-8:], e[-8:])); s = 1 - sum(o) / sum(e)
    v = "caution" if s >= .1 and 2 * w >= len(H) else "skip"; say(f"  {name:92s} {mean(o):.2f}% v {mean(e):.2f}%, {s * 100:6.{2 if "TESTER" in name else 1}f}% smaller, won {w} of {len(H)}, last 8 {w8}   -> {v}"); return e
FZ = lambda k: (lambda i: F[i][k]); Q, QF = "last_x_total_passengers", "last_x_total_passengers_x_fare"
line("FROZEN hardest: last half x total passengers", FZ(Q)); line("frozen: the same x fare", FZ(QF))
nx = USED[X]; h18 = REV[X - 1]["hsr"]; g4 = sum(cnt(X, s, nx) for s in NOH) / sum(cnt(X - 1, s) for s in NOH); rest = T(X - 1) - h18
wf = lambda: (sum(REV[X - 1][s] * step(X, X - 1, s) for s in NOH) + REV[X - 1]["intercity"] + REV[X - 1]["other"])
only = lambda v, k=Q: (lambda i: v if i == X else F[i][k])
say(" the rule's own form (last year's figure plus the known addition: High Speed Rail's revenue a day in 2018 x the extra days; 2019 only)")
add = {X: h18 / 100 * 181, X2: h18 / 100 * 84}
line("year ago + addition", lambda i: F[i]["year_ago"] + add.get(i, 0)); line("year ago x fare + addition", lambda i: F[i]["year_ago_x_fare"] + add.get(i, 0))
line("year ago x passengers without the new line x fare + addition", lambda i: F[i]["year_ago_x_passengers_x_fare"] if i not in add else (T(i - 2) - REV[i - 2]["hsr"]) * sum(cnt(i, s, USED[i]) for s in NOH) / sum(cnt(i - 2, s) for s in NOH) * fr(i, i - 2) + REV[i - 2]["hsr"] + add[i])
line("last half + addition", lambda i: F[i]["last_half"] + (h18 / 100 * 81 if i == X else 0))
say(" the tester's form and its neighbours (only January to June 2019 differs from the frozen rival)")
line("TESTER: other services x their passengers + new line by days (100 -> 181)", only(rest * g4 + h18 * 1.81)); line("tester, x fare", only(wf() * g4 + h18 * 1.81, QF))
line("new line by days, 99 days counted", only(rest * g4 + h18 / 99 * 181)); line("new line by months (3.27 -> 6)", only(rest * g4 + h18 / (3 + 8 / 30) * 6)); line("new line doubled", only(rest * g4 + h18 * 2))
line("new line by its own passengers", only(rest * g4 + h18 * cnt(X, "hsr", nx) / cnt(X - 1, "hsr"))); line("frozen forecast + addition (81 days)", only(F[X][Q] + h18 * .81))
line("last half made full (184 days of the new line, passengers too) x total passengers", only((T(X - 1) + h18 * .84) * tp(X, nx) / (tp(X - 1) + cnt(X - 1, "hsr") * .84)))
line("(last half + addition) x passengers without the new line", only((T(X - 1) + h18 * .81) * g4))
KN = lambda i: rest * g4 + h18 * 1.81 if i == X else F[i][Q]
say(f" gap to the bar with the tester's form: our miss would have to be {(mean(M) - .9 * mean(err(i, KN(i)) for i in C)):.4f} points smaller; all 20 halves together {(sum(M) - .9 * sum(err(i, KN(i)) for i in C)):.3f} points")
say(" small choices that move it (tester's form)")
def alt(name, f): line(name, KN, C, [err(i, f(i)) for i in C])
for d in (-7, 7): G = fares(d); alt(f"June 2013 and 2014 fare days (unverified) moved {d:+d} days, our side only", lambda i, G=G: main(i, F=G))
G2 = fares(0, 9.24); alt("Airport Express 2025 at +9.24% as printed later", lambda i: main(i, F=G2)); alt("our side with six months everywhere (S3)", lambda i: main(i, n=6))
G3 = fares(old18=True); alt("June 2018 fare rise on 3 June, as first frozen (amended to 30 June before the first score)", lambda i: main(i, F=G3)); line("  the same against the frozen rival", FZ(Q), C, [err(i, main(i, F=G3)) for i in C])
say(" both sides rebuilt with other months")
def both(name, nf):
    a = {i: allf(i, nf(i)) for i in C}; o = [err(i, a[i]["MAIN"]) for i in C]; n = nf(X); g = sum(cnt(X, s, n) for s in NOH) / sum(cnt(X - 1, s) for s in NOH)
    line(name + ": frozen rival", lambda i: a[i][Q], C, o); line(name + ": tester's rival", lambda i: rest * g + h18 * 1.81 if i == X else a[i][Q], C, o)
both("last month always missing", lambda i: 5); both("last two months always missing", lambda i: 4); both("all six months", lambda i: 6)
both("timetable halves given six months", lambda i: 6 if any(r["half"] == nam(i) and "no copy" in r["basis"] for r in rows("timing.csv")) else USED[i])
say(" without the most influential half, and eras (frozen rivals)")
for nme, H in (("without January to June 2019", [i for i in C if i != X]), ("without 2019", GR["without 2019"]), ("last 8", C[-8:]), ("last 8 without January to June 2019", [i for i in C if i != X][-8:]), ("2024 on", GR["2024 on"]), ("only halves where a copy shows the last month used", [i for i in C if nam(i) in direct])):
    line(nme + ": x total passengers", FZ(Q), H); line(nme + ": x total passengers x fare", FZ(QF), H)
line("last 8, tester's rival", KN, C[-8:])
for nme, r in (("frozen", [err(i, F[i][Q]) for i in C]), ("tester's", [err(i, KN(i)) for i in C])):
    f1 = [nam(C[j]) for j in range(20) if 1 - (sum(M) - M[j]) / (sum(r) - r[j]) < .1]; f2 = [(nam(C[a]), nam(C[b])) for a, b in itertools.combinations(range(20), 2) if 1 - (sum(M) - M[a] - M[b]) / (sum(r) - r[a] - r[b]) < .1]
    random.seed(7); z = []
    for _ in range(20000): J = random.choices(range(20), k=20); z.append(1 - sum(M[j] for j in J) / sum(r[j] for j in J) >= .1 and 2 * sum(M[j] < r[j] for j in J) >= 20)
    w = sum(a < b for a, b in zip(M, r)); random.seed(8); q = []
    say(f" {nme} rival: one half left out takes the margin under 10% in {len(f1)} of 20 {f1 if len(f1) < 6 else ''}; two left out {len(f2)} of 190, of which with 2019H1 {sum('2019H1' in x for x in f2)}; wins {w}: {w - 9} must flip to lose the half, {14 - w} to reach 70%; redraws of the 20 halves that still say caution {mean(z):.0%}")

say("\n5. HARDEST RIVAL IN EACH PERIOD (frozen rivals; then MAIN's record against the one hardest overall)")
GR2 = {"counted 20": C, "last 8": C[-8:], "2012 to 2019": GR["2012 to 2019"], "2024 on": GR["2024 on"], "without January to June 2019": [i for i in C if i != X], "without 2019": GR["without 2019"], "without January to June 2026": GR["without 2026H1"], "January to June": GR["June half"], "July to December": GR["December half"], "2020 to 2023": GR["2020 to 2023"], "13 with a dated copy": [i for i in C if any(r["half"] == nam(i) and "no copy" not in r["basis"] for r in rows("timing.csv"))]}
for g, H in GR2.items():
    o = E("MAIN", H); k = sorted(RIV, key=lambda k: mean(E(k, H))); w = lambda k: sum(a < b for a, b in zip(o, E(k, H))); ww = min(RIV, key=w)
    say(f"  {g:30s} n={len(H):2d} MAIN {mean(o):5.2f}% | hardest {k[0]} {mean(E(k[0], H)):.2f}% won {w(k[0])} | next {k[1]} {mean(E(k[1], H)):.2f}% won {w(k[1])} | fewest wins against {ww}: {w(ww)}")
say(" other plain rivals, built after the score (information only)")
Yk = lambda i: F[i]["year_ago_x_passengers_x_fare"] if i not in add else (T(i - 2) - REV[i - 2]["hsr"]) * sum(cnt(i, s, USED[i]) for s in NOH) / sum(cnt(i - 2, s) for s in NOH) * fr(i, i - 2) + REV[i - 2]["hsr"] + add[i]
line("average of last half and year ago, each x total passengers x fare", lambda i: (F[i][QF] + F[i]["year_ago_x_passengers_x_fare"]) / 2)
K2 = lambda i: ((wf() * g4 + h18 * 1.81 if i == X else F[i][QF]) + Yk(i)) / 2
line("the same, knows the new line", K2); line("the same against S2 (its split twin; S2 cannot decide)", K2, C, E("S2")); line("last half x Domestic passengers only", lambda i: T(i - 1) * cnt(i, "domestic", USED[i]) / cnt(i - 1, "domestic"))
sg = lambda i: F[i]["MAIN"] / T(i) - 1
say("  sign of our misses: January to June too low", sum(sg(i) < 0 for i in GR["June half"]), "of", len(GR["June half"]), "; July to December too high", sum(sg(i) > 0 for i in GR["December half"]), "of", len(GR["December half"]), "; last four too high", sum(sg(i) > 0 for i in C[-4:]))

say("\n6. CAN PASSENGERS BE WORKED BACK FROM COMMITTED FILES?")
chk = (P / "out_checks.txt").read_text("utf-8"); a, b = re.search(r"PATTERN.*?June (\[.*?\]).*?December (\[.*?\])", chk).groups()
sgn = dict(zip(GR["June half"], map(float, a[1:-1].split(",")))) | dict(zip(GR["December half"], map(float, b[1:-1].split(","))))
say(f"  out_checks.txt: our forecast for {len(sgn)} halves follows from the signed misses and revenue.csv; largest error {max(err(i, F[i]['MAIN']) * 0 + abs(T(i) * (1 + sgn[i] / 100) / F[i]['MAIN'] - 1) * 100 for i in sgn):.2f}%. One number a half for five services: no single service follows.")
SH, SM = 20 * 1.88, 20 * 1.50; L1 = {num(m[1]): float(m[2]) for m in re.finditer(r"without (\d{4}H\d) ([\d.]+) won", pub)}; go = []
for i in L1:
    x = SH - (SM - abs(sgn[i])) / L1[i]; go.append(min(abs(T(i) * (1 + s * x / 100) / T(i - 1) / (tp(i, USED[i]) / tp(i - 1)) - 1) * 100 for s in (1, -1)))
say(f"  out_first_public.txt (leave-one-out ratios) with out_checks.txt: growth in TOTAL passengers of each counted half, sign of the miss guessed: middle error {st.median(go):.2f} points, largest {max(go):.2f}")
m = re.search(r"last half x total passengers ([\d,]+)", (P / "out_extra.txt").read_text("utf-8")); i = num("2026H1"); f4 = float(m[1].replace(",", "")) / T(i); say(f"  out_extra.txt and results.md (live forecast): growth in total passengers from January-June 2026 to July-December 2026 (four months, scaled up) follows within {abs(f4 / (tp(i + 1, 4) / tp(i)) - 1) * 100:.3f}%. This is after the last results paper, so the company has not printed it there.")
x9 = float(re.search(r"rivals that know the new line ([\d.]+)", chk)[1]); say(f"  out_checks.txt, January to June 2019: growth without the new line follows within {min(abs((T(X) * (1 + s * x9 / 100) - h18 * 1.81) / rest / g4 - 1) * 100 for s in (1, -1)):.2f}%")

say("\n7. GIT HISTORY OF THE FOLDER")
root = P.parent.parent; git = lambda *a: subprocess.run(["git", "-C", str(root), *a], capture_output=True).stdout
blobs = {}
for c in git("log", "--format=%H", "--", "studies/c_mtr").decode().split():
    for l in git("ls-tree", "-r", c, "studies/c_mtr").decode().splitlines(): q, f = l.split("\t"); blobs[q.split()[2]] = f
figs = {x for r in raw.values() for x in r if x.isdigit() and len(x) >= 5}; figs |= {f"{int(x):,}" for x in figs}
sums = {f"{cnt(i, s) / 1000:,.1f}" for i in range(num("2010H1"), num("2026H1") + 1) for s in SRV if cnt(i, s) > 1e4} | {f"{tp(i) / 1000:,.1f}" for i in range(num("2010H1"), num("2026H1") + 1)}
kw = re.compile("|".join(("kai" + "ji", "App" + "Data", r"C:[\\/]+Users", r"gm" + "ail", r"[\w.+-]+@[\w-]+\.[\w.]+")), re.I); leak, pers, names = [], [], set()
for b, f in blobs.items():
    if f.endswith(("review.md", "review.py", "out_review.txt")): continue
    t = git("cat-file", "blob", b).decode("utf-8", "replace"); names.add(f.split("/")[-1])
    z = set(re.findall(r"(?<![\d,.])\d{1,3}(?:,\d{3})+(?![\d,])|(?<![\d,./-])\d{5,7}(?![\d,.])", t)) & figs; leak += [(f, len(z))] if z else []
    y = {v for v in re.findall(r"(?<![\d,.+-])[\d,]+\.\d(?![\d%])", t)} & sums; leak += [(f, "half-year total", len(y))] if y else []
    pers += [(f, "address ending " + x.split("@")[1] if "@" in x else "a personal string") for x in set(kw.findall(t))]
say(f"  versions of files read {len(blobs)}, file names {len(names)}; local-only files ever committed: {sorted(names & {'periods.csv', 'out_first.txt', 'patronage_export.bin', 'patronage.csv'}) or 'none'}; any path under data/: {any('/data/' in f for f in blobs.values())}")
say("  files holding a number equal to a monthly passenger count, or a half-year count in millions:", leak or "none"); say("  personal details:", sorted(set(pers)) or "none")

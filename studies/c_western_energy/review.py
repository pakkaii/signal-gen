"""Independent review, 26 December 2026. Own code, written from frozen_choices.json, not from score.py or notices.py.
Reads data/aer/*.zip (the raw lists), reported.csv, rigs_running.csv. Prints to out_review.txt.
Everything after section 2 was made up after the score was seen, so it can lower a verdict but never raise one."""
import collections
import csv
import datetime as dt
import io
import itertools
import pathlib
import re
import statistics
import zipfile

H = pathlib.Path(__file__).resolve().parent
T = dt.timedelta
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def pd(s):
    d, m, y = s.split()[:3]
    return dt.date(int(y), MON.index(m.title()) + 1, int(d))


# ---------- 1. raw lists ----------
files = []                                     # (month the list belongs to, name, saved, bundle saved, text)
for z in sorted((H / "data/aer").glob("*.zip")):
    top = zipfile.ZipFile(z)
    packs = [(i.filename, dt.date(*i.date_time[:3]), top.read(i)) for i in top.infolist() if i.filename.lower().endswith(".zip")]
    if not packs:
        packs = [(z.name, max(dt.date(*i.date_time[:3]) for i in top.infolist()), z.read_bytes())]
    for nm, saved, blob in packs:
        y, m = re.search(r"(20\d\d)-?(\d\d)", nm).groups()
        for i in (q := zipfile.ZipFile(io.BytesIO(blob))).infolist():
            if i.filename.lower().endswith(".txt"):
                files.append(((int(y), int(m)), i.filename, dt.date(*i.date_time[:3]), saved, q.read(i).decode("latin1")))
BUNDLE = {}
seen = {}
runs = collections.defaultdict(set)
late_run, unread, odd = [], [], 0
for ym, nm, fs, bs, t in files:
    BUNDLE[ym] = bs
    m = re.search(r"Run Date:\s*(\d\d \w{3} \d{4})", t)
    if not m:
        odd += 1
        continue
    run = pd(m.group(1))
    runs[ym].add(run)
    n = re.search(r"(\d\d)(\d\d)\.txt", nm, re.I)
    if n:
        named = dt.date(ym[0], int(n.group(1)), int(n.group(2))) if 1 <= int(n.group(1)) <= 12 and int(n.group(2)) <= 31 else None
        if named and abs((run - named).days) > 1:
            late_run.append((nm, str(run)))
    for ln in t.splitlines():
        a = re.search(r"\d\d \w{3} 20\d\d \d\d:\d\d:\d\d [AP]M", ln)
        if not a:
            continue
        b = re.search(r".*\s([A-Z]?\d{6,7}|\d{7})\s+(\S{4})\s+([A-Z&].*)$", ln[:a.start()].rstrip())
        if not b:
            unread.append(ln[60:150])
            odd += 1
            continue
        lic, ba, rest = b.groups()
        p = re.match(r"(.*\S)\s+(\S+)$", rest)
        con, rig = (p.group(1), p.group(2)) if p else (rest, "")
        act = pd(a.group(0))
        if (act - run).days > 1 or (run - act).days > 45:
            act = run
        k = (con, rig, act, a.group(0)[12:], lic, ln[:19])
        seen[k] = min(seen.get(k, (run, bs)), (run, bs))
ROW = [(run, bs, con, rig, act) for (con, rig, act, *_), (run, bs) in seen.items()]
print("1. Raw lists:", len(files), "files,", len(ROW), "different notices, lines not read:", odd)
print("   lines not read:", unread)
# the 2026 bundles: the day the regulator's server says each was saved (requests_log.csv); it beats the dates inside
for m_, d_ in {1: (2, 13), 2: (3, 12), 3: (4, 15), 4: (7, 10), 5: (7, 10), 6: (7, 10), 7: (8, 25), 8: (9, 8), 9: (10, 13), 10: (11, 30)}.items():
    BUNDLE[2026, m_] = dt.date(2026, *d_)
print("   names with 'Horizon':", collections.Counter(c for _, _, c, _, _ in ROW if "orizon" in c.lower()))
print("   lists whose printed run date is more than a day from the file's name:", len(late_run), late_run[:12])


def qn(q, k):
    n = int(q[:4]) * 4 + int(q[5]) - 1 + k
    return f"{n // 4}Q{n % 4 + 1}"


def lim(q):
    f = lambda s: dt.date(int(s[:4]), 3 * int(s[5]) - 2, 1)
    return f(q), f(qn(q, 1))


NAMES = {"Western": {"Horizon Drilling Inc.": None},
         "Ensign": {"Ensign Drilling Inc.": None, "Trinidad Drilling Ltd.": dt.date(2018, 11, 27)},
         "Total": {"Savanna Drilling Corp.": dt.date(2017, 4, 5), "Chinook Drilling Inc.": None}}


def rigs(known, jan_only=None):
    """known(run, bundle) says whether an outsider had the list; jan_only = years whose own notices alone count."""
    g = collections.defaultdict(set)
    for run, bs, con, rig, act in ROW:
        if known(run, bs) and (jan_only is None or (act.year, act.month > 3) in ((jan_only - 1, False), (jan_only, False))):
            g[con, rig].add(act)
    return {k: sorted(v) for k, v in g.items()}


def days(g, a, b, own=None, cap=30, minus=None):
    tot = 0
    for (con, rig), v in g.items():
        if own is not None and con not in own or minus and con in minus:
            continue
        lo = max(a, own[con]) if own and own[con] else a
        for s, nxt in zip(v, v[1:] + [dt.date(2999, 1, 1)]):
            tot += max(0, (min(nxt, s + T(cap), b) - max(s, lo)).days) if s < b else 0
    return tot


REP, REL = collections.defaultdict(dict), collections.defaultdict(dict)
for r in csv.DictReader(open(H / "reported.csv", encoding="utf8")):
    REP[r["company"]][r["quarter"]] = float(r["days"])
    if r["release_date"]:
        REL[r["company"]][r["quarter"]] = dt.date.fromisoformat(r["release_date"])
RUN = {(r["company"], r["for_quarter"]): float(r["active"]) for r in csv.DictReader(open(H / "rigs_running.csv", encoding="utf8")) if r["active"]}
QS = [f"{y}Q{k}" for y in (2018, 2019, 2024, 2025, 2026) for k in (1, 2, 3, 4)][:-1]
CNT = {"Western": QS, "Ensign": QS[:3] + QS[8:], "Total": QS[2:]}


def book(co, q, cut=2, known=None):
    last = REL[co][q] - T(cut)
    kn = known or (lambda run, bs: run <= last)
    plain = rigs(kn)
    return plain, (rigs(kn, 2018) if q == "2018Q1" else plain)


BOOK = {(co, q): book(co, q) for co in NAMES for q in CNT[co]}
miss = lambda f, a: abs(f - a) / a
mean = statistics.fmean


def show(tag, F, co, qs=None, main=None):
    qs, A = qs or CNT[co], REP[co]
    main = main or MAIN[co]
    r, m = [miss(F[q], A[q]) for q in qs], [miss(main[q], A[q]) for q in qs]
    w = [x < y for x, y in zip(m, r)]
    v = grade(w, m, r)
    print(f"   {tag:58} {100 * mean(r):5.1f}%  won {sum(w):2} of {len(w)}  last 8: {100 * mean(r[-8:]):5.1f}%, {sum(w[-8:])}   {v}")
    return mean(r), sum(w), v


def grade(w, m, r, flip=0):
    n, k, l8 = len(w), sum(w) - flip, sum(w[-8:]) - flip
    if n < 12:
        return "too few"
    if k / n >= .7 and l8 >= 5 and mean(m) < mean(r):
        return "worth building"
    return "caution" if mean(m) <= .9 * mean(r) and k / n >= .5 else "skip"


# ---------- 2. the frozen score ----------
MAIN, IND = {}, {}
for co, own in NAMES.items():
    MAIN[co], IND[co] = {}, {}
    for q in CNT[co]:
        g = BOOK[co, q][1]
        MAIN[co][q] = REP[co][qn(q, -4)] * days(g, *lim(q), own) / days(g, *lim(qn(q, -4)), own)
        IND[co][q] = REP[co][qn(q, -4)] * days(g, *lim(q)) / days(g, *lim(qn(q, -4)))
S = {(r["company"], r["quarter"]): r for r in csv.DictReader(open(H / "scores.csv", encoding="utf8"))}
print("\n2. The frozen rule rebuilt")
for co in NAMES:
    A = REP[co]
    print("  ", co, f"our miss {100 * mean(miss(MAIN[co][q], A[q]) for q in CNT[co]):.2f}%; biggest gap to the tester's forecast",
          f"{max(abs(MAIN[co][q] / float(S[co, q]['MAIN']) - 1) for q in CNT[co]) * 100:.2f}%, to its industry forecast",
          f"{max(abs(IND[co][q] / float(S[co, q]['I1']) - 1) for q in CNT[co]) * 100:.2f}%")
    show("I1 year ago x growth in all Alberta rig-days", IND[co], co)

# ---------- 3. rivals ----------
CO = "Western"


def rivals(co):
    A, R = REP[co], collections.OrderedDict()

    def add(k, fn):
        d = {}
        for q in CNT[co]:
            try:
                d[q] = fn(q)
            except (KeyError, ZeroDivisionError):
                d[q] = n3(q)
        R[k] = d
    a = lambda q, k: A[qn(q, k)]
    n3 = lambda q: a(q, -4) * a(q, -1) / a(q, -5)
    avg = lambda q, n, s=1: mean(a(q, -k) for k in range(s, s + n))

    def I(q, k, of):                             # Alberta rig-days in quarter q+k, as known before the results of q
        g = BOOK[co, q][of]
        return days(g, *lim(qn(q, k)))
    gi = lambda q: I(q, 0, 1) / I(q, -4, 1)
    ttm = lambda q, n: a(q, -4) * avg(q, n) / avg(q, n, 5)
    n8 = lambda q: a(q, -4) * RUN[co, q] / RUN[co, qn(q, -4)]
    add("no industry | last quarter", lambda q: a(q, -1))
    add("no industry | year ago", lambda q: a(q, -4))
    add("no industry | average of last 3 quarters", lambda q: avg(q, 3))
    add("no industry | average of last 4 quarters", lambda q: avg(q, 4))
    add("no industry | average of last 6 quarters", lambda q: avg(q, 6))
    add("no industry | average of 3 x usual season", lambda q: avg(q, 3) * a(q, -4) / avg(q, 3, 5))
    add("no industry | average of 4 x usual season", lambda q: ttm(q, 4))
    add("no industry | average of 2 x usual season", lambda q: ttm(q, 2))
    add("no industry | average of 4 x season of two years",
        lambda q: avg(q, 4) * mean([a(q, -4) / avg(q, 4, 4), a(q, -8) / avg(q, 4, 5)]))
    add("no industry | rigs-running line", n8)
    add("no industry | half rigs line, half year ago x growth (N10)", lambda q: (n8(q) + n3(q)) / 2)
    add("no industry | half rigs line, half average of 4 x season", lambda q: (n8(q) + ttm(q, 4)) / 2)
    add("no industry | rigs line, year ago, growth: average", lambda q: (n8(q) + n3(q) + a(q, -4)) / 3)
    add("no industry | average of 4 x (rigs line / its last 4)",
        lambda q: avg(q, 4) * RUN[co, q] / mean(RUN[co, qn(q, -k)] for k in range(1, 5)))
    add("industry | I1", lambda q: a(q, -4) * gi(q))
    add("industry | I1 with the contractor's own rigs taken out",
        lambda q: a(q, -4) * days(BOOK[co, q][1], *lim(q), minus=NAMES[co]) / days(BOOK[co, q][1], *lim(qn(q, -4)), minus=NAMES[co]))
    add("industry | I8 last quarter's share carried on", lambda q: a(q, -1) * I(q, 0, 0) / I(q, -1, 0))
    add("industry | I6 I1 x last quarter's gap to the industry", lambda q: a(q, -4) * gi(q) * (a(q, -1) / a(q, -5)) / (I(q, -1, 0) / I(q, -5, 0)))
    add("industry | I1 x half of last quarter's gap", lambda q: a(q, -4) * gi(q) * ((a(q, -1) / a(q, -5)) / (I(q, -1, 0) / I(q, -5, 0))) ** .5)
    add("industry | share: half a year ago, half last quarter", lambda q: (a(q, -4) * gi(q) + a(q, -1) * I(q, 0, 0) / I(q, -1, 0)) / 2)
    add("industry | I8 as the tester coded it (2018Q1 set to N3)", lambda q: n3(q) if q == "2018Q1" else a(q, -1) * I(q, 0, 0) / I(q, -1, 0))
    add("industry | share over last 2 quarters", lambda q: avg(q, 2) * I(q, 0, 0) / mean(I(q, -k, 0) for k in (1, 2)))
    add("industry | share over last 3 quarters", lambda q: avg(q, 3) * I(q, 0, 0) / mean(I(q, -k, 0) for k in (1, 2, 3)))
    add("industry | share over last 4 quarters", lambda q: avg(q, 4) * I(q, 0, 0) / mean(I(q, -k, 0) for k in (1, 2, 3, 4)))
    add("industry | average of last 3 x Alberta's growth", lambda q: avg(q, 3) * gi(q))
    add("industry | average of last 4 x Alberta's growth", lambda q: avg(q, 4) * gi(q))
    add("industry | average of last 6 x Alberta's growth", lambda q: avg(q, 6) * gi(q))
    add("industry | half I1, half average of 4 x season", lambda q: (a(q, -4) * gi(q) + ttm(q, 4)) / 2)
    add("industry | half I1, half year ago x growth", lambda q: (a(q, -4) * gi(q) + n3(q)) / 2)
    add("industry | half I1, half rigs line", lambda q: (a(q, -4) * gi(q) + n8(q)) / 2)
    add("industry | I1, I8 and rigs line: average", lambda q: (a(q, -4) * gi(q) + a(q, -1) * I(q, 0, 0) / I(q, -1, 0) + n8(q)) / 3)
    add("industry | I8 and rigs line: half each", lambda q: (a(q, -1) * I(q, 0, 0) / I(q, -1, 0) + n8(q)) / 2)
    add("industry | I1, I8, rigs line, growth: average",
        lambda q: (a(q, -4) * gi(q) + a(q, -1) * I(q, 0, 0) / I(q, -1, 0) + n8(q) + n3(q)) / 4)
    return R


print("\n3. Rivals for Western: their miss, how often we won, the word (new ones made after the score)")
RV = rivals("Western")
for k, F in RV.items():
    show(k, F, "Western")
top = sorted(itertools.combinations(RV, 2), key=lambda p: mean(miss((RV[p[0]][q] + RV[p[1]][q]) / 2, REP[CO][q]) for q in QS))[:4]
print("   hindsight, best of all averages of two:")
for p in top:
    show(" + ".join(x.split("| ")[1][:28] for x in p), {q: (RV[p[0]][q] + RV[p[1]][q]) / 2 for q in QS}, CO)

exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"data","typed_review_1.txt"),encoding="utf-8").read())  # typed figures, kept on our computer
A = REP[CO]
tr = {q: A[qn(q, -4)] * (1 + TRUE[q]) for q in QS}
print("   true western Canadian change in industry days (tester's list, printed on or after results day):")
show("true industry change", tr, CO)
a = lambda q, k: A[qn(q, k)]
gap = lambda q: (a(q, -1) / a(q, -5)) / (1 + TRUE[qn(q, -1)]) if qn(q, -1) in TRUE else 1
show("true change x last quarter's gap", {q: tr[q] * gap(q) for q in QS}, CO)
show("half true change, half the same x last quarter's gap", {q: tr[q] * (1 + gap(q)) / 2 for q in QS}, CO)
show("half true change, half rigs line", {q: (tr[q] + RV["no industry | rigs-running line"][q]) / 2 for q in QS}, CO)
print("   quarter: our miss, I1's miss, true change's miss, Alberta's growth on the list, true growth")
for q in QS:
    print("     ", q, f"{100 * (MAIN[CO][q] / A[q] - 1):+6.1f} {100 * (IND[CO][q] / A[q] - 1):+6.1f} {100 * (tr[q] / A[q] - 1):+6.1f}",
          f"   {100 * (IND[CO][q] / a(q, -4) - 1):+5.0f} {100 * TRUE[q]:+5.0f}", "" if miss(MAIN[CO][q], A[q]) < miss(tr[q], A[q]) else "lost to true change")

# ---------- 4. steps of the signal ----------
print("\n4. The cap, and the first quarter of 2018")
for cap in (10, 15, 20, 21, 25, 30, 35, 40, 45, 60, 90):
    M, R = {}, {}
    for q in QS:
        g = BOOK[CO, q][1]
        M[q] = a(q, -4) * days(g, *lim(q), NAMES[CO], cap) / days(g, *lim(qn(q, -4)), NAMES[CO], cap)
        R[q] = a(q, -4) * days(g, *lim(q), cap=cap) / days(g, *lim(qn(q, -4)), cap=cap)
    m, r1, r2 = ([miss(F[q], A[q]) for q in QS] for F in (M, IND[CO], R))
    w1, w2 = [x < y for x, y in zip(m, r1)], [x < y for x, y in zip(m, r2)]
    print(f"   cap {cap:2}: our miss {100 * mean(m):4.1f}%; against I1 (30 days) won {sum(w1)}, {grade(w1, m, r1)}; against I1 with the same cap {100 * mean(r2):4.1f}%, won {sum(w2)}, {grade(w2, m, r2)}")
g0 = BOOK[CO, "2018Q1"][0]
x = {**MAIN[CO], "2018Q1": a("2018Q1", -4) * days(g0, *lim("2018Q1"), NAMES[CO]) / days(g0, *lim("2017Q1"), NAMES[CO])}
r = {**IND[CO], "2018Q1": a("2018Q1", -4) * days(g0, *lim("2018Q1")) / days(g0, *lim("2017Q1"))}
print(f"   scorer before the fix, 2018Q1: ours {100 * (x['2018Q1'] / A['2018Q1'] - 1):+.1f}%, industry {100 * (r['2018Q1'] / A['2018Q1'] - 1):+.1f}%")
show("whole score before the fix, against I1", r, CO, main=x)
i8 = RV["industry | I8 last quarter's share carried on"]
print("   I8 quarter by quarter:", {q: f"{100 * (i8[q] / A[q] - 1):+.1f}" for q in QS})
for cap in (15, 20, 25, 30, 40, 45):
    M = {q: a(q, -4) * days(BOOK[CO, q][1], *lim(q), NAMES[CO], cap) / days(BOOK[CO, q][1], *lim(qn(q, -4)), NAMES[CO], cap) for q in QS}
    show(f"cap {cap} against I8", i8, CO, main=M)

# ---------- 5. timing ----------
print("\n5. When the monthly bundles were saved (dates inside the yearly files) and what was in them before each result")
STR, IS = {}, {}
for q in QS:
    fc = REL[CO][q] - T(1)
    s, e = lim(q)
    ms = [(s.year, s.month + i) for i in range(3)]
    ok = [i for i in range(3) if any(BUNDLE.get(m, dt.date(2999, 1, 1)) <= fc for m in ms[i:] )]
    n = max(ok) + 1 if ok else 0
    lead = (REL[CO][q] - BUNDLE[ms[2]]).days
    line = f"   {q} result {REL[CO][q]}  last month's bundle saved {BUNDLE[ms[2]]} ({lead:+} days) months in hand {n}"
    if n:
        def upto(z):
            s0, e0 = lim(z)
            return s0, dt.date(s0.year + (s0.month + n > 12), (s0.month + n - 1) % 12 + 1, 1)
        g = rigs(lambda run, bs: run < upto(q)[1] + T(1), 2018 if q == "2018Q1" else None) if n < 3 else BOOK[CO, q][1]
        STR[q] = a(q, -4) * days(g, *upto(q), NAMES[CO]) / days(g, *upto(qn(q, -4)), NAMES[CO])
        IS[q] = a(q, -4) * days(g, *upto(q)) / days(g, *upto(qn(q, -4)))
        line += f"  ours {100 * (STR[q] / A[q] - 1):+.1f}%  industry {100 * (IS[q] / A[q] - 1):+.1f}%"
    print(line)
print(f"   ours from bundles only: miss {100 * mean(miss(STR[q], A[q]) for q in STR):.1f}%")
show("bundles only: against I8 with all daily lists", i8, CO, list(STR), STR)
show("bundles only: industry the same way", IS, CO, list(STR), STR)
show("bundles only: industry with all daily lists", IND[CO], CO, list(STR), STR)
full = [q for q in QS if BUNDLE[(int(q[:4]), 3 * int(q[5]))] <= REL[CO][q] - T(1)]
show(f"only the {len(full)} quarters whose last bundle was out", IND[CO], CO, full)
per = collections.Counter()
for ym, nm, fs, bs, t in files:
    m = re.search(r"Run Date:\s*(\d\d \w{3} \d{4})", t)
    if m:
        per[ym[0], "same or next day" if 0 <= (fs - pd(m.group(1))).days <= 1 else "later"] += 1
print("   day each daily file was saved, against its printed run date:", dict(sorted(per.items())))
print("   run dates missing per counted year:", {y: sum(1 for i in range((dt.date(y + 1, 1, 1) if y < 2026 else dt.date(2026, 11, 1)).toordinal() - dt.date(y, 1, 1).toordinal())
      if dt.date(y, 1, 1) + T(i) not in set().union(*runs.values())) for y in (2017, 2018, 2019, 2022, 2023, 2024, 2025, 2026)})

# ---------- 6. how firm ----------
print("\n6. Western against I1: flips, one quarter out, parts")
print("   2025Q3:", *(f"{100 * (F['2025Q3'] / A['2025Q3'] - 1):+.2f}%" for F in (MAIN[CO], IND[CO])), "(ours, I1)")
for tag, F in (("I1", IND[CO]), ("I8", RV["industry | I8 last quarter's share carried on"]), ("half I1, half I8", RV["industry | share: half a year ago, half last quarter"])):
    m, r = [miss(MAIN[CO][q], A[q]) for q in QS], [miss(F[q], A[q]) for q in QS]
    w = [x < y for x, y in zip(m, r)]
    print("  ", tag, "flips 0,1,2:", [grade(w, m, r, k) for k in (0, 1, 2)],
          "| words with one quarter out:", collections.Counter(grade(w[:i] + w[i + 1:], m[:i] + m[i + 1:], r[:i] + r[i + 1:]) for i in range(19)))
    one = [q for i, q in enumerate(QS) if grade(w[:i] + w[i + 1:], m[:i] + m[i + 1:], r[:i] + r[i + 1:], 1) != "worth building"]
    print("      one quarter out and one win flipped, not worth building in", len(one))
    print("      closest wins (points):", sorted((round(100 * (y - x), 1), q) for x, y, q in zip(m, r, QS) if x < y)[:5])
for tag, qs in (("2018-19", QS[:8]), ("2024-26", QS[8:]), ("without 2025Q4", [q for q in QS if q != "2025Q4"]),
                ("without 2024-25, 2026Q1, 2026Q3 (seen by the checker)", QS[:8] + ["2026Q2"]),
                ("second quarters", [q for q in QS if q[5] == "2"]), ("other quarters", [q for q in QS if q[5] != "2"])):
    print("  ", tag, f"our miss {100 * mean(miss(MAIN[CO][q], A[q]) for q in qs):.1f}%")
    show("   I1", IND[CO], CO, qs)

# ---------- 7. rigs ----------
print("\n7. Horizon rigs on the list, and days per rig (2025Q2 is the big miss)")
for q in ("2024Q2", "2025Q2", "2026Q2", "2025Q3"):
    g = {k: v for k, v in BOOK[CO, "2026Q3"][0].items() if k[0] in NAMES[CO]}
    d = {k[1]: days({k: v}, *lim(q)) for k, v in g.items()}
    print("  ", q, "rigs", sum(v > 0 for v in d.values()), "days", sum(d.values()), "reported", REP[CO][q])
for y in (2017, 2018, 2019, 2022, 2023, 2024, 2025, 2026):
    print("  ", y, "different Horizon rig numbers:", len({r for run, _, c, r, act in ROW if "orizon" in c and act.year == y}), end=";")

print()
for q in ("2024Q2", "2025Q2"):
    s, e = lim(q)
    n = [1 for _, _, c, _, act in ROW if c in NAMES[CO] and s <= act < e]
    print("  ", q, "Horizon notices", len(n))

# ---------- 8. Ensign and Total ----------
print("\n8. Ensign and Total: the harder rivals")
for co in ("Ensign", "Total"):
    print("  ", co)
    R = rivals(co)
    AA = REP[co]
    R["average of the same quarter in the last two years"] = {q: (AA[qn(q, -4)] + AA.get(qn(q, -8), AA[qn(q, -4)])) / 2 for q in CNT[co]}
    for k in sorted(R, key=lambda k: mean(miss(R[k][q], AA[q]) for q in CNT[co]))[:6]:
        show(k, R[k], co)

# ---------- 9. I8 without the quarter seen before ----------
print("\n9. Against I8, without 2025Q4")
show("I8", RV["industry | I8 last quarter's share carried on"], CO, [q for q in QS if q != "2025Q4"])

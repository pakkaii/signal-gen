"""Independent rebuild, written from frozen_choices.json and frozen_amendment.json; nothing is imported from score.py.
Reads the local tables in data/ and, for one correction, saved news pages. Prints averages, wins and words only, never a quarter's figure."""
import csv, datetime as dt, html, itertools, json, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
FC = json.load(open(H / "frozen_choices.json", encoding="utf-8")); Q = FC["gate"]["counted_expected"]
rows = lambda n: list(csv.DictReader(open(D / n, encoding="utf-8")))
idx = lambda q: int(q[:4]) * 4 + int(q[5]) - 1
name = lambda i: f"{i // 4}Q{i % 4 + 1}"
avg = lambda x: sum(x) / len(x)
d8 = dt.date.fromisoformat
REV = {idx(r["q"]): (float(r["rev"]), d8(r["first_print"])) for r in rows("revenue.csv")}
TON = {r["q"]: dict(day=d8(r["notice"]), ratio=float(r["t"]) / float(r["t_prev"]), t=float(r["t"])) for r in rows("tonnes.csv")}
TAR = [(int(r["year"]), float(r["target"]), d8(r["printed"])) for r in rows("target.csv")]
PR = {idx(r["q"]): r for r in rows("prices_q.csv")}
SEEN = {"2018Q1", "2018Q2", "2025Q2", "2025Q3", "2026Q2", "2026Q3"}


def rivals(q, rev):
    i, day = idx(q), TON[q]["day"]
    known = {k: v for k, (v, p) in rev.items() if p <= day and k < i}
    last = known[i - 1]; L = (last, [i - 1])
    def mean_of(ks):
        ks = [k for k in ks if k in known]
        return (avg([known[k] for k in ks]), ks) if len(ks) > 1 else L
    ya = (known[i - 4], [i - 4]) if i - 4 in known else L
    grow = (known[i - 4] * last / known[i - 5], [i - 1]) if i - 4 in known and i - 5 in known else L
    AV = {f"average of last {n}": mean_of(range(i - n, i)) for n in (2, 3, 4, 6, 8)}
    base = {"last quarter": L, "year ago": ya, "year ago x growth": grow, "last quarter x last year's step": grow,
            "same quarter, two years": mean_of([i - 4, i - 8]) if i - 8 in known else ya,
            "same quarter, three years": mean_of([i - 4, i - 8, i - 12]) if i - 8 in known else ya, **AV}
    yr, n = int(q[:4]), int(q[5])
    goal = [t for y, t, p in TAR if y == yr and p <= day]
    this = [known.get(yr * 4 + k) for k in range(n - 1)]; before = [known.get((yr - 1) * 4 + k) for k in range(4)]
    base["guidance A"] = ((goal[-1] - sum(this)) / (5 - n), None) if goal and None not in this else L
    base["guidance B"] = (goal[-1] * before[n - 1] / sum(before), None) if goal and None not in before else L
    out = {}
    for tag, col, w in (("", None, 0), (" x steel", "steel", 1), (" x half steel", "steel", .5), (" x iron ore", "iron", 1), (" x half iron ore", "iron", .5)):
        m = {}
        for k, (v, ks) in base.items():
            if col and ks:
                old = [float(PR[j][col]) for j in ks if j in PR and PR[j][col]]; new = PR[i][col + "_early"]
                if old and new: v *= 1 + w * (float(new) / avg(old) - 1)
            m[k] = v
        o = dict(m)
        pairs = [("year ago", a) for a in ["last quarter", *AV]] + [("last quarter", a) for a in AV] + [(g, a) for g in ("guidance A", "guidance B") for a in ["last quarter", "year ago", *AV]]
        for a, b in pairs: o[f"half {a}, half {b}"] = (m[a] + m[b]) / 2
        out |= {k + tag: v for k, v in o.items()}
    return out


def word(n, w, l8, me, hm):
    if n < 12: return "too few"
    if w >= .7 * n and l8 >= 5 and me < hm: return "worth building" if w - 1 >= .7 * n and l8 >= 6 else "caution (one flip)"
    return "caution" if me <= .9 * hm and w >= n / 2 else "skip"


def score(qs, rev=REV, ratio=None, drop=None, form=lambda x: x):
    """-> {measure: (our miss, hardest name, its miss, wins, last 8, word, list of rivals in order)}"""
    ratio = {**{q: TON[q]["ratio"] for q in TON}, **(ratio or {})}
    act = {q: rev[idx(q)][0] for q in qs}; us = {q: rev[idx(q) - 1][0] * form(ratio[q]) for q in qs}
    R = {q: rivals(q, rev) for q in qs}; names = [k for k in R[qs[0]] if not (drop and re.search(drop, k))]
    res = {}
    F = {k: {q: R[q][k] for q in qs} for k in names}
    for nm in ("average period", "period itself"):
        e = lambda f: [abs(f[q] - act[q]) / (act[q] if nm == "period itself" else avg(list(act.values()))) for q in qs]
        order = sorted(names, key=lambda k: avg(e(F[k]))); a = order[0]; b = next(k for k in order if k.split(" x ")[0] != a.split(" x ")[0])
        F[f"two hardest, {nm}"] = {q: (F[a][q] + F[b][q]) / 2 for q in qs}
    for nm in ("average period", "period itself"):
        e = lambda f: [abs(f[q] - act[q]) / (act[q] if nm == "period itself" else avg(list(act.values()))) for q in qs]
        m = e(us); T = {}
        for k in F:
            h = e(F[k]); w = [x < y for x, y in zip(m, h)]; T[k] = (avg(h), sum(w), sum(w[-8:]), word(len(qs), sum(w), sum(w[-8:]), avg(m), avg(h)))
        o = sorted(T, key=lambda k: T[k][0]); res[nm] = (avg(m), o[0], *T[o[0]], T, o)
    return res


def show(tag, r):
    print(tag)
    for nm, (me, k, hm, w, l8, wd, T, o) in r.items():
        print(f"  share of the {nm}: ours {me:.1%}, hardest '{k}' {hm:.1%} (ours is {me / hm:.2f} of it), won {w}, last 8: {l8} -> {wd}")


print("quarters:", len(Q), "| outside 2020 to 2023:", sum(not "2020" <= q < "2024" for q in Q))
gate = [(REV[idx(q)][1] - TON[q]["day"]).days for q in Q]
print("quarters with revenue at least 5 days after the notice:", sum(x >= 5 for x in gate), "| quarter before in print by the notice:", sum(REV[idx(q) - 1][1] <= TON[q]["day"] for q in Q))
r0 = score(Q); print("simple forecasts:", len(rivals(Q[0], REV)) + 1)
show("AS FROZEN", r0)
print("each measure's hardest, tried on the other measure too:")
for nm in r0:
    for mm in r0:
        k = r0[mm][1]; t = r0[nm][6][k]; print(f"  '{k}' on the {nm}: its miss {t[0]:.1%}, won {t[1]}, last 8: {t[2]} -> {t[3]}")
show("WITHOUT THE SIX QUARTERS SEEN ON BOTH SIDES", score([q for q in Q if q not in SEEN]))
show("RIVALS WITHOUT ANY FREE PRICE", score(Q, drop=r" x (half )?(steel|iron)"))
show("RIVALS WITHOUT THE HALF STEPS (full price or none)", score(Q, drop=r" x half (steel|iron)"))
for nm in r0:
    t = r0[nm][6]["last quarter"]; print(f"  last quarter repeated, {nm}: {t[0]:.1%}, ours won {t[1]} -> {t[3]}")

# The frozen order is: total in the notice, else the sum of the three months, else the difference of running totals.
W = H.parent / "idea_scout/notes/round13/files/43_work"
def page(p): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", open(p, encoding="utf-8", errors="replace").read())))
NUM = r"[^.]{0,90}?(\d{3}\.\d{3}) tấn"
mon = [re.search(r"Trong tháng 4 vừa qua, thép xây dựng" + NUM, page(D / "list65.html")), re.search(r"Tính riêng tháng 5/2019" + NUM, page(W / "hp_n5.html")), re.search(r"Riêng trong tháng 6/2019" + NUM, page(W / "hp_n13.html"))]
q2 = sum(float(m.group(1)) for m in mon)
fix = {"2019Q2": TON["2019Q2"]["ratio"] * q2 / TON["2019Q2"]["t"], "2019Q3": TON["2019Q3"]["ratio"] * TON["2019Q2"]["t"] / q2}
print("April to June 2019, sum of the three months against the tonnes used: less than 2% apart:", abs(q2 / TON["2019Q2"]["t"] - 1) < .02)
rf = score(Q, ratio=fix); show("PUT RIGHT: April to June 2019 as the sum of its three months (frozen order)", rf)

alt = {}
for a in rows("alt.csv"): alt.setdefault(a["check"], []).append(a)
words = {}; best = {}
opts = ["months"] + list(alt) + ["last quarter of 2019 from the year"]
for n in range(len(opts) + 1):
    for c in itertools.combinations(opts, n):
        ra, rv = dict(fix) if "months" in c else {}, dict(REV)
        for k in c:
            for a in alt.get(k, []):
                if a["field"] == "ratio": ra[a["q"]] = float(a["value"])
                else: rv[idx(a["q"])] = (float(a["value"]), rv[idx(a["q"])][1])
        if opts[-1] in c:      # the same page rounds the year up to the next 1,000 billion; the three earlier quarters taken off
            y = float(re.search(r"đạt gần (\d\d\.\d{3}) tỷ đồng doanh thu", page(D / "n_20200130_1130.html")).group(1).replace(".", ""))
            i = idx("2019Q4"); rv[i] = (y - sum(rv[i - k][0] for k in (1, 2, 3)), rv[i][1])
        r = score(Q, rv, ra)
        w = tuple(r[m][5] for m in r); words[w] = words.get(w, 0) + 1
        for m in r: best[m] = min(best.get(m, 9), r[m][0] / r[m][2])
print(f"every mix of {len(opts)} other readings of the inputs ({2 ** len(opts)} mixes), words (average period, period itself):", words)
print("  lowest share of the hardest's miss reached (0.90 is needed for caution):", {m: round(x, 2) for m, x in best.items()})
k = {m: [] for m in r0}
for q in Q:
    r = score([x for x in Q if x != q], ratio=fix)
    for m in r: k[m].append(r[m][5])
print("one quarter left out, inputs put right, count of words:", {m: {w: v.count(w) for w in set(v)} for m, v in k.items()})
show("TRIED AFTER THE SCORE, CANNOT RAISE THE WORD: half the tonnes change", score(Q, form=lambda x: 1 + .5 * (x - 1)))

# What if: the two quarters left out because nine months of 2016 were not found (October to December 2016, January to March 2017).
# Their tonnes are worked back from growth rates printed later in 2017, so this is no real test, only a check that the gap hides no pass.
num = lambda pat, p: float(re.search(pat, page(D / p)).group(1).replace(".", "").replace(",", "."))
T = {r["q"]: r for r in rows("tonnes.csv")}
q1, h1 = float(T["2017Q2"]["t_prev"]), float(T["2017Q2"]["t"]) + float(T["2017Q2"]["t_prev"]); m9 = h1 + float(T["2017Q3"]["t"])
y16 = num(r"Thép xây dựng đạt sản lượng (\d\.\d{3}\.\d{3}) tấn", "n_20170310_1704.html") / 1000
o9 = m9 / (1 + num(r"gần 1,6 triệu tấn, tăng hơn (\d\d)% so với cùng kỳ", "n_20171017_1150.html") / 100); oh = h1 / (1 + float(T["2017Q2"]["yoy"]))
TON["2016Q4"] = dict(day=d8("2017-01-04"), ratio=(y16 - o9) / (o9 - oh), t=0); TON["2017Q1"] = dict(day=d8("2017-04-10"), ratio=q1 / (y16 - o9), t=0)
early = dict(REV)
for q, day in (("2016Q1", "2016-07-26"), ("2016Q2", "2016-07-26"), ("2016Q3", "2016-10-11"), ("2016Q4", "2017-02-02")): early[idx(q)] = (REV[idx(q)][0], d8(day))
show("WHAT IF the two quarters around New Year 2017 had counted (tonnes from later prints)", score(["2016Q4", "2017Q1"] + Q, early, fix))

t = [TON[q]["ratio"] - 1 for q in Q]; v = [REV[idx(q)][0] / REV[idx(q) - 1][0] - 1 for q in Q]
c = sum((a - avg(t)) * (b - avg(v)) for a, b in zip(t, v)) / (sum((a - avg(t)) ** 2 for a in t) * sum((b - avg(v)) ** 2 for b in v)) ** .5
print(f"tonnes and revenue moved the same way in {sum(a * b > 0 for a, b in zip(t, v))} of {len(Q)}, correlation {c:.2f}")

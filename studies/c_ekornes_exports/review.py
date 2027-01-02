"""Independent review: own calculation from the local files, written from frozen_choices.json and the amendment. Prints totals only, nothing by period.
Local inputs (not tracked): data/prints.csv, data/ssb/*.json, data/eurofxref-hist.zip, data/texts, data/review_extra.csv, data/out_periods.csv (the tester's forecasts, for comparison)."""
import csv, datetime as dt, io, itertools, json, pathlib, re, statistics as st, sys, zipfile
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; D = H / "data"
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8"))); day = dt.date.fromisoformat; avg = st.fmean
Q = lambda t: int(t[:4]) * 4 + int(t[5]) - 1
name = lambda q: f"{q // 4}Q{q % 4 + 1}"
fl = lambda t: float(t) if t else None


# ---------- public tables, straight from the saved answers
def table(f):
    d = json.loads((D / "ssb" / f).read_text(encoding="utf-8")); dims = d["id"]; cats = []
    for i in dims:
        x = d["dimension"][i]["category"]["index"]; cats.append(sorted(x, key=x.get) if isinstance(x, dict) else x)
    return [(dict(zip(dims, c)), v) for c, v in zip(itertools.product(*cats), d["value"])]
def monthly(f, **want):
    o = {}
    for c, v in table(f):
        if all(c[k] == w for k, w in want.items()): m = c["Tid"]; k = int(m[:4]) * 12 + int(m[5:]) - 1; o[k] = o.get(k, 0) + (v or 0)
    return o
seat, pieces = monthly("seats.json", ContentsCode="Verdi"), monthly("seats.json", ContentsCode="Mengde2")
wood = {}
for c, v in table("seats.json"):
    if c["ContentsCode"] == "Verdi" and c["Varekoder"].startswith("940161"): m = c["Tid"]; k = int(m[:4]) * 12 + int(m[5:]) - 1; wood[k] = wood.get(k, 0) + (v or 0)
furn = monthly("sitc82.json"); other = {k: furn[k] * 1000 - seat[k] for k in furn}; main = monthly("mainland.json")
tf, tx, tm = monthly("turnover.json", Marked="00", PKoder="P120"), monthly("turnover.json", Marked="02", PKoder="P120"), monthly("turnover.json", Marked="00", PKoder="P105"); pf = monthly("production.json")
raw = {}
with zipfile.ZipFile(D / "eurofxref-hist.zip") as z:
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
        if r["Date"] >= "2013":
            for c in ("EUR", "USD", "GBP", "JPY", "AUD"): raw.setdefault(c, {}).setdefault(int(r["Date"][:4]) * 12 + int(r["Date"][5:7]) - 1, []).append(float(r["NOK"]) / (1 if c == "EUR" else float(r[c])))
rate = {c: {k: avg(v) for k, v in x.items()} for c, x in raw.items()}
def easter(y):
    a, b, c = y % 19, y // 100, y % 100; h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30; l = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7; m = (a + 11 * h + 22 * l) // 451; n = h + l - 7 * m + 114
    return dt.date(y, n // 31, n % 31 + 1)
def workdays(y):
    e = easter(y); off = {e + dt.timedelta(x) for x in (-3, -2, 1, 39, 50)} | {dt.date(y, *x) for x in ((1, 1), (5, 1), (5, 17), (12, 25), (12, 26))}; o = {}
    for n in range(366):
        x = dt.date(y, 1, 1) + dt.timedelta(n)
        if x.year == y and x.weekday() < 5 and x not in off: o[y * 12 + x.month - 1] = o.get(y * 12 + x.month - 1, 0) + 1
    return o
work = {k: v for y in range(2013, 2027) for k, v in workdays(y).items()}

# ---------- company figures
first, again = {}, {}
for r in rows(D / "prints.csv"):
    if r["note"]: again.setdefault(Q(r["quarter"]), []).append((day(r["printed"]), float(r["stressless"])))
    else: first[Q(r["quarter"])] = {k: (v if k in ("quarter", "printed", "orders_printed") else fl(v)) for k, v in r.items()}
out = {Q(r["quarter"]): day(r["results"]) for r in rows(H / "dates.csv")}; extra = {Q(r["quarter"]): float(r["add_to_reserve"]) for r in rows(D / "review_extra.csv")}
CONTRACT = Q("2018Q1")
AS_CODED = True        # "last quarter x season": True = as the tester's code works it out, False = the usual season (same step a year earlier)


def base_set(X, real, q, L):
    """the twelve plain bases on any series X"""
    old = sorted(X); A = {"last": X[L], **{f"avg{n}": avg([X[g] for g in old[-n:]]) for n in (2, 3, 4, 6, 8)}}
    same = lambda *gs: avg([X[g] for g in gs if g in X and g in real] or [X[q - 4]])
    gr = [X[g] / X[g - 4] for g in range(L, L - 9, -1) if {g, g - 4} <= real and {g, g - 4} <= set(X)][:4] or [1.0]
    k = 4 if AS_CODED else 0; sea = [X[q - n] / X[L - n + k] for n in (4, 8) if q - n in X and L - n + k in X]
    B = {"year ago": X[q - 4], "same2": same(q - 4, q - 8), "same3": same(q - 4, q - 8, q - 12), "ya x latest growth": X[q - 4] * gr[0], "ya x growth4": X[q - 4] * avg(gr), "last x season": X[L] * (avg(sea) if sea else X[q - 4] / X[L])}
    return A, B
def mixed(A, B): return {**A, **B, **{f"half {a}, half {b}": (A[a] + B[b]) / 2 for a in A for b in B}}


def one(q, amend=True, merge=True):
    """all forecasts for quarter q on its forecast day, or None"""
    y, k = divmod(q, 4); d3 = dt.date(y + (k == 3), (k * 3 + 3) % 12 + 1, 16); D0, n = d3, 3
    if (out[q] - d3).days < 5: D0, n = dt.date(y, k * 3 + 3, 16), 2
    S = lambda T, g, n=n, back=0: sum(T[g * 3 + i - back] for i in range(n))
    X, real = {}, set()
    for g, r in first.items():
        if g < q and day(r["printed"]) <= D0:
            v = r["stressless"]
            if amend:
                for d, w in sorted(again.get(g, [])):
                    if d <= D0: v = w
            X[g] = v + (r["contract"] or 0 if merge and q >= CONTRACT > g else 0)
            if not r["standin"]: real.add(g)
    if q - 4 not in real or first[q]["standin"]: return None
    ya = first[q]["yearago"]; why = [] if n == 3 else ["two months"]
    if q in (Q("2026Q1"), Q("2026Q2")): why.append("no own report")
    if ya and abs(ya / X[q - 4] - 1) > .05: why.append("restated")
    L = max(real); R = {}; RI = {}; RC = {}; used = []
    for g, r in first.items():
        if g < q and r["reserve"] and r["orders_printed"] and day(r["orders_printed"]) <= D0: R[g], RI[g] = r["reserve"], r["intake"]; RC[g] = r["reserve"] + extra.get(g, 0)
    N = max(g for g in R if g - 4 in R); lag = q - 1 - N; used = [day(first[g]["orders_printed"]) for g in (N, N - 4)]
    P = {}
    def put(mover, A, B, mix=True):
        for b, v in (mixed(A, B) if mix else {**A, **B}).items(): P[(b, mover)] = v
    val = lambda f, g: (first[g][f] or 0) if g in X else 0
    has = lambda f, g: first[g][f] is not None or not amend
    cd = {g: val("deferred", g) - val("deferred", g - 1) if has("deferred", g) else 0 for g in X}; now = val("hedge_loss", L) if q <= CONTRACT else 0; ch = {g: val("hedge_loss", g) - now if has("hedge_loss", g) or g > CONTRACT else 0 for g in X}
    put("none", *base_set(X, real, q, L))
    for t, c in (("deferred", cd), ("hedge", ch), ("both", {g: cd[g] + ch[g] for g in X})): put(t, *base_set({g: X[g] + c[g] for g in X}, real, q, L))
    def moved(f):
        M = {g: f(g) for g in [*X, q]}; M = {g: v for g, v in M.items() if v is not None}; x = {g: v for g, v in X.items() if g in M}; r2 = real & set(x); m = {g: M[g] for g in x}
        return [{b: v * M[q] / w[b] for b, v in u.items()} for u, w in zip(base_set(x, r2, q, L), base_set(m, r2, q, L))], base_set(x, r2, q, L)
    def add(mover, f, mix, half):
        F, U = moved(f); put(mover, *F, mix=mix)
        if half: put("half " + mover, *[{b: (u[b] + v[b]) / 2 for b in u} for u, v in zip(U, F)], mix=mix)
    add("order book", lambda g: R.get(g - 1 - lag), True, True); add("order intake", lambda g: RI.get(g - 1 - lag), False, True); add("order book + intake", lambda g: R[g - 1 - lag] + RI[g - 1 - lag] if g - 1 - lag in R else None, False, True)
    fx = lambda c, g: avg([rate[c][g * 3 + i] for i in range(n)])
    add("EUR", lambda g: fx("EUR", g), False, False); add("USD", lambda g: fx("USD", g), False, False)
    add("basket", lambda g: fx("EUR", g) ** .5 * fx("USD", g) ** .3 * fx("GBP", g) ** .1 * fx("JPY", g) ** .05 * fx("AUD", g) ** .05, True, True)
    for t, T in (("furniture turnover", tf), ("furniture export turnover", tx), ("furniture production", pf), ("manufacturing turnover", tm)): add(t, lambda g: S(T, g, n - 1), False, False)
    add("other furniture exports", lambda g: S(other, g), False, False); add("mainland exports", lambda g: S(main, g), False, False); add("seats quarter before", lambda g: S(seat, g - 1, 3), False, False)
    # extra simple forecasts of the review
    E = {}; A, B = base_set(X, real, q, L); mx = mixed(A, B); g1 = R[N] / R[N - 4]; g3 = R[N] / R[N - 1] if N - 1 in R else 1; gc = R[N] + (0) ; gc = gc / RC[N - 4]
    F, _ = moved(lambda g: S(work, g)); E.update({("1 working days", b): v for b, v in mixed(*F).items()})
    for b, v in mx.items(): E[("2 order book, plain reading", b)] = v * g1; E[("2 order book, plain reading, half", b)] = v * (1 + g1) / 2
    for b in ("last", "avg2"): E[("3 order book v three months before", b)] = A[b] * g3; E[("3 order book v three months before, half", b)] = A[b] * (1 + g3) / 2
    E[("4 order book made comparable", "year ago")] = B["year ago"] * gc; E[("4 order book made comparable, half", "year ago")] = B["year ago"] * (1 + gc) / 2
    FC, UC = moved(lambda g: RC.get(g - 1 - lag) if g != q else R[N])
    for b in ("half avg2, half ya x latest growth", "half avg2, half last x season"): E[("4 order book made comparable, half", b)] = (mixed(*UC)[b] + mixed(*FC)[b]) / 2
    dk = next((X[g] - X[g - 4] for g in range(L, L - 9, -1) if {g, g - 4} <= real), 0); E[("5 year ago plus change in kroner", "")] = X[q - 4] + dk
    md = st.median([X[g] for g in sorted(X)[-4:]]); E[("6 middle of last four", "")] = md; E[("6 middle of last four, half year ago", "")] = (md + X[q - 4]) / 2
    E[("7 no picking: average of all", "")] = avg(P.values()); E[("7 no picking: middle of all", "")] = st.median(P.values())
    G = lambda f: f(q) / f(q - 4); ours = X[q - 4] * G(lambda g: S(seat, g)); l4 = [g for g in sorted(X) if g <= L][-4:]; e = lambda g: S(seat, g); b5 = X[L] * e(q) / e(L); two = q - 8 in real
    forms = {"OURS": ours, "B1 window one month earlier": X[q - 4] * G(lambda g: S(seat, g, back=1)), "B2 half a month earlier": X[q - 4] * G(lambda g: S(seat, g) + S(seat, g, back=1)), "B3 half the growth": (X[q - 4] + ours) / 2, "B4 first two months": X[q - 4] * G(lambda g: S(seat, g, 2)),
             "B5 last quarter x exports": b5, "B6 half OURS, half B5": (ours + b5) / 2, "B7 ratio of last four": avg([X[g] for g in l4]) / avg([e(g) for g in l4]) * e(q), "B8 number of seats": X[q - 4] * G(lambda g: S(pieces, g)), "B9 wooden frames only": X[q - 4] * G(lambda g: S(wood, g)),
             "B10 half OURS, half year ago x half order book": (ours + X[q - 4] * (1 + g1) / 2) / 2, "B11 corrected for deferred goods": (X[q - 4] + cd[q - 4]) * G(e), "B12 two years' same quarter": (X[q - 4] + X[q - 8]) / (e(q - 4) + e(q - 8)) * e(q) if two else ours}
    return dict(q=q, act=first[q]["stressless"], lead=(out[q] - D0).days, D=D0, why=why, mid=2020 <= y <= 2023, P=P, E=E, F=forms, lag=lag, orders=used, ya=X[q - 4], gx=ours / X[q - 4] - 1, back2=X[q - 4] * G(lambda g: S(seat, g, back=2)))


miss = lambda f, C, m: avg([abs(f(r) - r["act"]) / (r["act"] if m == 0 else 1) for r in C]) / (1 if m == 0 else avg([r["act"] for r in C]))
def word(w, n, l8, a, b):
    if n < 12: return "too few"
    ok = lambda w, l: w / n >= .7 and l >= 5 and a < b
    return ("worth building" if ok(w - 1, l8 - 1) else "caution") if ok(w, l8) else "caution" if a <= .9 * b and w / n >= .5 else "skip"
def duel(f, g, C, m):
    w = [abs(f(r) - r["act"]) < abs(g(r) - r["act"]) for r in C]; a, b = miss(f, C, m), miss(g, C, m); return sum(w), len(w), sum(w[-8:]), 100 * a, 100 * b, word(sum(w), len(w), sum(w[-8:]), a, b)
show = lambda t: "%2d of %2d, last 8: %d, %5.2f%% v %5.2f%%  %s" % t
def hardest(C, pool, m, key="P"):
    rk = sorted(pool, key=lambda n: miss(lambda r: r[key][n], C, m)); a = rk[0]; b = next((n for n in rk if n[0] != a[0]), a); duo = lambda r: (r[key][a] + r[key][b]) / 2; solo = lambda r: r[key][a]
    return (duo, f"average of [{a[0]} | {a[1]}] and [{b[0]} | {b[1]}]") if miss(duo, C, m) < miss(solo, C, m) else (solo, f"{a[0]} | {a[1]}")
OURS = lambda r: r["F"]["OURS"]
def run(**k): return [r for q in range(Q("2016Q1"), Q("2026Q3") + 1) if q in first and q in out for r in [one(q, **k)] if r]

ALL = run(); C = [r for r in ALL if not r["why"] and not r["mid"]]; names = list(C[0]["P"])
print("== 1. Rebuild =="); print("quarters", len(ALL), "| counted", len(C), "| simple forecasts", len(names) + 1, "with the average of the two hardest | lead", min(r["lead"] for r in C), "to", max(r["lead"] for r in C), "days, middle", st.median(r["lead"] for r in C))
T = {r["quarter"]: r for r in rows(D / "out_periods.csv")}; col = {k.split()[0]: k for k in next(iter(T.values())) if k.split()[0] == "OURS" or re.match(r"B\d+ ", k)}
print("forecasts of ours and of the twelve other forms that differ from the tester's by more than 0.1:", sum(abs(float(T[name(r["q"])][col[f.split()[0]]]) - v) > .1 for r in ALL for f, v in r["F"].items()), "of", sum(len(r["F"]) for r in ALL))
hc = next(k for k in next(iter(T.values())) if k.startswith("hard")); h0 = hardest(C, names, 0)[0]; print("hardest guess: differing by more than 0.1:", sum(abs(float(T[name(r["q"])][hc]) - h0(r)) > .1 for r in ALL), "of", len(ALL))
pools = {"all": names, "without the half order book": [n for n in names if n[1] != "half order book"], "nothing from orders at all": [n for n in names if "order" not in n[1]], "past revenue only": [n for n in names if n[1] == "none"]}
for m in (0, 1):
    print(f"-- measure {m + 1}: share of the", ("quarter itself", "average quarter")[m])
    for t, p in pools.items(): h, tx_ = hardest(C, p, m); print(f"  {t:<30}", show(duel(OURS, h, C, m)), "|", tx_)
    for b in ("last", "year ago"): print(f"  {'single guess: ' + b:<30}", show(duel(OURS, lambda r: r["P"][(b, "none")], C, m)))

AS_CODED = False; C2 = [r for r in run() if not r["why"] and not r["mid"]]; print("-- with the usual season (see review.md, mistake 1)")
for m in (0, 1): h, t = hardest(C2, names, m); print(f"  measure {m + 1}:", show(duel(OURS, h, C2, m)), "|", t); h, t = hardest(C2, pools["nothing from orders at all"], m); print("     nothing from orders:", show(duel(OURS, h, C2, m)), "|", t)
AS_CODED = True

print("\n== 2. Was it in print? =="); print("counted quarters whose order book and its year-ago figure were both printed before the forecast day:", sum(max(r["orders"]) < r["D"] for r in C), "of", len(C), "| fewest days between", min((r["D"] - max(r["orders"])).days for r in C))
print("order book is that of the start of the quarter:", sum(r["lag"] == 0 for r in C), "of", len(C), "| older one used:", sum(r["lag"] > 0 for r in C)); print("forecasts later than the results:", sum(r["lead"] <= 0 for r in C))

print("\n== 3. Company figures against the reports =="); tx_ = {f.name: f.read_text(encoding="utf-8").replace("\u00a0", " ") for f in (D / "texts").glob("[QA]_20*.txt")} | {f.name: f.read_text(encoding="utf-8").replace("\u00a0", " ") for f in (D / "texts").glob("A_*.txt")}
def seen(v):
    k = f"{round(v * 1000):,}"; a = {f"{v:.1f}", f"{v:,.1f}", k.replace(",", " ")} | ({f"{v:.0f}"} if v == int(v) else set()); a |= {x.replace(",", " ").replace(".", ",") for x in a}; return any(re.search(r"(?<![\d.,])" + re.escape(x) + r"(?!\d)", t) for x in a for t in tx_.values())
tot = nf = 0
for g, r in first.items():
    for c in ("stressless", "contract", "yearago", "deferred", "hedge_loss", "reserve", "intake"):
        if r[c] is not None: tot += 1; nf += not seen(r[c])
print("typed figures found somewhere in the reports:", tot - nf, "of", tot, "(the rest are worked out from two printed figures)")

print("\n== 4. Counting =="); A0 = [r for r in run(amend=False) if not r["why"] and not r["mid"]]
for m in (0, 1): t = duel(OURS, hardest(A0, names, m)[0], A0, m); print(f"as first frozen, measure {m + 1}: {t[0]} of {t[1]} won, {t[5]}")
M0 = [r for r in run(merge=False) if not r["why"] and not r["mid"]]
print("Contract line not added (its move was printed after one forecast day):", duel(OURS, hardest(M0, names, 0)[0], M0, 0)[5], "|", duel(OURS, hardest(M0, names, 1)[0], M0, 1)[5])
for m in (0, 1):
    w, z = [], []
    for i in range(len(C)):
        K = C[:i] + C[i + 1:]; t = duel(OURS, hardest(K, names, m)[0], K, m); w.append(t[5]); z.append(duel(OURS, hardest(K, pools["nothing from orders at all"], m)[0], K, m)[5])
    print(f"leaving out each quarter in turn, hardest picked anew, measure {m + 1}:", {x: w.count(x) for x in set(w)}, "| nothing from orders:", {x: z.count(x) for x in set(z)})
M = [r for r in ALL if r["mid"]]
for t, p in pools.items(): print(f"2020 to 2023, not counted, {t}:", show(duel(OURS, hardest(C, p, 0)[0], M, 0)), "(hardest as picked on the counted quarters)")

print("\n== 5. Extra simple forecasts of this review ==")
fam = list(dict.fromkeys(n[0] for n in C[0]["E"]))
for m in (0, 1):
    print(f"-- measure {m + 1}")
    for f in fam: b = min((n for n in C[0]["E"] if n[0] == f), key=lambda n: miss(lambda r: r["E"][n], C, m)); print(f"  {f:<45}", show(duel(OURS, lambda r: r["E"][b], C, m)), "|", b[1])

print("\n== 6. Other forms with exports, fixed beforehand, against each pool ==")
for m in (0, 1):
    for t, p in pools.items():
        h = hardest(C, p, m)[0]; v = {f: duel(lambda r: r["F"][f], h, C, m) for f in C[0]["F"]}; b = min(v, key=lambda f: v[f][3]); print(f"measure {m + 1}, {t:<30} better than skip: {[f for f in v if v[f][5] != 'skip'] or 'none'} | smallest miss: {b} {show(v[b])}")

for m in (0, 1): print(f"measure {m + 1}, B10 v the same order-book rule without exports:", show(duel(lambda r: r["F"]["B10 half OURS, half year ago x half order book"], lambda r: r["P"][("year ago", "half order book")], C, m)))

print("\n== 7. Hindsight, hints only ==")
def line(r, pre):
    p = [x for x in ALL if x["q"] < r["q"] and out[x["q"]] <= r["D"] and "two months" not in x["why"]]
    if len(p) < 6: return None
    a, b = avg([x["gx"] for x in p]), avg([x["act"] / x["ya"] - 1 for x in p]); s = sum((x["gx"] - a) * (x["act"] / x["ya"] - 1 - b) for x in p) / sum((x["gx"] - a) ** 2 for x in p); return r["ya"] * (1 + b + s * (r["gx"] - a))
for m in (0, 1):
    h = hardest(C, names, m)[0]; print(f"-- measure {m + 1}"); print("  window two months earlier v hardest     ", show(duel(lambda r: r["back2"], h, C, m)))
    print("  half hardest, half OURS v hardest       ", show(duel(lambda r: (h(r) + OURS(r)) / 2, h, C, m))); print("  hardest x half export growth v hardest  ", show(duel(lambda r: h(r) * (1 + r["gx"] / 2), h, C, m)))
    K = [r for r in C if line(r, None)]; print("  line fitted to earlier quarters v hardest", show(duel(lambda r: line(r, None), h, K, m)))
    res = [[(r["act"] - h(r)) / r["act"], (OURS(r) - h(r)) / r["act"]] for r in C]; print("  best share of OURS in a blend with the hardest: %.0f%%" % (100 * sum(a * b for a, b in res) / sum(b * b for a, b in res)))

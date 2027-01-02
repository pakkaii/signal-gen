"""Independent review of c_investors_title, written from frozen_choices.json and not from score.py.
Run from the project root: python -I -X utf8 studies/c_investors_title/review.py > studies/c_investors_title/out_review.txt
Needs only files in data/ (data.sec.gov, Federal Reserve Board, home sales file). No home-sales number and no forecast
built on home sales is printed by period; no quarter after September 2026 is worked out."""
import csv, datetime as dt, json, math, pathlib, random, re, statistics as st
import numpy as np
H = pathlib.Path(__file__).resolve().parent; DD = H / "data"; day = dt.date.fromisoformat
Q = lambda y, n: 4 * y + n - 1
name = lambda q: f"{q // 4}Q{q % 4 + 1}"
avg = lambda v: sum(v) / len(v) if len(v) and all(x is not None for x in v) else None
mul = lambda *a: math.prod(a) if all(x is not None for x in a) else None

# ---------------------------------------------------------------- company files
def load(k):
    """reports in order of filing: [(filed, form, {line: {(kind, quarter): million}})]"""
    rep = {}
    for line, body in json.load(open(DD / f"facts_{k}.json", encoding="utf8"))["facts"]["us-gaap"].items():
        for x in body["units"].get("USD", []):
            if "start" not in x or x["form"][:4] not in ("10-K", "10-Q"): continue
            a, b = day(x["start"]), day(x["end"]); months = round((b - a).days / 30.44); mid = b - dt.timedelta(15)
            if months in (3, 9, 12) and mid.month % 3 == 0:
                q = Q(mid.year, mid.month // 3)
                if (months == 9 and q % 4 != 2) or (months == 12 and q % 4 != 3): continue
                rep.setdefault((x["filed"], x["accn"], x["form"]), {}).setdefault(line, {})[months, q] = x["val"] / 1e6
    return [(day(k[0]), k[2], v) for k, v in sorted(rep.items())]
def notices(k):
    o = set()
    for p in DD.glob(f"sub_{k}*.json"):
        j = json.load(open(p, encoding="utf8")); r = j.get("filings", {}).get("recent", j)
        o |= {(day(d), f, i) for f, d, i in zip(r["form"], r["filingDate"], r["items"])}
    return sorted(o)
R = {k: load(k) for k in ("itic", "stc", "faf")}; N = {k: notices(k) for k in R}
lastday = lambda q: dt.date(q // 4 + (q % 4 == 3), (3 * (q % 4) + 3) % 12 + 1, 1) - dt.timedelta(1)

prints = {}                                                # quarter -> [(filed, value)]
for i, (filed, form, v) in enumerate(R["itic"]):
    p = v.get("PremiumsWrittenNet", {})
    for (m, q), x in p.items():
        if m == 3: prints.setdefault(q, []).append((filed, x))
        if m == 12:
            nine = [w["PremiumsWrittenNet"][9, q - 1] for f, _, w in R["itic"] if f <= filed and (9, q - 1) in w.get("PremiumsWrittenNet", {})]
            if nine: prints.setdefault(q, []).append((filed, x - nine[-1]))
out = {q: min([v[0][0]] + [d for d, f, i in N["itic"] if f[:3] == "8-K" and "2.02" in i and lastday(q) < d < lastday(q) + dt.timedelta(100)]) for q, v in prints.items()}

GAIN = {"stc": ["OtherNonoperatingGainsLosses", "GainLossOnInvestments", "RealizedInvestmentGainsLosses"]}
INC = ["NetInvestmentIncome", "InvestmentIncomeNet"]
def part(k, lines, m, q, v):
    for l in lines:
        z = v.get(l, {})
        if (m, q) in z and (m, q - 4) in z: return z[m, q], z[m, q - 4]
    for l in lines:
        a, b = [[w[l][m, x] for _, _, w in R[k] if (m, x) in w.get(l, {})] for x in (q, q - 4)]
        if a and b: return a[0], b[-1]
def parts(k, m, q):
    for filed, form, v in R[k]:
        r = v.get("Revenues", {})
        if "/A" not in form and (m, q) in r and (m, q - 4) in r:
            g = GAIN.get(k) or (["GainLossOnInvestments", "RealizedInvestmentGainsLosses"] if filed.isoformat() > "2023-06-30" else ["RealizedInvestmentGainsLosses"])
            return filed, (r[m, q], r[m, q - 4]), part(k, g, m, q, v), part(k, INC, m, q, v)
riv = {}                                                   # (rival, quarter) -> (results day, now, a year ago)
for k in ("stc", "faf"):
    for q in range(Q(2010, 1), Q(2026, 3) + 1):
        a = parts(k, 12 if q % 4 == 3 else 3, q); b = parts(k, 9, q - 1) if q % 4 == 3 else None
        if not a or (q % 4 == 3 and not b): continue
        s = []
        for i in (0, 1):
            t = a[1][i] - (b[1][i] if b else 0)
            for j in (2, 3):
                if a[j] and (not b or b[j]): t -= a[j][i] - (b[j][i] if b else 0)
            s.append(t)
        d = [x for x, f, i in N[k] if f[:3] == "8-K" and "2.02" in i and 0 <= (a[0] - x).days <= 28]
        riv[k, q] = (max(d) if d else a[0], *s)
LEFT_OUT = {"stc": set(range(Q(2020, 3), Q(2022, 4) + 1)) | set(range(Q(2025, 4), Q(2026, 4) + 1)), "faf": set(range(Q(2020, 1), Q(2021, 1) + 1))}
lim05 = lambda x: min(2, max(.5, x))
def usable(q, limit): return [k for k in ("faf", "stc") if (k, q) in riv and riv[k, q][0] <= limit and q not in LEFT_OUT[k]]
yoy = lambda k, q: lim05(riv[k, q][1] / riv[k, q][2])

# ---------------------------------------------------------------- free numbers of the simple side
home = {}
for p in ("country", "states"):
    for r in csv.DictReader(open(DD / f"redfin_monthly_{p}.csv", encoding="utf8")):
        if r["IS SEASONALLY ADJUSTED"] == "false" and r["REGION NAME"] in ("National", "North Carolina", "Texas", "South Carolina", "Georgia"):
            y, m = map(int, r["PERIOD BEGIN"].split("-")[:2]); home.setdefault(r["REGION NAME"], {}).setdefault(Q(y, (m + 2) // 3), []).append(float(r["HOMES SOLD"]) * float(r["MEDIAN SALE PRICE NSA ($)"]))
home = {a: {q: sum(x) for q, x in v.items() if len(x) == 3} for a, v in home.items()}
rows = list(csv.reader(open(DD / "h15_treasury.csv", encoding="utf8"))); col = next(r for r in rows if "RIFLGFCY10_N.B" in r).index("RIFLGFCY10_N.B"); bond = {}
for r in rows:
    if re.match(r"\d{4}-\d\d-\d\d$", r[0]) and re.match(r"-?[\d.]+$", r[col].strip()): bond.setdefault(Q(int(r[0][:4]), (int(r[0][5:7]) + 2) // 3), []).append(float(r[col]))
bond = {q: avg(v) for q, v in bond.items()}
ratio = lambda a, q, k: home[a][q] / home[a][k] if q in home[a] and k in home[a] else None
def four(q, k):
    v = [mul(w, ratio(a, q, k)) for a, w in (("North Carolina", .5), ("Texas", .25), ("South Carolina", .125), ("Georgia", .125))]
    return sum(v) if None not in v else None
MOVE = {"": lambda q, k: 1, " ~homes": lambda q, k: ratio("National", q, k), " ~half homes": lambda q, k: None if ratio("National", q, k) is None else (1 + ratio("National", q, k)) / 2, " ~homes of 4 states": four,
        " ~bond 10": lambda q, k: math.exp(-.1 * (bond[q] - bond[k])), " ~bond 20": lambda q, k: math.exp(-.2 * (bond[q] - bond[k])), " ~homes and bond 10": lambda q, k: mul(ratio("National", q, k), math.exp(-.1 * (bond[q] - bond[k])))}

def own(X, q):
    l, y, y2, y3 = X(q - 1), X(q - 4), X(q - 8), X(q - 12); A = {n: avg([X(q - i) for i in range(1, n + 1)]) for n in (2, 3, 4, 6, 8)}
    two = avg([y, y2]); f = {"last": l, "year ago": y, "two years": two, "three years": avg([y, y2, y3]) or two, "half last half year ago": avg([l, y]), "half last half two years": avg([l, two])}
    for n, a in A.items(): f[f"last {n}"] = a; f[f"half year ago half last {n}"] = avg([y, a]); f[f"half two years half last {n}"] = avg([two, a])
    o = X(q - 5)
    if None not in (l, y, o):
        f["year ago x latest growth"] = y * l / o; f["year ago x half latest growth"] = y * (1 + l / o) / 2; f["half (year ago x latest growth) half last 4"] = avg([y * l / o, A[4]]); f["last x last year's step"] = l * y / o
        f["last x usual step"] = l * avg([X(q - i) / X(q - i - 1) for i in (4, 8, 12) if X(q - i) and X(q - i - 1)])
        b = avg([X(q - i) for i in (5, 6, 7, 8)]); c = avg([X(q - i) for i in (4, 5, 6, 7)])
        if b and A[4]: f["year ago x growth of last 4"] = y * A[4] / b; f["year ago x half growth of last 4"] = y * (1 + A[4] / b) / 2
        if c and A[4]: f["last 4 x usual season"] = A[4] * y / c
    return f
def fit(q, V, cols):
    """log growth on a year ago fitted on past quarters from 2013 on; needs 12"""
    T = []
    for j in range(Q(2013, 1), q + 1):
        x = [c(j) for c in cols]
        if None in x or V(j - 4) is None: continue
        if j == q: now = [1] + x
        elif V(j): T.append(([1] + x, math.log(V(j) / V(j - 4))))
    return V(q - 4) * math.exp(float(np.dot(np.linalg.lstsq(np.array([t[0] for t in T]), np.array([t[1] for t in T]), rcond=None)[0], now))) if len(T) >= 12 else None

def build(cut=5, restated=False):
    L = []
    for q in sorted(prints):
        if not Q(2013, 1) <= q <= Q(2026, 3): continue
        limit = out[q] - dt.timedelta(cut); use = usable(q, limit)
        if not use: continue
        def V(k, limit=limit):
            z = [x for d, x in sorted(prints.get(k, [])) if d <= limit or (restated and k // 4 == 2017)]
            return z[-1] if z else None
        g = avg([yoy(k, q) for k in use]); r = dict(q=q, use=use, y=prints[q][0][1], lead=min((out[q] - riv[k, q][0]).days for k in use), ours=V(q - 4) * g, g=g, ya=V(q - 4), l=V(q - 1))
        S = {}
        for t, m in MOVE.items(): S.update({n + t: v for n, v in own(lambda k: mul(V(k), m(q, k)) if k != q else None, q).items()})
        before = avg([yoy(k, q - 1) for k in usable(q - 1, limit)]); base = own(V, q)
        for n, v in base.items(): S[n + " x rivals' growth before"] = mul(v, before); S[n + " x half rivals' growth before"] = mul(v, None if before is None else (1 + before) / 2)
        hg = lambda j: None if ratio("National", j, j - 4) is None else math.log(ratio("National", j, j - 4)); bg = lambda j: bond[j] - bond[j - 4]
        lg = lambda j: math.log(V(j - 1) / V(j - 5)) if V(j - 1) and V(j - 5) else None
        S["fitted ~homes"] = fit(q, V, [hg, bg]) or mul(V(q - 4), ratio("National", q, q - 4)); S["fitted ~homes, own growth"] = fit(q, V, [hg, bg, lg]) or mul(V(q - 4), ratio("National", q, q - 4))
        z = [v for v in base.values() if v is not None]; S["average of all own"] = avg(z); S["middle of all own"] = st.median(z)
        r["S"] = S
        r["fit bond"] = {"fitted bond": fit(q, V, [bg]) or V(q - 4), "fitted bond, own growth": fit(q, V, [bg, lg]) or V(q - 4)}   # mine, in place of the two that need home sales
        # the side version and its seasonal rivals
        step = lambda k, j: riv[k, j][1] / riv[k, j - 1][1] if (k, j) in riv and (k, j - 1) in riv and j not in LEFT_OUT[k] and j - 1 not in LEFT_OUT[k] else None
        now = [x for k in use if (x := step(k, q))]; usual = {k: avg([x for i in (4, 8, 12) if (x := step(k, q - i))]) for k in ("faf", "stc")}
        ly = avg([x for k in ("faf", "stc") if (x := step(k, q - 4))]); us = avg([x for x in usual.values() if x]); ownu = base["last x usual step"] / r["l"] if base.get("last x usual step") else None
        r["side"] = r["l"] * lim05(avg(now)) if now else None
        rel = [step(k, q) / usual[k] for k in use if step(k, q) and usual[k]]
        r["season"] = {"last x rivals' usual step": mul(r["l"], us), "last x rivals' step of last year": mul(r["l"], ly), "last x half own, half rivals' usual step": mul(r["l"], avg([us, ownu]))}
        for n in ("last x rivals' usual step", "last x half own, half rivals' usual step"):
            for b in ("10", "20"): r["season"][f"{n} ~bond {b}"] = mul(r["season"][n], MOVE[f" ~bond {b}"](q, q - 1))
        r["relstep"] = mul(base.get("last x usual step"), avg(rel)) if rel else None; r["half"] = avg([r["side"], r["l"]]); r["sideS"] = {k: mul(r["l"], step(k, q)) for k in ("faf", "stc") if k in use}
        L.append(r)
    return L

# ---------------------------------------------------------------- scoring
def word(w, n, w8, o, h):
    if n < 12: return 0
    if w >= .7 * n and w8 >= 5 and o < h: return 3
    return 2 if o <= .9 * h and 2 * w >= n else 1
W = ["too few", "skip", "caution", "worth building"]
def versus(c, f, g, me, need=.9):
    use = [r for r in c if f(r) is not None and g(r) is not None]
    if not use or len(use) < need * len(c): return None
    m = avg([r["y"] for r in c]); e8 = {r["q"] for r in sorted(c, key=lambda r: r["q"])[-8:]}; den = lambda r: r["y"] if me == 0 else m
    a, b = [abs(f(r) - r["y"]) / den(r) for r in use], [abs(g(r) - r["y"]) / den(r) for r in use]; w = [x < y - 1e-12 for x, y in zip(a, b)]
    return avg(b), avg(a), sum(w), len(use), sum(x for x, r in zip(w, use) if r["q"] in e8)
def hardest(c, f, pick, extra=lambda r: {}, pair=True):
    """both measures: (rival's miss, ours, won, n, last 8, name); the average of the two hardest included"""
    o = []
    P = [{n: v for n, v in {**r["S"], **extra(r)}.items() if pick(n)} for r in c]; ix = {id(r): p for r, p in zip(c, P)}; names = sorted({n for p in P for n in p})
    for me in (0, 1):
        z = sorted((v + (n,) for n in names if (v := versus(c, f, lambda r: ix[id(r)].get(n), me))), key=lambda v: (v[0], v[-1]))
        best = [z[0]]; frozen = [v for v in z if any(v[-1] in r["S"] for r in c)]
        for l in ([z, frozen] if pair else []):             # also the pair of the frozen list alone, so that an added rival can never make the bar easier
            a, b = l[0][-1], l[1][-1]; v = versus(c, f, lambda r: avg([ix[id(r)].get(a), ix[id(r)].get(b)]), me)
            if v: best.append(v + (f"average of [{a}] and [{b}]",))
        o.append(min(best, key=lambda v: v[0]) + (len(z),))
    return o
def final(c, f, pick, extra=lambda r: {}, pair=True):
    w = []
    for v in hardest(c, f, pick, extra, pair):
        g, g1 = word(v[2], v[3], v[4], v[1], v[0]), word(v[2] - 1, v[3], v[4] - 1, v[1], v[0]); w.append(2 if g == 3 and g1 < 3 else g)
    return min(w)
def show(t, c, f, pick, extra=lambda r: {}, pair=True):
    print(f"\n{t}")
    for me, v in zip(("share of the quarter itself ", "share of the average quarter"), hardest(c, f, pick, extra, pair)): print(f"   {me}: {v[1]:.2%} v {v[0]:.2%}, closer in {v[2]} of {v[3]}, last 8: {v[4]} -> {W[word(v[2], v[3], v[4], v[1], v[0])]}   | hardest of {v[6]}: {v[5]}")
    print("   word:", W[final(c, f, pick, extra, pair)])
ALLF = lambda n: True; NOHOME = lambda n: "~home" not in n and "~half homes" not in n; OWNONLY = lambda n: "~" not in n and "rivals" not in n
OURS = lambda r: r["ours"]; SIDE = lambda r: r["side"]
full = build(); in23 = lambda q: 2020 <= q // 4 <= 2023; BUY = range(Q(2016, 4), Q(2017, 3) + 1)
K = [r for r in full if not in23(r["q"]) and r["q"] not in BUY]

print("1. REBUILD"); print(f"forecasts possible {len(full)}, counted {len(K)}, both rivals {sum(len(r['use']) == 2 for r in K)}, lead {min(r['lead'] for r in K)} to {max(r['lead'] for r in K)}, middle {st.median(r['lead'] for r in K)}")
pm = {r["quarter"]: r for r in csv.DictReader(open(H / "inputs_premiums.csv", encoding="utf8"))}; rv = {(r["rival"][0], r["quarter"]): r for r in csv.DictReader(open(H / "inputs_rivals.csv", encoding="utf8"))}
print("premiums that differ from the tester's list:", [name(q) for q in prints if abs(prints[q][0][1] - float(pm[name(q)]["net_premiums_written_first_filed_musd"])) > .0006], "| first day out that differs:", [(name(q), str(out[q]), pm[name(q)]["first_day_out"]) for q in prints if str(out[q]) != pm[name(q)]["first_day_out"]])
print("rivals' money or results day that differs:", [(k, name(q)) for (k, q), v in riv.items() if (x := rv.get(("S" if k == "stc" else "F", name(q)))) and (abs(v[1] - float(x["from_customers_musd"])) > .002 or abs(v[2] - float(x["from_customers_year_ago"])) > .002 or str(v[0]) != x["results_day"])], "of", len(riv))
first = {m[1]: float(m[2]) for m in re.finditer(r"^(\d{4}Q\d)[* ] \S+\s+\d+\s+[\d.]+\s+([\d.]+)", (H / "out_first.txt").read_text(encoding="utf8"), re.M)}
print("our forecasts that differ from out_first.txt by more than 0.006 million:", [name(r["q"]) for r in full if abs(first[name(r["q"])] - r["ours"]) > .006], "of", len(full))
show("Main formula, every simple forecast", K, OURS, ALLF)
show("2. Main formula, WITHOUT every forecast that uses Redfin", K, OURS, NOHOME)
show("   the same, with two fitted rules on the bond rate alone put in their place (mine)", K, OURS, NOHOME, lambda r: r["fit bond"])
show("   own past only", K, OURS, OWNONLY)
for t, p in (("with", ALLF), ("without", NOHOME)): print(f"\n   word when one quarter is left out, {t} Redfin:", {W[w]: n for w in range(4) if (n := [final([x for x in K if x is not r], OURS, p) for r in K].count(w))})
show("   without Redfin, up to 2019", [r for r in K if r["q"] < Q(2020, 1)], OURS, NOHOME); show("   without Redfin, 2020 to 2023 (not counted)", [r for r in full if in23(r["q"])], OURS, NOHOME)

print("\n\n3. SIDE VERSION: last quarter x the rivals' step since last quarter (fixed beforehand, cannot set the word)")
show("every simple forecast", K, SIDE, ALLF); show("WITHOUT Redfin", K, SIDE, NOHOME)
show("without Redfin, seasonal rivals of its own added (mine, later)", K, SIDE, NOHOME, lambda r: {**r["fit bond"], **r["season"]})
show("without Redfin, single forecasts only (the average of the two hardest left aside)", K, SIDE, NOHOME, pair=False); show("with Redfin, single forecasts only", K, SIDE, ALLF, pair=False)
show("own past only", K, SIDE, OWNONLY)
for t, p in (("with Redfin", ALLF), ("without Redfin", NOHOME)): print(f"\n   word when one quarter is left out, {t}:", {W[w]: n for w in range(4) if (n := [final([x for x in K if x is not r], SIDE, p) for r in K].count(w))})
for t, c in (("up to 2019", [r for r in K if r["q"] < Q(2020, 1)]), ("since 2024", [r for r in K if r["q"] >= Q(2024, 1)]), ("2020 to 2023", [r for r in full if in23(r["q"])]), ("last quarters of the year left out", [r for r in K if r["q"] % 4 < 3]), ("only quarters with both rivals", [r for r in K if len(r["use"]) == 2])): show("without Redfin, " + t, c, SIDE, NOHOME)
print("\n   Against single seasonal rivals (miss of the side version v theirs; closer in; last 8)")
for n in ["last", "last x usual step", "last x last year's step", "last x usual step ~bond 10", "last x usual step ~bond 20"] + sorted(K[0]["season"]):
    g = lambda r: {**r["S"], **r["season"]}.get(n); print(f"   {n:55s}", "  |  ".join(f"{v[1]:.2%} v {v[0]:.2%}, {v[2]} of {v[3]}, {v[4]} -> {W[word(v[2], v[3], v[4], v[1], v[0])]}" for me in (0, 1) if (v := versus(K, SIDE, g, me))))
print("\n   Neighbours of the side version (mine, later; misses on both measures)")
for n, f in (("as fixed", SIDE), ("half of the step", lambda r: r["half"]), ("own usual step x the rivals' step over their usual one", lambda r: r["relstep"]), ("First American alone, else the average", lambda r: r["sideS"].get("faf") or r["side"]), ("Stewart alone, else the average", lambda r: r["sideS"].get("stc") or r["side"])):
    print(f"   {n:55s}", "  ".join(f"{versus(K, f, lambda r: r['ya'], me)[1]:.2%}" for me in (0, 1)), "| word without Redfin:", W[final(K, f, NOHOME)])
print("\n   Is the lead over the hardest simple forecast more than luck? (share of the quarter itself; the hardest is a single named one or the average of two)")
for t, p in (("with Redfin", ALLF), ("without Redfin", NOHOME)):
    nm = hardest(K, SIDE, p)[0][5]; two = re.findall(r"\[(.*?)\]", nm) or [nm]; d = [abs(avg([r["S"][x] for x in two]) / r["y"] - 1) - abs(r["side"] / r["y"] - 1) for r in K if all(r["S"].get(x) is not None for x in two)]
    rnd = random.Random(1); B = [avg(rnd.choices(d, k=len(d))) for _ in range(20000)]; print(f"   {t}: lead {avg(d):.2%} points, t {avg(d) / (st.stdev(d) / len(d) ** .5):.1f}, 90% range {sorted(B)[1000]:+.1%} to {sorted(B)[19000]:+.1%}, zero or less in {sum(x <= 0 for x in B) / len(B):.0%} of redraws")
print("   misses of the side version by quarter (company figures only):", ", ".join(f"{name(r['q'])} {r['side'] / r['y'] - 1:+.1%}" for r in K))

print("\n\n4. TAGS, LAST QUARTERS AND DAYS")
bad = []
for filed, form, v in R["itic"]:
    p, t = v.get("PremiumsWrittenNet", {}), v.get("Revenues", {})
    bad += [(name(q), m) for (m, q), x in p.items() if (m, q) in t and not .6 < x / t[m, q] < .98]
print("premiums outside 60 to 98% of revenue in the same report:", sorted(set(bad)), "| quarters counted with the line PremiumsWrittenNet in the report of the quarter itself:", sum((prints[r["q"]][0][0] - lastday(r["q"])).days < 80 for r in K), "of", len(K))
for y in range(2011, 2026):
    yr = [v["PremiumsWrittenNet"][12, Q(y, 4)] for _, _, v in R["itic"] if (12, Q(y, 4)) in v.get("PremiumsWrittenNet", {})]; qs = sum(prints[Q(y, n)][0][1] for n in (1, 2, 3, 4)) if all(Q(y, n) in prints for n in (1, 2, 3, 4)) else None
    if qs and abs(qs - yr[0]) > .01: print(f"   {y}: the four first prints add to {qs:.3f}, the year as first filed is {yr[0]:.3f}")
print("direct values for October to December in annual reports:", sum(1 for _, f, v in R["itic"] for (m, q) in v.get("PremiumsWrittenNet", {}) if m == 3 and q % 4 == 3))
late = [(name(r["q"]), k) for r in K for k in r["use"] if min(f for f, form, v in R[k] if ((12 if r["q"] % 4 == 3 else 3), r["q"]) in v.get("Revenues", {})) > out[r["q"]] - dt.timedelta(5)]
print("rivals' money taken from a report filed later than 5 days before Investors Title's first day (results notice was out, filing was not):", len(late), "of", sum(len(r["use"]) for r in K), late)
show("2017 as reprinted (new sorting of fees) used for 2018 on both sides, without Redfin", [r for r in build(restated=True) if not in23(r["q"]) and r["q"] not in BUY], OURS, NOHOME)
show("the same, side version", [r for r in build(restated=True) if not in23(r["q"]) and r["q"] not in BUY], SIDE, NOHOME)
print("\nForecasts left out by the 90% rule (home sales start in 2012), on their own quarters, at least 20: any harder than the hardest?")
for me in (0, 1):
    z = sorted((v[0] / v[1], n, v) for n in K[-1]["S"] if (v := versus(K, OURS, lambda r: r["S"].get(n), me, .6)) and not versus(K, OURS, lambda r: r["S"].get(n), me))
    print("  ", ["quarter itself", "average quarter"][me], [(n, f"ours {v[1]:.2%} v {v[0]:.2%}, {v[2]} of {v[3]}") for _, n, v in z[:2]])
last4 = [r for r in full if r["q"] % 4 == 3]; print("\nOctober to December: results out", ", ".join(f"{name(q)} {(out[q] - lastday(q)).days}" for q in sorted(out) if q % 4 == 3 and q >= Q(2013, 1)), "days after the year; a rival in time in", sum(r["q"] % 4 == 3 for r in full), "of", sum(q % 4 == 3 and q >= Q(2013, 1) for q in out))
x, y = [r["g"] for r in K], [r["y"] / r["ya"] for r in K]; z = [r for r in full if in23(r["q"])]
print(f"\nSentences of results.md: within 5%: {sum(abs(r['ours'] / r['y'] - 1) <= .05 for r in K)} of {len(K)}; direction against a year ago right: {sum((r['ours'] - r['ya']) * (r['y'] - r['ya']) > 0 for r in K)}; correlation of growth {st.correlation(x, y):.2f}, in 2020 to 2023 {st.correlation([r['g'] for r in z], [r['y'] / r['ya'] for r in z]):.2f}")

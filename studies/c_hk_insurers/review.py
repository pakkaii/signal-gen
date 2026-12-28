"""Independent review, 28 December 2026. Own code, written from the words of frozen_choices.json. score.py is loaded only at the end, to compare.
Run: python -X utf8 review.py > out_review.txt . Prints no figure of an arm, no forecast, no single miss and no average over fewer than 11 periods."""
import csv, datetime as dt, io, math, pathlib, statistics as st, zipfile
H = pathlib.Path(__file__).resolve().parent; day = dt.date.fromisoformat
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf8")))
rep = {(r["company"], r["kind"], int(r["year"])): r for r in rd("reported.csv")}
first = {k: (day(r["printed"]), float(r["owners_profit"])) for k, r in rep.items()}
beside = {(c, k, y - 1): (day(r["printed"]), float(r["year_ago_beside_it"])) for (c, k, y), r in rep.items()}
with zipfile.ZipFile(H.parent / "c_largo/data/eurofxref-hist-2026-12-23.zip") as z:
    fx = [(day(r["Date"]), float(r["HKD"]) / float(r["CNY"])) for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf8")) if r["CNY"].strip() not in ("", "N/A")]
arms, idx = {}, {(int(r["year"]), int(r["month"])): float(r["index"]) for r in rd("data/shares.csv")}
for r in rd("data/arms.csv"): arms.setdefault((r["company"], r["arm"], int(r["from_month"]), int(r["to_month"]), int(r["year"])), {})[day(r["printed"])] = float(r["rmb_million"])
five = {}
for r in rd("data/peers.csv"): five.setdefault((r["span"], int(r["year"])), {})[r["peer"]] = (float(r["profit"]), float(r["year_ago"]), day(r["printed"]))
def newest(co, arm, a, b, y, on):
    v = {d: x for d, x in arms.get((co, arm, a, b, y), {}).items() if d <= on}
    return v[max(v)] if v else None
def owners(co, arm, y, b):
    if arm == "life" and co == "tai": return .751
    if arm == "reinsurance": return .75 if y >= 2021 else 1.
    if arm == "continent": return .643 if y > 2018 or (y == 2018 and b > 6) else .9318
    return 1.
ARM = {"tai": ("life", "general", "pension", "reinsurance"), "re": ("p&c", "life", "continent"), "za": ("company",)}
def total(co, a, b, y, on, only=None, own=True, fxy=None):
    v = [newest(co, m, a, b, y, on) for m in only or ARM[co]]
    if None in v: return None
    s = sum(x * (owners(co, m, y, b) if own and m not in ("parent", "group") else 1) for x, m in zip(v, only or ARM[co]))
    return s * st.mean(r for d, r in fx if d.year == (fxy or y) and a <= d.month <= b) if co == "tai" else s
def known(k, on):
    for src in (first, beside):
        if k in src and src[k][0] <= on: return src[k][1]
cap = lambda x: min(3., max(1 / 3, x))
def g_(a, b): return None if None in (a, b) else cap(a / b) if b > 0 else 1.
def up(x, g): return None if None in (x, g) else x * g if x > 0 else x
hf = lambda g: None if g is None else .5 + g / 2
mid = lambda *v: None if None in v else sum(v) / len(v)
av = lambda v: st.mean([x for x in v if x is not None]) if any(x is not None for x in v) else None

def one(co, kind, y):
    on = dt.date(y, 4, 30) if kind == "H" else dt.date(y, 10, 31)
    H1 = lambda n: known((co, "H", n), on); FY = lambda n: known((co, "Y", n), on)
    H2 = lambda n: None if None in (FY(n), H1(n)) else FY(n) - H1(n)
    # the run of halves before the open one, newest first
    past = [(H2 if (i + (kind == "H")) % 2 else H1)(y - (i + 1 + (kind == "H")) // 2) for i in range(0, 12)]
    done = H1(y) if kind == "Y" else 0
    la, ya, y3 = past[0], past[1], past[2]
    if ya is None or done is None: return None
    a, b = (1, 3) if kind == "H" else (1, 9) if co == "re" else (7, 9)
    now, then = total(co, a, b, y, on), total(co, a, b, y - 1, on)
    if None in (now, then): return None
    start = ya if kind == "H" else FY(y - 1) if co == "re" else done + ya
    ours = start + now - then
    m = {n: av(past[:n]) for n in (2, 3, 4, 5, 6, 8, 10)}
    gr = g_(la, y3)
    o = {"a year ago": ya, "last half": la, "a year ago x latest growth": up(ya, gr), "a year ago x half the latest growth": up(ya, hf(gr)), "a year ago + latest change": ya if y3 is None else ya + la - y3}
    for n in (2, 3, 4, 6, 8): o[f"average of last {n} halves"] = m[n]
    for n in (2, 3): o[f"same half, last {n} years"] = av([past[2 * j + 1] for j in range(n)])
    for n in (3, 4, 6, 8): o[f"half a year ago, half average of last {n}"] = mid(ya, m[n])
    o["half last half, half average of last 4"] = mid(la, m[4]); o["half a year ago x latest growth, half average of last 4"] = mid(up(ya, gr), m[4])
    ss = [g_(past[2 * j + 1], mid(past[2 * j + 1], past[2 * j + 2])) for j in (0, 1) if None not in (past[2 * j + 1], past[2 * j + 2])]
    o["average of last 4 halves x usual season"] = up(m[4], st.mean(ss)) if ss else m[4]
    P = {n: v for n, v in five.get(("3" if kind == "H" else "9", y), {}).items() if v[2] <= on}
    F5 = {n: g_(v[0], v[1]) for n, v in P.items()}; F5 = {"middle of the five": st.median(F5.values()), "the five added up": g_(sum(v[0] for v in P.values()), sum(v[1] for v in P.values())), **F5}
    for lab in ("to date", "latest quarter") if kind == "H" else ("to date",):
        for n, x in F5.items():
            t = f"a year ago x growth of {n}, {lab}"; o[t] = up(ya, x)
            if "five" in n: o[t + " (half of it)"] = up(ya, hf(x)); o["half average of last 4, half " + t] = mid(m[4], up(ya, x)); o["half last half, half " + t] = mid(la, up(ya, x))
    e = 3 if kind == "H" else 9; before = lambda n: idx[n - 1, 12] if kind == "H" else idx[n, 6]
    lev = cap(idx[y, e] / idx[y - 1, e]); mv = cap(idx[y, e] / before(y)); mv0 = cap(idx[y - 1, e] / before(y - 1))
    o |= {"a year ago x share index against a year ago": up(ya, lev), "a year ago x half the change of the share index": up(ya, hf(lev)), "last half x quarter's move of the share index": up(la, mv),
          "average of last 4 halves x quarter's move of the share index": up(m[4], mv), "a year ago x quarter's move of the share index / that of a year ago": up(ya, cap(mv / mv0)), "half average of last 4, half a year ago x share index": mid(m[4], up(ya, lev))}
    o = {k: done + v for k, v in o.items() if v is not None}; w = {}
    if kind == "Y":
        y1, y2 = FY(y - 1), FY(y - 2); hg = g_(done, beside[co, "H", y - 1][1])
        sh = [H1(y - j) / FY(y - j) for j in (1, 2, 3) if None not in (H1(y - j), FY(y - j)) and H1(y - j) > 0 and FY(y - j) > 0]
        w = {"last year": y1, "last year x its growth": up(y1, g_(y1, y2)), "last year x growth of the printed half": up(y1, hg), "last year x half the growth of the printed half": up(y1, hf(hg)), "twice the printed half": 2 * done,
             "half last year, half twice the printed half": y1 / 2 + done, "half last year, half average of last 3 years": mid(y1, av([FY(y - j) for j in (1, 2, 3)])), "half last year, half printed half + a year ago": mid(y1, done + ya),
             "printed half + last second half x growth of the printed half": done + up(ya, hg), "last year x share index against a year ago": up(y1, lev),
             "printed half / last year's share": done / sh[0] if sh and done > 0 else 2 * done, "printed half / usual share (3 years)": done / st.mean(sh) if sh and done > 0 else 2 * done,
             "half last year x growth of the printed half, half x nine months' growth of the middle of the five": mid(up(y1, hg), up(y1, F5["middle of the five"]))}
        for n in (2, 3, 4): w[f"average of last {n} years"] = av([FY(y - j) for j in range(1, n + 1)])
        for n, x in F5.items(): w[f"last year x nine months' growth of {n}"] = up(y1, x)
        w = {k: v for k, v in w.items() if v is not None}
    allv = [*o.values(), *w.values()]; o["mean of all simple forecasts"] = st.mean(allv); o["middle of all simple forecasts"] = st.median(allv)
    # shorter forms of our own formula
    big = {"tai": ("life",), "re": ("p&c",), "za": ("company",)}[co]; T = lambda n, **k: total(co, a, b, n, on, **k)
    qn, qt = (now - done, then - H1(y - 1)) if co == "re" and kind == "Y" else (now, then); whole = ya if kind == "H" else FY(y - 1)
    s = {"without the owners' shares (arms simply added)": start + T(y, own=False) - T(y - 1, own=False), "largest arm only": start + T(y, only=big) - T(y - 1, only=big), "half the change": start + (now - then) / 2,
         "change at one exchange rate": start + T(y, fxy=y - 1) - then, "a year ago x growth of the arms": done + up(ya, g_(qn, qt)), "the arms' quarter doubled": done + 2 * qn, "the arms' quarter + a year ago's other quarter of the arms' side": done + qn + ya - qt,
         "whole period a year ago x growth of the arms' printed months": up(whole, g_(now, then)), "last half + the arms' change": done + la + qn - qt, "half ours, half average of last 4 halves": mid(ours, done + m[4]),
         "without the printed half (last year + change)": ours if kind == "H" else FY(y - 1) + qn - qt}
    for t, only in (("with China Re's parent company as an arm", ("parent", *ARM["re"])), ("China Re: the group's own printed months where both years are there", ("group",))):
        p, q = (T(y, only=only), T(y - 1, only=only)) if co == "re" else (None, None); s[t] = ours if None in (p, q) else start + p - q
    # named by me now, after the score: longer averages, an average scaled by the five, last year's half with the whole-year average
    x = {"NEW average of last 5 halves": m[5], "NEW average of last 10 halves": m[10], "NEW average of last 6 x middle of the five": up(m[6], F5["middle of the five"]), "NEW half last half, half average of last 6": mid(la, m[6]), "NEW middle one of the last 6 halves": st.median([v for v in past[:6] if v is not None])}
    x = {k: done + v for k, v in x.items() if v is not None}
    return dict(co=co, kind=kind, y=y, a=first[co, kind, y][1], printed=first[co, kind, y][0], on=on, ours=ours, o=o, w=w, s=s, x=x, name=f"{co} {'Jan-Jun' if kind == 'H' else 'year'} {y}")

ALL = [r for c, k, y in first for r in [one(c, k, y)] if r]; C = [r for r in ALL if not 2020 <= r["y"] <= 2023]
size = {(c, k): st.mean(abs(r["a"]) for r in C if (r["co"], r["kind"]) == (c, k)) for c, k in {(r["co"], r["kind"]) for r in C}}
YR = {k for r in ALL for k in r["w"]}; HR = ["a year ago", "last half", "a year ago x latest growth", "average of last 4 halves", "a year ago x growth of middle of the five, to date"]
def cand(r, how):
    if how == "B": return r["s"]
    q = dict(r["o"])
    for t in YR:
        for h in HR:
            v = r["o"].get(h) if r["kind"] == "H" else r["w"].get(t)
            if v is not None: q[f"years: {t}; halves: {h}"] = v
    return q | ({"NOTICE: " + k: v for k, v in r["s"].items()} if how == "2" else {}) | (r["x"] if how == "new" else {})
def score(cs, how, own):
    cs = [r for r in cs if not own or r["a"] >= .2 * size[r["co"], r["kind"]]]; last = {r["name"] for r in sorted(C, key=lambda r: (r["printed"], r["co"]))[-8:]}
    d = lambda r: r["a"] if own else size[r["co"], r["kind"]]; res = []
    Q = [(r, cand(r, how)) for r in cs]
    for t in {k for _, q in Q for k in q}:
        u = [(r, abs(r["ours"] - r["a"]) / d(r), abs(q[t] - r["a"]) / d(r)) for r, q in Q if t in q]
        if len(u) >= .9 * len(cs): res.append((st.mean(x for *_, x in u), t, st.mean(o for _, o, _ in u), sum(o < x for _, o, x in u), len(u), sum(o < x and r["name"] in last for r, o, x in u), frozenset(r["name"] for r, o, x in u if o < x), u))
    return sorted(res, key=lambda t: t[:2])
def word(n, w, l8, o, r, least=12): return "too few" if n < least else "worth building" if w / n >= .7 and l8 >= 5 and o < r else "caution" if o <= .9 * r and 2 * w >= n else "skip"
N = {False: "share of the average half or year", True: "share of the period itself"}
if __name__ == "__main__":
    pers = {(r["y"], r["kind"]) for r in C}
    print(f"1. My own code: {len(ALL)} forecasts possible, {len(C)} counted, in {len(pers)} different periods ({sum(k == 'H' for _, k in pers)} halves, {sum(k == 'Y' for _, k in pers)} years)")
    print("   every notice used was printed by the forecast day and every result after it:", all(r["printed"] > r["on"] for r in ALL), "; lead", min((r["printed"] - r["on"]).days for r in C), "to", max((r["printed"] - r["on"]).days for r in C), "days")
    for how, t in (("1", "reading 1 (grade A)"), ("2", "reading 2"), ("B", "grade B"), ("new", "reading 1 with five more rivals named by me after the score")):
        for own in (False, True):
            z = score(C, how, own); m, nm, o, w, n, l8, *_ = z[0]
            print(f"   {t}, {N[own]}: hardest = {nm}; ours {o:.1%} / {m:.1%}; won {w} of {n}; last 8 {l8}; grade for information {word(n, w, l8, o, m)}; {sum(v[0] < v[2] for v in z)} of {len(z)} rivals miss by less than we do")
    import score as T
    A2 = [f for c, k, y in sorted(T.G, key=lambda t: (t[2], t[1], t[0])) for f in [T.forecast(c, k, y)] if f]; T.YRULES = list(dict.fromkeys(k for r in A2 for k in r["W"]))
    m1 = {(r["co"], r["kind"], r["y"]): r for r in ALL}; m2 = {(r["co"], r["kind"], r["y"]): r for r in A2}; bad = {}; cnt = 0
    for k in m2:
        for tag, x, y_ in (("our formula", {"": m1[k]["ours"]}, {"": m2[k]["ours"]}), ("grade A rules", m1[k]["o"], m2[k]["F"]), ("whole-year rules", m1[k]["w"], m2[k]["W"]), ("shorter forms", m1[k]["s"], m2[k]["B"])):
            for t in x.keys() | y_.keys():
                cnt += 1
                if t not in x or t not in y_ or abs(x[t] - y_[t]) > 1e-6: bad.setdefault((tag, t), []).append(m2[k]["co"])
    print(f"\n2. Beside score.py: same periods {m1.keys() == m2.keys()}; {cnt} single forecasts compared, {sum(map(len, bad.values()))} differ", {k: len(v) for k, v in bad.items()} or "")

    print("\n3. The word. The frozen rules count different calendar periods:", len(pers), "; 12 needed -> too few")
    for own in (False, True):
        z = score(C, "1", own)[0]; w, n = z[3], z[4]; wp = sum(st.mean(o for o, _ in v) < st.mean(x for _, x in v) for v in [[(o, x) for r, o, x in z[7] if (r["y"], r["kind"]) == p] for p in pers])
        print(f"   {N[own]}, same rival: a twelfth period won by all three companies would make {w + 3} of {n + 3} ({(w + 3) / (n + 3):.0%}) company-periods or {wp + 1} of 12 different periods; half is needed even for caution")
    print("\n4. A mix-up that hides a signal? China Re's yearly formula leaves out the printed half. With it (printed half + last year's second half + the arms' nine-month change):")
    keep = {id(r): r["ours"] for r in C}
    for r in C:
        if r["co"] == "re" and r["kind"] == "Y": r["ours"] += r["o"]["a year ago"] - r["w"]["last year"]
    for own in (False, True): z = score(C, "1", own)[0]; print(f"   whole pool, {N[own]}: ours {z[2]:.1%} / {z[0]:.1%}; won {z[3]} of {z[4]}; {word(z[4], z[3], z[5], z[2], z[0])}")
    for r in C: r["ours"] = keep[id(r)]
    print("\n5. China Taiping: its change in the notices dealt out at random 20,000 times among its periods; how often is the average miss as small as the real one?")
    import random; random.seed(1)
    for t, cs in (("11 counted periods", C), ("19 periods with 2020 to 2023", ALL)):
        cs = [r for r in cs if r["co"] == "tai"]; X = [(r["ours"] - r["o"]["a year ago"]) / size["tai", r["kind"]] for r in cs]; Y = [(r["a"] - r["o"]["a year ago"]) / size["tai", r["kind"]] for r in cs]
        real = sum(abs(a - b) for a, b in zip(X, Y)); hit = 0
        for _ in range(20000): random.shuffle(X); hit += sum(abs(a - b) for a, b in zip(X, Y)) <= real
        print(f"   {t}: {hit / 20000:.1%} of the shuffles; beside 'a year ago' won {sum(abs(r['ours'] - r['a']) < abs(r['o']['a year ago'] - r['a']) for r in cs)} of {len(cs)}")
    print("\n6. Three companies picked apart after the score: chance that at least one of three coins wins 7 of 11 or better:", f"{1 - (1 - sum(math.comb(11, i) for i in range(7, 12)) / 2 ** 11) ** 3:.0%}")

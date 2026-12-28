"""Independent review: own rebuild from frozen_choices.json and the five input files (not copied from score.py; World Bank versions left out).
Run: .venv/Scripts/python -X utf8 studies/c_romgaz/review.py > studies/c_romgaz/out_review.txt"""
import csv, pathlib
from datetime import date
from statistics import mean, median
H = pathlib.Path(__file__).resolve().parent
day = date.fromisoformat
read = lambda f: list(csv.DictReader(open(H / f, encoding="utf8")))
def Q(s): return 4 * int(s[:4]) + int(s[5]) - 1
def name(q): return f"{q // 4}Q{q % 4 + 1}"
SEEN = "2024Q1 2024Q2 2025Q1 2025Q2 2025Q3 2026Q1 2026Q2 2026Q3".split()

def world(ann2018=None, no_same_day_budget=False, group_only=False, prices="frozen", idle=False):
    REV = {Q(r["quarter"]): r for r in read("revenue.csv")}; NOTE = {Q(r["quarter"]): r for r in read("notices.csv")}
    PR = [(r["from"], r["to"], float(r["price"]), day(r["printed"])) for r in read("prices.csv")]
    if prices == "at once": PR = [("2019-05", "2022-02", 68., day("2019-05-01")), ("2022-04", "2024-03", 150., day("2022-04-01")), ("2024-04", "2026-03", 120., day("2024-04-01")), ("2026-04", "2027-03", 110., day("2026-04-01"))]
    SH = [(day(r["printed"]), float(r["share"])) for r in read("shares.csv")]
    BU = [(int(r["year"]), day(r["printed"]), float(r["operating_income"])) for r in read("budget.csv") if not (group_only and "less the cut" in r["source"])]
    if ann2018:
        for k in ("2017Q4", "2018Q4"): REV[Q(k)] = {**REV[Q(k)], "split_printed": ann2018, "upstream_printed": ann2018}
    out = {}
    for q in sorted(NOTE):
        if q // 4 not in (2019, 2024, 2025, 2026): continue
        t = day(NOTE[q]["printed"]); last = q - 1
        rev = {k: float(r["revenue"]) for k, r in REV.items() if day(r["printed"]) <= t and k < q}
        spl = {k: (float(r["gas"]), float(r["power"])) for k, r in REV.items() if r["split_printed"] and day(r["split_printed"]) <= t and k < q}
        gas, pw = {}, {}                              # MWh and GWh of each quarter, newest notice wins
        for n in sorted(NOTE):
            r = NOTE[n]
            if day(r["printed"]) > t: continue
            f = 1e6 if r["unit"] == "TWh" else 10450
            for k, a in ((n - 4, "year_ago"), (n - 1, "last"), (n, "now")): gas[k] = float(r["gas_" + a]) * f; pw[k] = float(r["power_" + a])
        ok = [k for k in spl if k in pw]; new = max(ok); rate = spl[new][1] / pw[new]; other = rev[new] - sum(spl[new])
        if idle: j = max(k for k in ok if pw[k] >= 50); rate = spl[j][1] / pw[j]
        def lines(k):
            if k in spl: return spl[k][0], rev[k] - sum(spl[k])
            if k not in pw: return spl[new][0] * rev[k] / rev[new], 0
            return rev[k] - rate * pw[k] - other, other
        s = max([x for x in SH if x[0] <= t], default=(0, .5))[1]
        def fixed(k, own):
            v = []
            for m in range(1, 4):
                c = [p for p in PR if p[0] <= f"{k // 4}-{k % 4 * 3 + m:02d}" <= p[1] and p[3] <= t]; v.append(max(c, key=lambda p: p[3])[2] if c else own)
            return mean(v)
        def step(k, s):
            if k not in gas or k not in rev: return 0
            a = lines(k)[0] * 1000 / gas[k]; return s * (fixed(q, a) - fixed(k, a)) / a
        n = NOTE[q]; g, o = lines(last); growth = float(n["gas_now"]) / float(n["gas_last"])
        ours = g * growth * (1 + step(last, s)) + rate * pw[q] + o
        riv = {}
        def bases(X, tag):
            b = {}; A = lambda m: mean(X[q - i] for i in range(1, m + 1)) if all(q - i in X for i in range(1, m + 1)) else None
            y, l = X.get(q - 4), X[last]; b["last quarter"] = l; b["year ago"] = y
            for m in (2, 3, 4, 5, 6, 8): b[f"average of last {m}"] = A(m)
            if y:
                b["half last, half year ago"] = (l + y) / 2
                for m in (3, 4, 6, 8):
                    if A(m): b[f"half year ago, half average of last {m}"] = (y + A(m)) / 2
                if q - 5 in X: b["last quarter x last year's move"] = l * y / X[q - 5]; b["year ago x half the last growth"] = y * (1 + l / X[q - 5]) / 2
                if q - 8 in X: b["same quarter, last 2 years"] = (y + X[q - 8]) / 2
                if A(4) and all(q - i in X for i in range(5, 9)): b["year ago x growth of last 4"] = y * A(4) / mean(X[q - i] for i in range(5, 9))
                sh = [X[q - 4 * j] / mean(X[(q // 4 - j) * 4 + i] for i in range(4)) for j in (1, 2, 3) if all((q // 4 - j) * 4 + i in X for i in range(4))]
                if A(4) and sh: b["average of last 4 x usual season"] = A(4) * mean(sh)
            riv.update({k + tag: v for k, v in b.items() if v})
        bases(rev, "")
        for tag, ss in ((" | fixed price", s), (" | fixed price on all gas", 1.0)):
            bases({k: v * (1 + lines(k)[0] / v * step(k, ss)) for k, v in rev.items()}, tag)
        c = [b for b in BU if b[0] == q // 4 and (b[1] < t if no_same_day_budget else b[1] <= t)]; y0 = q - q % 4
        riv["budget, usual split"] = riv["budget, whole year x usual share"] = riv["average of last 4"]
        has = bool(c)
        if c:
            B = max(c, key=lambda b: b[1])[2]; past = [[rev[y0 - 4 * j + i] for i in range(4)] for j in (1, 2, 3) if all(y0 - 4 * j + i in rev for i in range(4))]; m = q % 4
            riv["budget, usual split"] = (B - sum(rev[y0 + i] for i in range(m))) * mean(p[m] / sum(p[m:]) for p in past)
            riv["budget, whole year x usual share"] = B * mean(p[m] / sum(p) for p in past)
        for a in ("year ago", "average of last 4", "last quarter", "year ago | fixed price", "average of last 4 | fixed price", "last quarter | fixed price"): riv["half budget (usual split), half " + a] = (riv["budget, usual split"] + riv[a]) / 2
        out[q] = dict(a=float(REV[q]["revenue"]), ours=ours, plain=rev[last] * growth, riv=riv, has=has, lead=(day(REV[q]["printed"]) - t).days, rate=rate, power=pw[q])
    return out

def word(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w >= .7 * n and w8 >= 5 and mo < mr: return "worth building" if w - 1 >= .7 * n and w8 - 1 >= 5 else "caution (over the bar for worth building, but one more lost quarter undoes it, so held)"
    return "caution" if mo <= .9 * mr and w >= n / 2 else "skip"
def score(title, W, key="ours", budget=True, force=None, skip=()):
    qs = [q for q in W if name(q) not in skip]; avg = mean(W[q]["a"] for q in qs); print("\n" + title)
    names = [k for k in W[qs[0]]["riv"] if all(k in W[q]["riv"] for q in qs) and (budget or "budget" not in k)]
    for lab, d in (("quarter itself", lambda q: W[q]["a"]), ("average quarter", lambda q: avg)):
        o = {q: abs(W[q][key] - W[q]["a"]) / d(q) for q in qs}; R = {k: {q: abs(W[q]["riv"][k] - W[q]["a"]) / d(q) for q in qs} for k in names}
        h = force or min(names, key=lambda k: mean(R[k].values())); w = [q for q in qs if o[q] < R[h][q]]; w8 = sum(q in qs[-8:] for q in w); mo, mr = mean(o.values()), mean(R[h].values())
        print(f"  {lab:15s} ours {mo:.2%}, hardest rival {mr:.2%} ({h}); won {len(w)} of {len(qs)}, last 8: {w8}; middle miss {median(o.values()):.1%} / {median(R[h].values()):.1%} -> {word(len(w), len(qs), w8, mo, mr)}")

if __name__ == "__main__":
    F = world()
    print("quarter lead  actual    ours   miss   budget   miss  budget in print  (million lei)")
    for q, r in F.items(): b = r["riv"]["budget, usual split"]; print(name(q), f"{r['lead']:4d} {r['a']/1e3:8.1f} {r['ours']/1e3:8.1f} {r['ours']/r['a']-1:+7.1%} {b/1e3:7.1f} {b/r['a']-1:+7.1%}  {r['has']}", "" if name(q) in SEEN else "blind")
    score("1. FROZEN FORMULA, inputs as the tester had them", F)
    score("   the plain form (last quarter x gas sold)", F, "plain")
    x = F[Q("2019Q3")]; print(f"\n2. July to September 2019: rate used {x['rate']:.0f} thousand lei per GWh x {x['power']} GWh = {x['rate']*x['power']/1e3:.1f} million lei of power revenue")
    A = "2019-03-25"
    B = world(ann2018=A); print("\n3. Yearly report 2018 counted from 25 March 2019 (Romgaz's meeting list): Jan-Mar 2019 becomes", f"{B[Q('2019Q1')]['ours']/1e3:.1f}, miss {B[Q('2019Q1')]['ours']/B[Q('2019Q1')]['a']-1:+.1%}"); score("   frozen formula, right date", B)
    S = world(ann2018=A, no_same_day_budget=True); r = S[Q("2026Q1")]; print(f"\n4. 2026 budget taken out of Jan-Mar 2026 (file put up about 3 hours after the notice): rival {r['riv']['budget, usual split']/1e3:.1f}, miss {r['riv']['budget, usual split']/r['a']-1:+.1%}"); score("   both dates strict", S)
    score("5. only budgets printed as group budgets (no reworked 2024 and 2026 figures)", world(group_only=True)); score("   the same, right date of the 2018 report and no same-day budget", world(ann2018=A, no_same_day_budget=True, group_only=True))
    score("6. NO budget rival at all", F, budget=False); score("   no budget rival, right date of the 2018 report", B, budget=False)
    P = world(ann2018=A, prices="at once"); score("7. fixed prices known from the first day, for both sides", P); score("   the same without any budget rival", P, budget=False)
    I = world(ann2018=A, idle=True); score("8. idle plant repaired", I); score("   strict budget date too", world(ann2018=A, no_same_day_budget=True, idle=True))
    v = I[Q("2019Q3")]; bl = lambda W: mean(abs(W[q]["ours"] / W[q]["a"] - 1) for q in W if name(q) not in SEEN)
    print(f"  July to September 2019 with the repair: {v['ours']/1e3:.1f}, miss {v['ours']/v['a']-1:+.1%}; seven blind quarters, right date: frozen {bl(B):.1%}, repaired {bl(I):.1%}, budget {mean(abs(F[q]['riv']['budget, usual split']/F[q]['a']-1) for q in F if name(q) not in SEEN):.1%}")
    J = world(ann2018=A, idle=True, prices="at once"); score("9. idle plant repaired and prices known at once", J); score("   strict budget date too", world(ann2018=A, no_same_day_budget=True, idle=True, prices="at once"))
    score("10. prices known at once, only budgets printed as group budgets", world(ann2018=A, prices="at once", group_only=True))
    score("   idle plant repaired, only budgets printed as group budgets", world(ann2018=A, idle=True, group_only=True)); score("   both repairs, only budgets printed as group budgets", world(ann2018=A, idle=True, prices="at once", group_only=True))
    print("\n11. the tester's own scorer, frozen, run in memory with the right date of the 2018 report (World Bank versions included)")
    m = {"__name__": "x", "__file__": str(H / "score.py")}; exec(compile((H / "score.py").read_text(encoding="utf8"), "score.py", "exec"), m)
    old = m["cases"]()
    print("  largest gap between the scorer's forecasts and this rebuild, thousand lei:", round(max(abs(r["main"] - F[r["q"]]["ours"]) for r in old), 3), "ours;", round(max(abs(r["simple"]["budget, usual split, else average of last 4"] - F[r["q"]]["riv"]["budget, usual split"]) for r in old), 3), "budget;", round(max(abs(r["simple"][k] - F[r["q"]]["riv"][k]) for r in old for k in F[r["q"]]["riv"] if k in r["simple"] and r["simple"][k] and "half last, half" not in k), 3), "other simple forecasts")
    for k in ("2017Q4", "2018Q4"): m["rev"][Q(k)]["son"] = m["rev"][Q(k)]["uon"] = day(A)
    C = m["cases"](); m["table"](C, "group revenue", show=2); m["table"]([r for r in C if r["q"] not in m["SEEN"]], "blind quarters", show=1); Z = m["cases"](True); m["table"](Z, "second line, gas segment", show=2)
    print("\n12. frozen formula without one quarter in turn:")
    for q in F: score("  without " + name(q), F, skip=(name(q),))

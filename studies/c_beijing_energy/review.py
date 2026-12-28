"""Independent rebuild (reviewer), written from frozen_choices.json, does not import score.py. Prints percentages and counts only.
Run: python -I -X utf8 review.py > out_review.txt"""
import csv, pathlib, statistics as st, itertools
D = pathlib.Path(__file__).resolve().parent / "data"
R = lambda f: list(csv.DictReader(open(D / f, encoding="utf8")))
H = [f"{y}H{k}" for y in range(2013, 2027) for k in (1, 2)][:-1]; ix = {h: i for i, h in enumerate(H)}
back = lambda h, n: H[ix[h] - n] if ix[h] >= n else None
Q = lambda h: [h[:4] + q for q in (("Q1", "Q2") if h[-1] == "1" else ("Q3", "Q4"))]
fx = {r["half"]: float(r["cny_per_hkd"]) for r in R("fx.csv")}; scope = float(R("scope2026.csv")[0]["ratio"]); alert = float(R("alert2019.csv")[0]["growth_factor"])
# ---- part of each quarter's output owned: average megawatts owned in the quarter / megawatts in the notice
def own(q, p):
    if q >= "2017": return 1
    if p in ("Fujian", "Jiangsu", "Ningxia") or (p == "Zhejiang" and q[:4] == "2015"): return 0
    t = {("2014Q1", "Qinghai"): 20 / 200, ("2014Q2", "Qinghai"): (20 + 180 * 18 / 91) / 200, ("2014Q1", "Inner Mongolia"): 45 * 9 / 90 / 195, ("2014Q2", "Inner Mongolia"): (90 + 40 * 88 / 91) / 195,
         ("2015Q1", "Xinjiang"): 0, ("2015Q2", "Xinjiang"): (80 * 90 + 20 * 33) / 91 / 100, ("2015Q3", "Inner Mongolia"): (130 + 140 * 7 / 92) / 330, ("2015Q4", "Inner Mongolia"): 270 / 330, ("2015Q4", "Hubei"): 64 / 92}
    if (q, p) in t: return t[q, p]
    if p == "Inner Mongolia": return {"2014": 130 / 235, "2015": 130 / 170, "2016": 270 / 330}[q[:4]]
    return 1
qtr, ytd, cap, nd = {}, {}, {}, {}
for r in R("notices.csv"):
    if r["name"].endswith("c") or r["held"] == "other": continue
    k = r["period"], r["province"]; nd[r["period"]] = r["date"]
    for d, c in ((qtr, "quarter"), (ytd, "ytd")): d[k] = d.get(k, 0) + float(r[c])
    cap[k] = cap.get(k, 0) + float(r["capacity"] or 0) * own(*k)
provs = sorted({p for _, p in ytd})
def out(h, split=own):
    a, b = Q(h); o = {}
    if (b not in nd) or (h[-1] == "2" and h[:4] + "Q2" not in nd): return None
    for p in provs:
        t = ytd.get((b, p), 0) - (ytd.get((h[:4] + "Q2", p), 0) if h[-1] == "2" else 0); q2 = qtr.get((b, p), 0)
        v = q2 * split(b, p) + (t - q2) * split(a, p)
        if v or (b, p) in ytd: o[p] = v
    return o
tab, rep = {}, {}
for r in R("tariffs.csv"):
    h = r["report"]; k = 1 if r["currency"] == "RMB" else fx[h] if h[-1] == "1" else (fx[h] + fx[back(h, 1)]) / 2
    x = tab.setdefault(h, {}).setdefault(r["province"], [0, 0]); x[1] += float(r["revenue"]) * k; x[0] = None if r["mwh"] == "" else x[0] + float(r["mwh"])
for r in R("revenue.csv"): rep[r["report"]] = (r["date"], r["currency"], float(r["ytd"]))
def price(h, split=own):
    t = {p: list(v) for p, v in tab[h].items()}
    if any(v[0] is None for v in t.values()):
        a, b = out(h, split), out(back(h, 1), split) if h[-1] == "2" else {}
        for p in t: t[p][0] = a.get(p, 0) + b.get(p, 0)
    t = {p: v for p, v in t.items() if v[0] > 0 and v[1] > 0}
    return {p: v[1] / v[0] for p, v in t.items()}, sum(v[1] for v in t.values()) / sum(v[0] for v in t.values())
def rev(h, at=None):
    if h is None or h not in rep: return None
    d, c, y = rep[h]; k = 1 if c == "RMB" else fx[h]; b = back(h, 1)
    v = (y - (rep[b][2] if h[-1] == "2" else 0)) * k
    if h == "2014H2": v += tab[b]["Fujian"][1] / fx[b] * k
    if at and at >= "2019H1" and "UK" in tab.get(h, {}): v -= tab[h]["UK"][1] - (tab[b].get("UK", [0, 0])[1] if h[-1] == "2" else 0)
    return v
def mw(q, at): 
    v = [c for (x, p), c in cap.items() if x == q and not (p == "UK" and at >= "2019H1")]; return sum(v) if v else None
def ratio(a, b): return a / b if a and b else None
def avgmw(h, at): a, b = (mw(q, at) for q in Q(h)); return (a + b) / 2 if a and b else None
def one(h, split=own):
    b, y, y1 = back(h, 1), back(h, 2), back(h, 3); o = out(h, split); t, a = price(b, split); tot = sum(o.values()); f = scope if h[:4] == "2026" else 1
    r = lambda k: rev(k, h) * f if rev(k, h) is not None else None
    B, Y = r(b), r(y); z = lambda v: B if v is None else v
    s = {}                                                     # name -> (family, value)
    g = B / r(y1) if r(y1) else None; past = [r(back(h, i)) for i in range(1, 9)]; past = [v for v in past if v is not None]; av = {n: st.mean(past[:n]) for n in (3, 4, 6, 8)}
    A = {"last half": B, "year ago": z(Y), "year ago x latest growth": z(Y * g if Y and g else None), **{f"mean of {n}": v for n, v in av.items()}}
    s |= {k: ("none", v) for k, v in A.items()} | {f"half {k} / half {l}": ("none", (A[k] + A[l]) / 2) for k, l in itertools.combinations(A, 2)}
    old = price(back(h, 3), split)[1] if back(h, 3) in tab else None; tc = a / old if old else None
    s["last half x newest yearly price change"] = ("none", B * tc if tc else B); s["year ago x newest yearly price change"] = ("none", z(Y * tc if Y and tc else None))
    B0, Y0 = B / f, Y / f if Y else None
    close = lambda k: mw(Q(k)[1], h) if k else None; openq = lambda k: mw(Q(k)[0], h) if k else None
    fam = {"earlier": (close(b), avgmw(b, h), close(y1)), "opening": (openq(h), openq(b), openq(y)), "same notice": (avgmw(h, h), avgmw(b, h), avgmw(y, h))}
    for n, (c0, c1, c2) in fam.items():
        L = z(B0 * c0 / c1 if c0 and c1 else None); Yc = z(Y0 * c0 / c2 if Y0 and c0 and c2 else None); Yt = z(Yc * tc if Y0 and c0 and c2 and tc else None)
        s |= {f"last half x capacity ({n})": (n, L), f"year ago x capacity ({n})": (n, Yc), f"year ago x capacity x price change ({n})": (n, Yt), f"half / half of the two ({n})": (n, (L + Yc) / 2), f"last half x capacity / year ago x capacity x price change, half each ({n})": (n, (L + Yt) / 2),
              f"half year ago x capacity / half last half ({n})": (n, (Yc + B) / 2), f"half year ago x capacity / half year ago ({n})": (n, (Yc + z(Y)) / 2), f"half year ago x capacity / half mean of 4 ({n})": (n, (Yc + av[4]) / 2)}
    v = {k: x for k, (_, x) in s.items()}
    if h == "2018H2":
        al = alert * rep["2017H2"][2] - rep["2018H1"][2]
    else: al = None
    return dict(h=h, a=rev(h), ours=sum(x * t.get(p, a) for p, x in o.items()), B=B, s=v, fam={k: x for k, (x, _) in s.items()}, al=al,
                alt={"total x newest average price": tot * a, "total x price of last half": tot * B0 / sum(out(b, split).values())}, on=nd[Q(h)[1]], due=rep[h][0])
C24 = [one(h) for h in H if h >= "2014H2"]; C = [c for c in C24 if not "2020" <= c["h"][:4] <= "2023"]
def err(X, f, how): m = st.mean(c["a"] for c in X); return [abs(f(c) - c["a"]) / (c["a"] if how == "own" else m) * 100 for c in X]
def grade(x, y):
    n = len(x); w = [i < j for i, j in zip(x, y)]; W, L = sum(w), sum(w[-8:]); a, b = st.mean(x), st.mean(y)
    g = "too few" if n < 12 else "worth building" if W >= .7 * n and L >= 5 and a < b else "caution" if a <= .9 * b and W >= .5 * n else "skip"
    if g == "worth building" and not all(W - 1 >= .7 * n and L - k >= 5 for k in (0, 1)): g = "caution (one flip)"
    return g, f"won {W}/{n}, ours {a:.1f}% rival {b:.1f}%, last 8 {L}"
ours = lambda c: c["ours"]
def hardest(X, fams, how, f=ours, show=True, pre=""):
    N = [k for k in X[0]["s"] if X[0]["fam"][k] in fams]
    al = lambda k: (lambda c: c["al"] if c["al"] is not None else c["s"][k])
    k = min([(st.mean(err(X, (lambda c, k=k: c["s"][k]), how)), k, 0) for k in N] + [(st.mean(err(X, al(k), how)), k, 1) for k in N]); r = al(k[1]) if k[2] else (lambda c: c["s"][k[1]])
    g, t = grade(err(X, f, how), err(X, r, how)); 
    if show: print(f"  {pre}[{how}] {g:18} {t} | {k[1]}{' +alert' if k[2] else ''}")
    return g
FAM = {"no capacity at all": ("none",), "capacity already in earlier papers (end of last half)": ("none", "earlier"), "also the opening quarter's notice (April / October)": ("none", "earlier", "opening"), "also the capacity in the notice of the forecast day": ("none", "earlier", "opening", "same notice")}
if __name__ == "__main__":
    print("dates in order:", all(c["on"] < c["due"] for c in C24), "| counted", len(C))
    print("signed miss, ours:", " ".join(f"{c['h']} {(c['ours'] / c['a'] - 1) * 100:+.1f}" for c in C24))
    k = "last half x capacity (same notice)"; print("signed miss, hardest of the study:", " ".join(f"{c['h']} {(c['s'][k] / c['a'] - 1) * 100:+.1f}" for c in C24))
    for nm, F in FAM.items():
        print("\nRIVALS:", nm)
        for how in ("own", "avg"): hardest(C, F, how); hardest(C24, F, how, pre="all 24: "); hardest([c for c in C if c["h"] != "2014H2"], F, how, pre="without 2014H2: ")
        for how in ("own", "avg"): print(f"  leave one out [{how}]:", {c["h"]: g for c in C if (g := hardest([x for x in C if x is not c], F, how, show=False)) != hardest(C, F, how, show=False)} or "never changes")
        for n in C[0]["alt"]:
            for how in ("own", "avg"): hardest(C, F, how, f=lambda c, n=n: c["alt"][n], pre=n + ": ")
    # neighbours of the 2014 input: Qinghai's old 20 MW plant by the yearly output the 2014 paper gives, as a check of how much the miss is ours (needs figures printed later, so never a forecast)
    print("\n2014H2 IF THE 2014 SPLIT WERE KINDER (after the score, explanation only)")
    X = [c for c in C]; best = [dict(c, ours=c["a"]) if c["h"] == "2014H2" else c for c in X]
    for nm, F in FAM.items():
        for how in ("own", "avg"): hardest(best, F, how, pre=f"2014H2 set to a perfect hit, {nm}: ")
    # Kong Sun
    kn = {r["period"]: float(r["ytd"]) for r in R("ks_notices.csv")}; kr = {r["report"]: float(r["ytd"]) for r in R("ks_revenue.csv")}; hf = lambda X, h: X[h] - (X[back(h, 1)] if h[-1] == "2" else 0)
    K = [h for h in H if h >= "2017H2"]; print("\nKONG SUN, signed miss:", " ".join(f"{h} {(hf(kn, h) * kr[back(h, 1)] / kn[back(h, 1)] / hf(kr, h) - 1) * 100:+.1f}" for h in K), "| counted", sum(not "2020" <= h[:4] <= "2023" for h in K))
    o16 = float(R("ks_review.csv")[0]["year_output"]); print(f"first half of 2017, left out by the tester: {(kn['2017H1'] * kr['2016H2'] / o16 / kr['2017H1'] - 1) * 100:+.1f}%, last half-year repeated {(hf(kr, '2016H2') / kr['2017H1'] - 1) * 100:+.1f}% -> 11 counted, still under 12")
    # capacity rivals built only from the half-ends that results papers print (closing capacity of the last half and the one before), and plain ones without any half-and-half mix
    print("\nPLAIN CAPACITY RIVALS, no mixes; 'paper' = closing capacity of the last two half-years only, as printed in results papers")
    def paper(c, w):
        h = c["h"]; b, b2 = back(h, 1), back(h, 2); e = lambda k: mw(Q(k)[1], h) if k else None; c0, c1 = e(b), e(b2)
        return c["B"] if not (c0 and c1) else c["B"] / (scope if h[:4] == "2026" else 1) * c0 / ((c0 + c1) / 2)
    L = {"last half x capacity (paper)": lambda c: paper(c, 0)} | {k: (lambda c, k=k: c["s"][k]) for k in C[0]["s"] if "capacity" in k and "half" not in k.replace("last half x", "")}
    for how in ("own", "avg"):
        for k, f in sorted(L.items(), key=lambda t: st.mean(err(C, t[1], how))): g, t = grade(err(C, ours, how), err(C, f, how)); print(f"  [{how}] {g:18} {t} | {k}")
    # Kong Sun with its printed megawatts (June and December notices): last half-year x growth in average capacity
    kc = {r["period"]: float(r["mw"]) for r in R("ks_mw.csv")}; X = [h for h in K if not "2020" <= h[:4] <= "2023" and h >= "2018H2"]
    a = {h: hf(kr, h) for h in K}; us = [abs(hf(kn, h) * kr[back(h, 1)] / kn[back(h, 1)] / a[h] - 1) * 100 for h in X]
    m = lambda h: (kc[h] + kc[back(h, 1)]) / 2; ri = [abs(hf(kr, back(h, 1)) * m(h) / m(back(h, 1)) / a[h] - 1) * 100 for h in X]; ls = [abs(hf(kr, back(h, 1)) / a[h] - 1) * 100 for h in X]
    print(f"\nKONG SUN with capacity growth, {len(X)} counted half-years from 2018H2: ours {st.mean(us):.1f}%, last half x capacity {st.mean(ri):.1f}%, last half {st.mean(ls):.1f}%; won {sum(i < j for i, j in zip(us, ri))} against capacity")
    # output of 2014 and first half 2015 as the papers print it (the tester wrote that they print none); prices of those reports rebuilt from it. For 2014H2 this was printed only later (August 2015), so that row is no forecast
    P = {}; 
    for r in R("paper_output_review.csv"): P.setdefault(r["half"], {})[r["province"]] = float(r["mwh"])
    base_out = out
    a14, b14 = base_out("2014H1"), base_out("2014H2"); print("\nOUTPUT BY THE TESTER'S OWNERSHIP RULE over output printed in the papers: first half 2014 {:+.0%}, year 2014 {:+.0%}, first half 2015 {:+.0%}".format(sum(a14.values()) / sum(P["2014H1"].values()) - 1, sum((*a14.values(), *b14.values())) / P["2014"]["all"] - 1, sum(base_out("2015H1").values()) / sum(P["2015H1"].values()) - 1))
    def price2(h, split=own):
        if h in ("2014H1", "2015H1"): m = P[h]
        elif h == "2014H2": m = {p: v + (P["2014"]["all"] - sum(P["2014H1"].values())) * b14[p] / sum(b14.values()) for p, v in P["2014H1"].items()}
        else: return price1(h, split)
        k = 1 if h == "2015H1" else fx[h] if h == "2014H1" else (fx[h] + fx[back(h, 1)]) / 2; t = {p: tab[h][p][1] * k for p in m if p in tab[h]}
        return {p: v / m[p] for p, v in t.items()}, sum(t.values()) / sum(m[p] for p in t)
    price1 = price; globals()["price"] = price2; N = [one(h) for h in H if h >= "2014H2"]; C2 = [c for c in N if not "2020" <= c["h"][:4] <= "2023"]
    print("signed miss with those prices:", " ".join(f"{c['h']} {(c['ours'] / c['a'] - 1) * 100:+.1f}" for c in C2[:4]))
    for nm, F in FAM.items():
        for how in ("own", "avg"): hardest(C2, F, how, pre=f"all three rebuilt, {nm}: ")
    C3 = [C[0]] + C2[1:]
    for nm, F in FAM.items():
        for how in ("own", "avg"): hardest(C3, F, how, pre=f"only what was in print, {nm}: ")
    print("\nUPPER BOUND: 2014H2 to 2016H1, the four half-years resting on the ownership rule, all set to a perfect hit")
    Z = [dict(c, ours=c["a"]) if c["h"] <= "2016H1" else c for c in C]
    for nm, F in FAM.items():
        for how in ("own", "avg"): hardest(Z, F, how, pre=f"{nm}: ")

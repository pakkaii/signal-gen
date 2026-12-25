"""Looks made AFTER the first score. None of them changes the verdict. python -I -X utf8 checks.py"""
import csv, importlib.util, os, statistics as st, sys
_s = importlib.util.spec_from_file_location("sc", os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"))
sc = importlib.util.module_from_spec(_s); _s.loader.exec_module(sc)
F, R, PD = sc.load()


def run(lag=None, vals=None):
    out = []
    for k in sorted(F):
        if k - 8 not in F: continue
        try: f, i = sc.forecasts(k, F, R, PD, lag=lag)
        except KeyError: continue
        if i["info"]: continue
        out.append(dict(k=k, p=F[k]["period"], f=f, i=i, a=F[k]["m"], l=F[k - 1]["m"]))
    return out


cnt = lambda X: [r for r in X if not 2020 <= r["k"] // 4 <= 2023]
miss = lambda X, n: st.mean(abs(r["f"][n] - r["a"]) * 100 for r in X)
wins = lambda X, n, h: sum(abs(r["f"][n] - r["a"]) < abs(r["f"][h] - r["a"]) for r in X)
base = cnt(run()); h = min(sc.SIMPLE, key=lambda n: miss(base, n)); n0 = len(base)
print("counted", n0, "hardest", h, round(miss(base, h), 2))


def corr(a, b):
    return st.correlation(a, b)


print("\n1. Stock delay shortened by L months (import prices are agreed some months before arrival)")
for L in (-2, -1.5, -1, -0.5, 0, 0.5, 1, 2, 3, 4):
    X = cnt(run(lag=L)); print(f"  L={L}: main {miss(X,'main'):.2f} won {wins(X,'main',h)}/{n0}; price held {miss(X,'S1_price_held'):.2f} won {wins(X,'S1_price_held',h)}/{n0}")

print("\n2. Does either side see the margin change? correlation with (margin - last margin), counted quarters")
dm = [r["a"] - r["l"] for r in base]
for lab, g in (("rod price now", lambda r: r["i"]["rod_now"]), ("rod price when bought", lambda r: r["i"]["rod_bought"]), ("now minus bought", lambda r: r["i"]["rod_now"] - r["i"]["rod_bought"]), ("drawn wire now", lambda r: r["i"]["wire"])):
    allr = run(); print(f"  {lab:24s} counted {corr([g(r) for r in base], dm):+.2f}; all quarters {corr([g(r) for r in allr], [r['a']-r['l'] for r in allr]):+.2f}")
print(f"  sizes: average change in margin {st.mean(map(abs,dm))*100:.1f} points; forecast change main {st.mean(abs(r['f']['main']-r['l']) for r in base)*100:.1f}")

print("\n3. Tariff left out (customs value only)")
keep = sc.SIG
def rebuild(taxed=True, pooled=False):
    S = {}
    for r in csv.DictReader(open("data/by_country.csv", encoding="utf8")):
        y, m = int(r["year"]), int(r["month"]); v = float(r["value"]) * (1 + (sc.MS.month_rate(r["country"], y, m) if taxed else 0))
        a = S.setdefault((r["product"], r["vintage"], y * 12 + m - 1), {}).setdefault("all" if pooled else r["country"], [0, 0]); a[0] += v; a[1] += float(r["tonnes"])
    return S
for lab, kw in (("no tariff", dict(taxed=False)), ("tariff, all countries in one average", dict(pooled=True))):
    sc.SIG = rebuild(**kw); X = cnt(run()); print(f"  {lab}: main {miss(X,'main'):.2f} won {wins(X,'main',h)}/{n0}; price held {miss(X,'S1_price_held'):.2f}; obvious cost {miss(X,'obvious_cost_now'):.2f}; obvious price {miss(X,'obvious_price_now'):.2f}")
sc.SIG = keep

print("\n4. One quarter left out at a time")
for n in ("main",):
    a = [miss([x for x in base if x is not r], n) for r in base]; b = [miss([x for x in base if x is not r], h) for r in base]
    print(f"  {n}: {min(a):.2f} to {max(a):.2f}; {h}: {min(b):.2f} to {max(b):.2f}; least favourable gap {max(x-y for x,y in zip(a,b)):+.2f}")
big = sorted(base, key=lambda r: -abs(r["f"]["main"] - r["a"]))[:5]
print("  largest misses of main:", ", ".join(f"{r['p']} {100*(r['f']['main']-r['a']):+.1f}" for r in big))

print("\n5. The finance chief's words, 2024 on: direction against last quarter")
W = {r["quarter"]: r["words_say"] for r in csv.DictReader(open("words.csv", encoding="utf8"))}
ok = 0; n = 0; mk = 0
for r in base:
    if r["p"] in W:
        up = r["a"] > r["l"]; n += 1; ok += (W[r["p"]] == "up") == up; mk += (r["f"]["main"] > r["l"]) == up
        print(f"  {r['p']} words {W[r['p']]:4s} main {'up' if r['f']['main']>r['l'] else 'down':4s} actual {'up' if up else 'down':4s} {100*(r['a']-r['l']):+.1f}")
print(f"  words right {ok}/{n}; main right {mk}/{n}")
t = [r for r in base if abs(r["a"] - r["l"]) >= sorted((abs(x["a"] - x["l"]) for x in base), reverse=True)[len(base) // 3 - 1]]
print(f"\n6. Largest third of margin moves ({len(t)}): main {miss(t,'main'):.2f} against {h} {miss(t,h):.2f}, won {wins(t,'main',h)}; direction {sum((r['f']['main']>r['l'])==(r['a']>r['l']) for r in t)}")

print("\n7. Delay head to head: main closer than the same formula without delay in", wins(base, "main", "main_no_delay"), "of", n0)
print("   Main against each simple forecast:", {n: wins(base, "main", n) for n in sc.SIMPLE})
print("\n8. November 2018 and February 2019: preliminary files are gone from the site; with the final files standing in (not in print then)")
for y, m, d in ((2018, 11, "2018-12-30"), (2019, 2, "2019-03-30")):
    mi = y * 12 + m - 1; PD[mi] = d
    for p in ("rod", "wire"): sc.SIG[(p, "prelim", mi)] = sc.SIG[(p, "final", mi)]
X = cnt(run()); print(f"   main {miss(X,'main'):.2f} won {wins(X,'main',h)}/{n0};", ", ".join(f"{r['p']} main {100*r['f']['main']:.1f} actual {100*r['a']:.1f}" for r in X if r["p"] in ("2018Q4", "2019Q1")))
print("\n9. Chance: how often would coin flips win at least that many?")
import math
w = wins(base, "main", h); print(f"   {w} of {n0}: {sum(math.comb(n0,j) for j in range(w,n0+1))/2**n0:.2f}")
d = [abs(r["f"][h] - r["a"]) * 100 - abs(r["f"]["main"] - r["a"]) * 100 for r in base]
print(f"   average gain {st.mean(d):.2f} points, standard error {st.stdev(d)/n0**.5:.2f}")
g = max(base, key=lambda r: abs(r["f"][h] - r["a"]) - abs(r["f"]["main"] - r["a"])); X = [r for r in base if r is not g]
print(f"\n10. Without the quarter that helped most ({g['p']}): main {miss(X,'main'):.2f}, {h} {miss(X,h):.2f}, won {wins(X,'main',h)} of {len(X)}")
print("\n11. Months of stock as the company states them (forward shipments), instead of ours from the accounts")
OWN = {"2023Q4": 3.0, "2024Q1": 2.6, "2024Q2": 2.5, "2024Q3": 3.0, "2024Q4": 2.8, "2025Q1": 2.2, "2025Q2": 2.7, "2025Q3": 3.5, "2025Q4": 3.9, "2026Q1": 3.4, "2026Q2": 3.5}
ours = [F[k]["stock"] / (F[k]["cogs"] / 3) for k in F if F[k]["period"] in OWN]
print(f"   ours averages {st.mean(ours):.1f} months, theirs {st.mean(OWN.values()):.1f}")
Y = [r for r in cnt(run()) if r["p"] >= "2024Q2"]
for k in F:
    if F[k]["period"] in OWN: F[k]["stock"] = OWN[F[k]["period"]] * F[k]["cogs"] / 3
X = [r for r in cnt(run()) if r["p"] >= "2024Q2"]
print(f"   April 2024 on, {len(X)} quarters: theirs {miss(X,'main'):.2f} won {wins(X,'main',h)}; ours {miss(Y,'main'):.2f} won {wins(Y,'main',h)}; last {miss(X,h):.2f}")

"""Checks after the score. Written before the first score was run (its commit shows it), run after it. Nothing here changes the verdict fixed by score.py
unless a stronger rival without the signal turns up; that is then said openly in results.md."""
import itertools, statistics as st, sys
import score as s
sys.stdout.reconfigure(encoding="utf-8")
F, E, ps = s.F, s.E, [p for p in s.MAIN14 if p in s.F]; back = s.back
base = {w: s.rivals(ps, w)[0][1] for w in "ab"}
print("hardest named:", base)

print("\n1. wins that must flip before the verdict falls")
for k in range(0, 5): print("  flipped", k, s.low(s.judge(ps, flip=k)))

print("\n2. two halves left out, hardest picked again")
c = {}
for x in itertools.combinations(ps, 2): v = s.low(s.judge([p for p in ps if p not in x])); c[v] = c.get(v, 0) + 1
print("  ", c)

print("\n3. rivals not named beforehand (none uses the monthly table)")
L = lambda p, i: E[back(p, i)]
new = {"median3": lambda p: st.median(L(p, i) for i in (1, 2, 3)), "median4": lambda p: st.median(L(p, i) for i in (1, 2, 3, 4)), "avg5": lambda p: sum(L(p, i) for i in range(1, 6)) / 5, "avg7": lambda p: sum(L(p, i) for i in range(1, 8)) / 7,
       "third last, year ago, avg4": lambda p: (L(p, 1) + L(p, 2) + F[p]["r_avg4"]) / 3, "two thirds last, one third avg4": lambda p: (2 * L(p, 1) + F[p]["r_avg4"]) / 3, "one third last, two thirds avg4": lambda p: (L(p, 1) + 2 * F[p]["r_avg4"]) / 3,
       "half season3 half avg4": lambda p: (F[p]["r_season3"] + F[p]["r_avg4"]) / 2, "half season2 half avg4": lambda p: (F[p]["r_season2"] + F[p]["r_avg4"]) / 2, "last half + usual step of 2 years": lambda p: L(p, 1) + (L(p, 2) - L(p, 3) + L(p, 4) - L(p, 5)) / 2,
       "last half + 2% a half": lambda p: L(p, 1) * 1.02, "avg4 + 2 years' growth": lambda p: F[p]["r_avg4"] * (sum(L(p, i) for i in (1, 2)) / sum(L(p, i) for i in (3, 4)))}
for w in (.25, .75):
    for a, b in itertools.combinations(("r_last_half", "r_year_ago", "r_avg4", "r_avg6", "r_avg8", "r_season2", "r_season3", "r_ya_price", "r_last_price"), 2): new[f"{w:.0%} {a[2:]} + {1-w:.0%} {b[2:]}"] = lambda p, w=w, a=a, b=b: w * F[p][a] + (1 - w) * F[p][b]
g = lambda p: F[p]["guidance"]
for n, f in list(new.items()): new[n + " +g"] = lambda p, f=f: g(p) if g(p) is not None else f(p)
for n, f in new.items():
    for p in ps: F[p]["n_" + n] = f(p)
R = sorted((s.av(ps, "n_" + n, "a"), s.av(ps, "n_" + n, "b"), n) for n in new)
for a, b, n in R[:8]: print(f"   {n:52s} {a:6.2f} {b:6.2f}  MAIN won {s.won(ps, 'n_' + n)}, last 8 {s.won(ps[-8:], 'n_' + n)}  {s.low(s.judge(ps, hard='n_' + n))}")
words = [s.low(s.judge(ps, hard=n)) for n in {k for p in ps for k in F[p] if k.startswith(("r_", "n_"))} if s.av(ps, n, "a") is not None]
print("   verdict against each of", len(words), "rivals:", {w: words.count(w) for w in set(words)})

print("\n4. restated first half: January to June 2017 as 299 (chart of 2018) in place of 301")
def rerun(change):
    old = dict(E); E.update(change); G = {p: s.forecasts(p) for p in F}; f0 = dict(F); F.update(G); r = s.judge(ps); out = (s.low(r), [round(x[5], 2) for x in r], [round(x[6], 2) for x in r], r[0][3], r[0][4]); F.update(f0); E.clear(); E.update(old); return out
print("  ", rerun({"2017H2": 299})); print("   July to December 2016 also as 354:", rerun({"2017H1": 354, "2017H2": 299}))

print("\n5. July to December 2024: the regulator's margin page (carried on, 1.2% under the reported margin) less the year-ago gap and cost change")
f = F["2025H1"]; r = .988 * s.MARG["2025H1"][1] - f["_"][4] - (f["_"][2] or 0); print(f"   that rival misses by {100*(r/E['2025H1']-1):+.1f}%, ours by {100*(f['MAIN']/E['2025H1']-1):+.1f}%")

print("\n6. where the miss comes from, counted halves: margin forecast, and the step from margin to profit")
a = [abs(F[p]["_"][3] - s.MARG[p][1]) for p in ps]; k = [abs((s.MARG[p][1] - F[p]["_"][4] - (F[p]["_"][2] or 0)) - E[p]) for p in ps]; t = [abs(F[p]["MAIN"] - E[p]) for p in ps]
print(f"   average NZ$m: margin {sum(a)/len(a):.1f}, step to profit {sum(k)/len(k):.1f}, together {sum(t)/len(t):.1f}")
print("   signs of our misses in order:", "".join("+" if F[p]["MAIN"] > E[p] else "-" for p in ps))
print("\n7. direction against last half and year ago, right side called:", sum((F[p]["MAIN"] > L(p, 1)) == (E[p] > L(p, 1)) for p in ps), sum((F[p]["MAIN"] > L(p, 2)) == (E[p] > L(p, 2)) for p in ps), "of", len(ps))
print("8. lead in days:", sorted((s.REP[p] - F[p]["_"][0]).days for p in ps))
big = sorted(ps, key=lambda p: -abs(E[p] / L(p, 1) - 1))[:5]; print("9. five halves with the largest move from the half before:", {w: (round(s.av(big, 'MAIN', w), 2), round(s.av(big, base[w], w), 2)) for w in "ab"}, "won", s.won(big, base["a"]))

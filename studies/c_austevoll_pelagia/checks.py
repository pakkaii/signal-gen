"""Later checks, written before the first score was run. None of them changes the verdict."""
import statistics as st
import score as S
C = [r for r in S.cases() if S.out23(r["q"])]
avg = st.mean(r["a"] for r in C)
print("1. which way ours misses, mean, % of the average quarter:", f"{st.mean(r['ours'] - r['a'] for r in C) / avg:+.1%}")
for lo, hi in ((.05, "5%"), (.1, "10%"), (.2, "20%")): print("   within", hi, "of the figure:", sum(abs(r["ours"] - r["a"]) <= lo * r["a"] for r in C), "of", len(C))
print("   worst five:", ", ".join(f"{S.qs(r['q'])} {(r['ours'] / r['a'] - 1):+.0%}" for r in sorted(C, key=lambda r: -abs(r["ours"] - r["a"]))[:5]))
u = [(r["a"] - r["simple"]["year ago"], r["ours"] - r["simple"]["year ago"]) for r in C]
print("2. direction against a year ago right:", sum(a * b > 0 for a, b in u), "of", sum(a != 0 for a, b in u))
v = [(r["a"] - r["simple"]["estimate less reported, split by seasons of 1 year(s), else year ago"], r["ours"] - r["simple"]["estimate less reported, split by seasons of 1 year(s), else year ago"]) for r in C]
print("   right side of Austevoll's own estimate split by season:", sum(a * b > 0 for a, b in v), "of", len(v))
print("3. seasons of the reported/landed ratio, first and last year with data left out of the text: spread of the four-quarter ratio, lowest and highest:", end=" ")
z = [r["ours"] / S.LAN[r["q"]]["own"] for r in S.cases()]; print(f"{min(z):.2f} to {max(z):.2f}")
q = S.qi("2017Q2"); old = S.REP[q]
import datetime as dt
print("4. April to June 2017 as raised later (59), used only from forecasts after 27 February 2018 on:")
keep = {r["q"]: r for r in C}
S.REP[q] = (59.0, old[1]); D2 = {r["q"]: r for r in S.cases() if S.out23(r["q"])}; S.REP[q] = old
S.table([D2[k] if k >= S.qi("2018Q1") else keep[k] for k in keep], "raised figure as base")
print("5. one more win flipped is in the scorer's 'held at caution'. Pairs of quarters left out:")
from itertools import combinations
V = S.table(C, "", quiet=True); n = {}
for a, b in combinations(range(len(C)), 2):
    g = S.table([r for i, r in enumerate(C) if i not in (a, b)], "", quiet=True); n[g] = n.get(g, 0) + 1
print("  ", V, "->", n)
print("6. each rival as the judge (both measures, lower grade):"); n = {}
for k in C[-1]["simple"]:
    g = S.table([dict(r, simple={k: r["simple"][k]}) for r in C], "", quiet=True); n.setdefault(g, []).append(k)
for g, k in n.items(): print("  ", g, len(k), "" if g == "worth building" else k)
print("7. only the unseen part before 2020 is listed in the scorer; lead without the ten days:", sorted({r["lead"] + 10 for r in C})[:1], "days from quarter's end to the report at the least")

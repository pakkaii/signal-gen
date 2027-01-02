"""Checks after the first score (written before it, run after it). Averages only; no quarter is named. data/gwh.csv (local): the company's printed output by quarter."""
import csv, sys
import score as s
sys.stdout.reconfigure(encoding="utf-8"); mean = s.mean; rows = s.build(); K = [r for r in rows if r["ok"] and not r["mid"]]
m0 = lambda F: 100 * mean([abs(F(r) - r["act"]) / r["act"] for r in K]); m1 = lambda F: 100 * sum(abs(F(r) - r["act"]) for r in K) / sum(r["act"] for r in K)
O = lambda r: r["f"]["OURS"]
def again(**k):
    """main form with other settings of the river step"""
    return lambda r: s.REV[r["h"] - 4][0] * s.V(r["h"], **k) / s.V(r["h"] - 4, **k)
print("main form", f"{m0(O):.1f} {m1(O):.1f}")
for sh in (.80, .84, .868, .90, .95): print(f"  area share {sh}: {m0(again(s=sh)):.1f} {m1(again(s=sh)):.1f}")
w = s.work; d = s.dt.date
s.work = lambda x: 0. if d(2025, 4, 1) <= x <= d(2025, 9, 30) else w(x); s.MEMO.clear(); print(f"  Flatenfoss also out from April to September 2025: {m0(again()):.1f} {m1(again()):.1f}"); s.work = w; s.MEMO.clear()
G = {s.ix(r["quarter"]): float(r["gwh"]) for r in s.rd("data/gwh.csv")}
g = [q for q in G]; e = [s.E(q) for q in g]; a = [G[q] for q in g]; ma, me = mean(a), mean(e)
cor = sum((x - ma) * (y - me) for x, y in zip(a, e)) / (sum((x - ma) ** 2 for x in a) * sum((y - me) ** 2 for y in e)) ** .5
print(f"our energy against the company's printed output, {len(g)} quarters: level {100 * me / ma:.0f}%, average gap {100 * mean([abs(y / x - 1) for x, y in zip(a, e)]):.1f}%, after taking out the level {100 * mean([abs(y / x * ma / me - 1) for x, y in zip(a, e)]):.1f}%, correlation {cor:.2f}")
T = [r for r in K if r["h"] in G and r["h"] - 4 in G]; F = lambda r: s.REV[r["h"] - 4][0] * G[r["h"]] * s.P(r["h"]) / (G[r["h"] - 4] * s.P(r["h"] - 4)); t = lambda F: 100 * mean([abs(F(r) - r["act"]) / r["act"] for r in T])
print(f"if the company's own output were known in advance ({len(T)} quarters): output x price on a year ago {t(F):.1f}%, ours {t(O):.1f}%, year ago x price {t(lambda r: r['f']['B4 price alone']):.1f}%")
k = {r["h"]: s.REV[r["h"]][0] / s.V(r["h"]) for r in K}; c = mean(k.values()); print(f"revenue / value of the river: average {c:.2f}, average distance from it {100 * mean([abs(v / c - 1) for v in k.values()]):.1f}%; before 2020 {mean([v for h, v in k.items() if h < 8080]):.2f}, from 2024 {mean([v for h, v in k.items() if h > 8095]):.2f}")
ch = sorted(K, key=lambda r: abs(s.E(r["h"]) / s.E(r["h"] - 4) - 1)); n = len(K) // 2
for lab, Q in (("half with the smaller change in water", ch[:n]), ("half with the larger change in water", ch[n:])):
    f = lambda F: 100 * mean([abs(F(r) - r["act"]) / r["act"] for r in Q]); print(f"  {lab}: ours {f(O):.1f}%, year ago x price {f(lambda r: r['f']['B4 price alone']):.1f}%, year ago {f(lambda r: r['r'][('year ago', 'as it is')]):.1f}%")
up = lambda F: sum((F(r) > s.REV[r["h"] - 4][0]) == (r["act"] > s.REV[r["h"] - 4][0]) for r in K); print("up or down on a year ago: ours right", up(O), "of", len(K), "| price alone", up(lambda r: r["f"]["B4 price alone"]))

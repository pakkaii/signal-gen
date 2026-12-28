"""Later checks, written before the first score was run. None of them can change the verdict words.
Run: python -X utf8 checks.py > checks.txt"""
import statistics as st, io, contextlib
import score as S
from score import qi, qs, F, COUNT, ACT, I, misses, grade
pc = lambda x: f"{st.mean(x):.1f}%"
print("1. Fourth quarters apart from the rest")
for t, ks in (("fourth quarters", [q for q in COUNT if q % 4 == 3]), ("the other quarters", [q for q in COUNT if q % 4 != 3])):
    grade("   reading 1, " + t, ks, ["A"], show=0); grade("   reading 2, " + t, ks, ["A", "C"], show=0)
print("\n2. Without the first four quarters, whose slippage had fewer than four calendars behind it")
ks = [q for q in COUNT if q >= qi("2017Q3")]
grade("   reading 1", ks, ["A"], show=0); grade("   reading 2", ks, ["A", "C"], show=0)
print("\n3. Which way we miss (minus = forecast too low), % of the quarter")
sg = {q: (F[q]["ours"] / ACT[q] - 1) * 100 for q in COUNT}
print("   average", round(st.mean(sg.values()), 1), "| 2016 to 2019", round(st.mean(v for q, v in sg.items() if q < qi("2020Q1")), 1), "| 2024 on", round(st.mean(v for q, v in sg.items() if q > qi("2020Q1")), 1))
print("   five largest:", ", ".join(f"{qs(q)} {v:+.0f}%" for q, v in sorted(sg.items(), key=lambda x: -abs(x[1]))[:5]))
print("\n4. Every named rival, miss by measure 1 and 2, and quarters we win")
o = misses(COUNT, lambda f: f["ours"], 1)
rows = []
for g in "ACB":
    for a in F[COUNT[0]][g]:
        e1, e2 = (misses(COUNT, lambda f: f[g][a], h) for h in (1, 2)); rows.append((st.mean(e1), g, a, st.mean(e2), sum(x < y for x, y in zip(o, e1))))
for m, g, a, m2, w in sorted(rows): print(f"   {g}  {m:5.1f}  {m2:5.1f}  {w:2d}  {a}")
print("\n5. Rivals nobody named: the average of all rivals without the calendar; of the best five by measure 1; half our forecast and half each")
def extra(nm, fn):
    e1, e2 = [abs(fn(q) - ACT[q]) / st.mean(ACT[x] for x in COUNT) * 100 for q in COUNT], [abs(fn(q) / ACT[q] - 1) * 100 for q in COUNT]
    print(f"   {nm}: {pc(e1)} / {pc(e2)}, we win {sum(x < y for x, y in zip(o, e1))} of {len(COUNT)}, last 8 {sum(x < y for x, y in list(zip(o, e1))[-8:])}")
top = [a for _, g, a, _, _ in sorted(rows) if g == "A"][:5]
extra("average of all without calendar", lambda q: st.mean(F[q]["A"].values()))
extra("middle of all without calendar", lambda q: st.median(F[q]["A"].values()))
extra("average of the best five (picked in hindsight)", lambda q: st.mean(F[q]["A"][a] for a in top))
extra("average of all simple calendar forms", lambda q: st.mean(F[q]["C"].values()))
print("\n6. Without Germany: sales outside Germany, 2016 to 2019 and 2024 (sales by country under IFRS end there)")
G = {}
for sc, T in I["country"].items(): G.update({(sc, qi(q)): v["sales"] for q, v in T["Germany"].items()})
def tab(q): return ("old", "A" if q <= qi("2018Q4") else "B") if q < qi("2020Q1") else ("new", "C")
def rx(q):
    e, sc = tab(q); return I["revenue"][e][qs(q)] - G[(sc, q)] if (sc, q) in G and qs(q) in I["revenue"][e] else None
def Xx(q):
    c = I["calendar"].get(qs(q))
    if not c: return None
    alln = sum(c["cons"].values()) + sum(c["inv"].values()); t = 0
    for kd in ("cons", "inv"):
        n = sum(c[kd].values())
        if not n: continue
        sh = min(1, c["sold_" + kd] / n) if c.get("sold_" + kd) is not None else min(1, c["sold_all"] / alln)
        for cc, h in c[kd].items():
            if cc == "Germany" or not h: continue
            if cc == "ALL":
                w = c["inv_weights"]; t += sh * h * sum(w[k] * S.value(q, "inv", k) for k in w if k != "Germany") / sum(w.values())
            else: t += sh * h * S.value(q, kd, cc)
    return t
W, win1, win2 = [], 0, 0
for q in [q for q in COUNT if q <= qi("2024Q4")]:
    ps = [p for p in S.past(q) if rx(p) is not None and Xx(p)]
    m = 4 - len(ps); a = st.mean(Xx(p) for p in ps)
    f = Xx(q) * (sum(rx(p) for p in ps) + m * a) / (sum(Xx(p) for p in ps) + m * a)
    r = [rx(q - i) for i in range(1, 9)]
    riv = {"year ago": r[3], "average of 4": st.mean(r[:4]), "same quarter, 2 years": st.mean((r[3], r[7])), "half year ago, half average of 4": (r[3] + st.mean(r[:4])) / 2, "year ago x growth of last 4": r[3] * sum(r[:4]) / sum(r[4:8])}
    W.append((q, f, rx(q), riv))
b = st.mean(x[2] for x in W); mine = [abs(f - y) / b * 100 for _, f, y, _ in W]
for nm in W[0][3]:
    e = [abs(v[nm] - y) / b * 100 for _, _, y, v in W]; print(f"   {nm}: {pc(e)}; ours {pc(mine)}, we win {sum(x < y for x, y in zip(mine, e))} of {len(W)}")

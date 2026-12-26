"""Independent review, 26 December 2026. Own code, written from frozen_choices.json; imports nothing from score.py.
Reads the workbook and the central bank files directly (data/, local). Prints totals only. Nothing here can raise the verdict."""
import csv, itertools, json, math, pathlib, re, statistics as st, sys, openpyxl
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
wb = openpyxl.load_workbook(D / "serie.xlsx", data_only=True)
# quarters are numbered 4*year+quarter-1
def n(y, k): return 4 * y + k - 1
def name(i): return f"{i // 4}Q{i % 4 + 1}"
rev = {}
for c in wb["Auto"].iter_cols(min_col=3):
    h = str(c[4].value or "")
    if re.fullmatch(r"[1-4]T\d\d", h): rev[n(2000 + int(h[2:]), int(h[0]))] = float(c[10].value)
assert wb["Auto"].cell(11, 2).value.startswith("Receita l")
def sgs(f): return {(int(r["data"][6:]), int(r["data"][3:5])): float(r["valor"]) for r in json.loads((D / f).read_text())}
cars, vans, exps, ipca = sgs("sgs_7384.json"), sgs("sgs_7385.json"), sgs("sgs_1380.json"), sgs("review/ipca.json")
def ms(i, k=3): return [(i // 4, 3 * (i % 4) + 1 + j) for j in range(k)]
def cnt(i, k=3): return sum(s[m] for s in (cars, vans, exps) for m in ms(i, k))
dz = {(int(r["month"][:4]), int(r["month"][5:])): float(r["price"]) for r in csv.DictReader(open(H / "diesel.csv"))}
def diesel(i): v = [dz[m] for m in ms(i) if m in dz]; return sum(v) / len(v) if v else None
lev = {}; x = 1.0
for m in sorted(ipca): x *= 1 + ipca[m] / 100; lev[m] = x
def cpi(i): return sum(lev[m] for m in ms(i)) / 3      # December's figure is out about 10 January
ALL = list(range(n(2013, 2), n(2026, 3) + 1)); Q = [i for i in ALL if not 2020 <= i // 4 <= 2023]
def err(i, f): return abs(f / rev[i] - 1) * 100
def main(i): return rev[i - 4] * cnt(i) / cnt(i - 4) * (rev[i - 1] / cnt(i - 1)) / (rev[i - 5] / cnt(i - 5))
def word(w, t, l8, a, b): return "too few" if t < 12 else "worth building" if w / t >= .7 and l8 >= 5 and a < b else "caution" if a <= .9 * b and w / t >= .5 else "skip"
def comp(f, S=Q, g=main):
    o, r = [err(i, g(i)) for i in S], [err(i, f(i)) for i in S]; w = [a < b for a, b in zip(o, r)]
    return sum(o) / len(S), sum(r) / len(S), sum(w), len(S), sum(w[-8:])
def show(t, f, S=Q, g=main): a, b, w, t2, l = comp(f, S, g); print(f"  {t:60s} ours {a:5.2f} rival {b:5.2f}  won {w}/{t2}  last 8: {l}  {word(w, t2, l, a, b)}")
grow = lambda i, k=1: rev[i - k] / rev[i - k - 4]
def dstep(i): v = [diesel(j) for j in (i, i - 1, i - 4, i - 5)]; return v[0] / v[1] / (v[2] / v[3]) if all(v) else 1
def A3(i): return rev[i - 4] * grow(i)
def A13(i, w=.35): return A3(i) * dstep(i) ** w
def gm(v): return math.exp(sum(map(math.log, v)) / len(v))
def season(i, y=3): return gm([rev[i - 4 * k] / rev[i - 4 * k - 1] for k in range(1, y + 1) if i - 4 * k - 1 in rev])
def A4(i): return rev[i - 1] * season(i)
print("1. REBUILD\n  counted:", len(Q), name(Q[0]), "to", name(Q[-1]), "| frozen says 27 + 11 = 38")
for t, f in (("A3 year ago x latest growth", A3), ("A4 last quarter x usual season", A4), ("A13 A3 with diesel 0.35", A13)): show(t, f)
bad = [r["quarter"] for r in csv.DictReader(open(D / "revenue.csv")) if abs(float(r["first"]) - rev[n(int(r["quarter"][:4]), int(r["quarter"][5]))]) > .01]
print("  revenue.csv against the workbook, differences:", bad)
print("  counts.csv against the central bank files, differences:", sum(any(abs(float(r[k]) - s[(int(r["month"][:4]), int(r["month"][5:]))]) > .5 for k, s in (("cars", cars), ("light_vans", vans), ("exports", exps))) for r in csv.DictReader(open(H / "counts.csv"))))
print("\n2. HARDER RIVALS WITHOUT CAR COUNTS (all after the score)")
R = {"A3": A3, "A4": A4, "A13": A13}
def avail(i, k): return [j for j in range(1, k + 1) if i - j - 4 in rev]
def mg(i, k): return gm([grow(i, j) for j in avail(i, k)])
for k in (2, 3, 4, 6): R[f"year ago x average growth of last {k}"] = lambda i, k=k: rev[i - 4] * mg(i, k)
R["year ago + last quarter's yearly gap in reais"] = lambda i: rev[i - 4] + rev[i - 1] - rev[i - 5]
R["same gap, grown with diesel"] = lambda i: (rev[i - 4] + rev[i - 1] - rev[i - 5]) * dstep(i) ** .35
R["A3 less last quarter's own miss, half"] = lambda i: A3(i) * ((rev[i - 1] / A3(i - 1)) ** .5 if i - 6 in rev else 1)
R["growth trend: latest growth plus half its last change"] = lambda i: rev[i - 4] * (grow(i) + ((grow(i) - grow(i, 2)) / 2 if i - 6 in rev else 0))
def sea(i, j):   # season index for quarter i-j seen from year of i, earlier full years only
    y = i // 4; k = (i - j) % 4; v = [rev[4 * a + k] / (sum(rev[4 * a + b] for b in range(4)) / 4) for a in range(y - 3, y) if 4 * a in rev and 4 * a + 3 < i]
    return sum(v) / len(v)
for k in (3, 4, 6):
    R[f"plain average of last {k}"] = lambda i, k=k: sum(rev[i - j] for j in range(1, k + 1) if i - j in rev) / sum(i - j in rev for j in range(1, k + 1))
    R[f"season-adjusted average of last {k}"] = lambda i, k=k: sea(i, 0) * st.mean(rev[i - j] / sea(i, j) for j in range(1, k + 1) if i - j in rev)
    R[f"season-adjusted average of last {k}, today's prices"] = lambda i, k=k: sea(i, 0) * st.mean(rev[i - j] / sea(i, j) * cpi(i) / cpi(i - j) for j in range(1, k + 1) if i - j in rev)
R["season-adjusted last quarter"] = lambda i: rev[i - 1] / sea(i, 1) * sea(i, 0)
R["season-adjusted last quarter with inflation"] = lambda i: rev[i - 1] / sea(i, 1) * sea(i, 0) * cpi(i) / cpi(i - 1)
R["year ago x inflation"] = lambda i: rev[i - 4] * cpi(i) / cpi(i - 4)
R["A3 with change in inflation"] = lambda i: A3(i) * cpi(i) / cpi(i - 4) / (cpi(i - 1) / cpi(i - 5))
R["A3 half way back to inflation"] = lambda i: rev[i - 4] * (grow(i) + cpi(i) / cpi(i - 4)) / 2
R["A3 a quarter of the way back to inflation"] = lambda i: rev[i - 4] * (3 * grow(i) + cpi(i) / cpi(i - 4)) / 4
R["A4 with diesel 0.35"] = lambda i: A4(i) * ((diesel(i) / diesel(i - 1)) ** .35 if diesel(i - 1) else 1)
R["average of A13 and A4 with diesel"] = lambda i: (A13(i) + R["A4 with diesel 0.35"](i)) / 2
R["average of A13 and season-adjusted last quarter"] = lambda i: (A13(i) + R["season-adjusted last quarter"](i)) / 2
for t in sorted(R, key=lambda t: comp(R[t])[1]): show(t, R[t])
E3 = {t: {i: R[t](i) for i in Q} for t in R}; P = []
for k in (2, 3):
    for c in itertools.combinations(R, k):
        P.append((sum(err(i, sum(E3[t][i] for t in c) / k) for i in Q) / len(Q), c))
P.sort(key=lambda z: z[0]); print(f"  best averages of two or three of these {len(R)} ({len(P)} tried):")
for a, c in P[:4]: show(" + ".join(c)[:60], lambda i: sum(E3[t][i] for t in c) / len(c))
W = [(comp(lambda i: sum(E3[t][i] for t in c) / len(c))[2], a, c) for a, c in P if a < 9.5]; W.sort(key=lambda z: z[0]); m = W[0]; print("  fewest wins for ours against any with a miss under 9.5:", m[0], "of 38, rival miss", round(m[1], 2), " + ".join(m[2]))
print("  oracle check: diesel weight best in hindsight:", min((round(comp(lambda i: A13(i, w / 20))[1], 2), w / 20) for w in range(0, 31)), "| rival must reach", round(comp(A13)[0] / .9, 2), "for skip")
print("\n3. THE FORMULA CHOICE")
for t, S in (("2013 to 2017", [i for i in Q if i // 4 < 2018]), ("2013 to 2016 (no quarter of the look)", [i for i in Q if i // 4 < 2017]), ("2018 and 2019", [i for i in Q if i // 4 in (2018, 2019)]), ("2024 on", [i for i in Q if i // 4 > 2023]), ("2018, 2019, 2024 on", [i for i in Q if i // 4 > 2017])): show("main, " + t, A13, S)
b3 = lambda i: rev[i - 1] * cnt(i) / cnt(i - 1)
show("the checker's own main formula (last quarter x change in cars)", A13, Q, b3); show("  same, 2013 to 2017", A13, [i for i in Q if i // 4 < 2018], b3)
print("\n4. TIMING AND THE COUNT")
def main2(i): c = lambda j: cnt(j, 2); return rev[i - 4] * c(i) / c(i - 4) * (rev[i - 1] / cnt(i - 1)) / (rev[i - 5] / cnt(i - 5))
show("first two months of the quarter only", A13, Q, main2)
def shock(s):
    def f(i): return rev[i - 4] * (cnt(i) * s) / cnt(i - 4) * (rev[i - 1] / cnt(i - 1)) / (rev[i - 5] / cnt(i - 5))
    return f
show("count first printed 1% too low every time", A13, Q, shock(.99)); show("count first printed 1% too high every time", A13, Q, shock(1.01))
FP = {(2013, 12): 40267, (2016, 12): 62941, (2018, 12): 31709, (2019, 12): 29000}      # makers' January letters 332, 368, 392, 404 (the last rounded there)
print("  December exports, first print against today:", ", ".join(f"{y}: {exps[(y, m)] / v - 1:+.1%} (whole quarter's count {(exps[(y, m)] - v) / cnt(n(y, 4)):+.2%})" for (y, m), v in FP.items()))
print("\n5. HOW FRAGILE")
a, b, w, t, l = comp(A13)
for k in range(0, 10): print(f"  {k} wins flipped: {w - k}/{t} = {(w - k) / t:.1%}", word(w - k, t, max(0, l - k), a, b)) if k < 3 or k > 7 else None
v = [(name(q), comp(A13, [i for i in Q if i != q])) for q in Q]; print("  one quarter removed: words", {word(x[2], x[3], x[4], x[0], x[1]) for _, x in v}, "| wins from", min(x[2] / x[3] for _, x in v).__format__(".1%"), "| ours", round(min(x[0] for _, x in v), 2), "to", round(max(x[0] for _, x in v), 2), "| rival", round(min(x[1] for _, x in v), 2), "to", round(max(x[1] for _, x in v), 2))
two = [comp(A13, [i for i in Q if i not in p]) for p in itertools.combinations(Q, 2)]; print("  two quarters removed:", {z: sum(word(x[2], x[3], x[4], x[0], x[1]) == z for x in two) for z in ("worth building", "caution", "skip")})
show("without Q2 to Q4 2013 (2012 bases)", A13, [i for i in Q if i // 4 > 2013]); show("without Q2 2013 to Q1 2014 (any 2012 figure used)", A13, [i for i in Q if i > n(2014, 1)])
S = [i for i in Q if i // 4 > 2017]; a, b, w, t, l = comp(A13, S); print("  the 19 on Quartr:", word(w, t, l, a, b), "| one flipped", word(w - 1, t, l - 1, a, b), "| two", word(w - 2, t, l - 2, a, b), "| three", word(w - 3, t, l - 3, a, b), "| one removed:", {word(x[2], x[3], x[4], x[0], x[1]) for x in (comp(A13, [i for i in S if i != q]) for q in S)})
print("  narrow calls (gap under 0.5 points):", [(name(i), "ours" if err(i, main(i)) < err(i, A13(i)) else "rival") for i in Q if abs(err(i, main(i)) - err(i, A13(i))) < .5])
print("\n6. GRADE B"); b6 = lambda i: (main(i) + b3(i)) / 2
show("against the average of main and B3", b6); show("against B3", b3); show("B6 against the hardest rival", A13, Q, b6)

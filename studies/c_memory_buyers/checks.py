"""checks.py: looks taken AFTER the first score. None of them can change the verdict."""
import importlib.util, math, pathlib, random, sys
H = pathlib.Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location("score", H / "score.py"); s = importlib.util.module_from_spec(sp); sp.loader.exec_module(s)
S = s.Signal(s.load_index()); M = s.load_margins(); R = s.build(M, S)
rows = s.forecasts(R, "lenovo"); z = s.counted(rows, "lenovo")
ab = lambda r, k: abs(r[k] - r["g"])
moved = [r for r in z if r["b"] > 0]
print(f"1. Lenovo: our forecast differs from last quarter in {len(moved)} of {len(z)} counted quarters; there we won {s.wins(moved,'main','last')} and missed by {s.miss(moved,'main'):.3f} against {s.miss(moved,'last'):.3f}")

print("\n2. Straight line through all quarters (slope in margin points per 10% (log) memory rise; needs to be NEGATIVE for the idea; t = slope / its error)")
def line(q, f, dy="dy"):
    v = [(f(r), r[dy]) for r in q if f(r) is not None and r.get(dy) is not None]
    n = len(v); mx = sum(a for a, b in v) / n; my = sum(b for a, b in v) / n
    sxx = sum((a - mx) ** 2 for a, b in v); b1 = sum((a - mx) * (b - my) for a, b in v) / sxx
    res = sum((b - my - b1 * (a - mx)) ** 2 for a, b in v) / (n - 2); syy = sum((b - my) ** 2 for a, b in v)
    return f"{10*b1:+.2f} (t {b1/math.sqrt(res/sxx):+.1f}, correlation {b1*math.sqrt(sxx/syy):+.2f}, n {n})"
for c in ("lenovo", "hp", "xiaomi"):
    q = [r for r in R.values() if r["c"] == c and (c, r["e"]) not in s.EXCL]
    for name, sub in (("all", q), ("before 2020", [r for r in q if r["e"] < 202001]), ("2024 on", [r for r in q if r["e"] >= 202401])):
        print(f"  {c:7s} {name:12s} one and two quarters back: {line(sub, lambda r: r['x'])}; " + "; ".join(f"lag {k}: {line(sub, lambda r, k=k: r['d'][k])[:14]}" for k in range(4)))
print("  Change on a year ago against the memory change over the four quarters ending one quarter back (takes out the season):")
for c in ("lenovo", "hp", "xiaomi"):
    q = [dict(r, yy=None if r["year_ago"] is None else r["g"] - r["year_ago"], m4=None if None in r["d"][1:5] else sum(r["d"][1:5])) for r in R.values() if r["c"] == c]
    print(f"  {c:7s} {line(q, lambda r: r['m4'], 'yy')}")

print("\n3. Same rule without the floor at zero (slope of any sign), and with other lags, Lenovo counted quarters; last quarter misses by %.3f" % s.miss(z, "last"))
def alt(f, floor):
    out = []
    for r in z:
        old = [(f(o), o["dy"]) for o in rows if o["e"] < r["e"] and o["rel"] <= r["relp"] and ("lenovo", o["e"]) not in s.EXCL and f(o) is not None]
        b = s.slope(old); b = min(b, 0) if floor else b
        out.append(dict(r, alt=r["last"] + b * f(r)))
    return f"miss {s.miss(out,'alt'):.3f}, won {s.wins(out,'alt','last')} of {len(out)}"
for name, f in [("one and two back", lambda r: r["x"])] + [(f"lag {k} only", lambda r, k=k: r["d"][k]) for k in range(4)]:
    print(f"  {name:17s} floor: {alt(f, True)}; no floor: {alt(f, False)}")

print("\n4. Whole verdict rule with each counted quarter left out in turn:")
print("  Lenovo:", {v: sum(s.verdict(z[:i] + z[i + 1:])[0] == v for i in range(len(z))) for v in ("worth building", "build with caution", "skip")})
for c in ("hp", "xiaomi"):
    q = s.counted(s.forecasts(R, c, shared=True), c)
    print(f"  {c}:", {v: sum(s.verdict(q[:i] + q[i + 1:])[0] == v for i in range(len(q))) for v in ("worth building", "build with caution", "skip")})

print("\n5. Random noise in the monthly index (first prints differ from today's figures); 200 trials each, Lenovo:")
D0 = s.load_index()
for sd in (0.02, 0.05):
    random.seed(7); w, m, sk = [], [], 0
    for _ in range(200):
        D = {c: {k: v * math.exp(random.gauss(0, sd)) for k, v in q.items()} for c, q in D0.items()}
        zz = s.counted(s.forecasts(s.build(M, s.Signal(D)), "lenovo"), "lenovo")
        w.append(s.wins(zz, "main", "last")); m.append(s.miss(zz, "main")); sk += s.verdict(zz)[0] == "skip"
    print(f"  noise {sd:.0%}: wins {min(w)} to {max(w)}, miss {min(m):.3f} to {max(m):.3f}, skip in {sk} of 200")

print("\n6. Memory price surges and slumps in the quarterly index (2020 base): turn = 10% back from the peak; surge = 25% or more up from the low")
b = S.D["PRCG20_2500850005"]; q = []
for y in range(2005, 2027):
    for k in (3, 6, 9, 12):
        v = [b.get(y * 100 + k - j) for j in range(3)]
        if None not in v: q.append((y * 100 + k, sum(v) / 3))
lo = hi = q[0]; up = False; ev = []
for e, v in q:
    if up:
        if v > hi[1]: hi = (e, v)
        if v < 0.9 * hi[1]: ev.append((lo[0], hi[0], hi[1] / lo[1] - 1)); up = False; lo = (e, v)
    else:
        if v < lo[1]: lo = (e, v)
        if v >= 1.25 * lo[1]: up = True; hi = (e, v)
if up: ev.append((lo[0], hi[0], hi[1] / lo[1] - 1))
for a in ev: print(f"  {a[0]} to {a[1]}: +{a[2]:.0%}")

print("\n7. Same-quarter margin moves in the 2025-26 surge (first print, points):")
for c, a, e in (("lenovo", 202509, 202609), ("hp", 202507, 202610), ("xiaomi", 202506, 202609)):
    print(f"  {c}: {M[c][a]['g']:.1f} ({a}) to {M[c][e]['g']:.1f} ({e})")

print("\n8. Days from the forecast day (day after last quarter's results) to the results, Lenovo counted quarters:")
from datetime import date
g = sorted((date.fromisoformat(r["rel"]) - date.fromisoformat(r["relp"])).days - 1 for r in z)
print(f"  shortest {g[0]}, middle {g[len(g)//2]}, longest {g[-1]}")

print("\n9. First print against today's figure, import group 'Electric and electronic products', contract currency, monthly change in % (the memory item itself has no first prints)")
import csv, re
import pypdfium2
G = {}
for r in csv.reader(open(H / "data/boj/group.csv", encoding="utf-8-sig")):
    if len(r) == 8 and r[0].startswith("PRCG") and r[7] not in ("", "null"): G[int(r[6])] = float(r[7])
def import_row(ym):
    t = [re.sub(r"\s+", " ", p.get_textpage().get_text_range()) for p in pypdfium2.PdfDocument(H / f"data/boj/cgpi{ym % 10000}.pdf")][3]
    m = re.search(r"Electric and electronic products 206\.7 ([-0-9. r]+)", t)      # 206.7 = weight in the import index
    return [float(v) for v in re.findall(r"-?\d+\.\d", m.group(1))]                 # index, before, change, before, CONTRACT change, year, before, CONTRACT year
gaps = []
for ym in (202407, 202410, 202509, 202512, 202601, 202602, 202604, 202607):
    v = import_row(ym); now = 100 * (G[ym] / G[s.back(ym, 1)] - 1); gaps.append(now - v[4])
    print(f"  {ym}: first {v[4]:+.1f}, today {now:+.1f}")
print(f"  average gap {sum(gaps)/len(gaps):+.2f}, average size {sum(map(abs,gaps))/len(gaps):.2f}")

print("\n10. Shared slope (S3) on Lenovo with one of the other companies left out:")
for out in ("hp", "xiaomi"):
    q = s.counted(s.forecasts({k: r for k, r in R.items() if k[0] != out}, "lenovo"), "lenovo")
    v, h = s.verdict(q, "S3"); print(f"  without {out}: miss {s.miss(q,'S3'):.3f}, won {s.wins(q,'S3',h)} of {len(q)} -> {v}")

print("\n11. The change-on-a-year-ago line of part 2, HP and Xiaomi, harder looks (four-quarter sums overlap, so the t values in part 2 are too big):")
for c in ("lenovo", "hp", "xiaomi"):
    q = sorted((dict(r, yy=r["g"] - r["year_ago"], m4=sum(r["d"][1:5])) for r in R.values() if r["c"] == c and r["year_ago"] is not None and None not in r["d"][1:5]), key=lambda r: r["e"])
    print(f"  {c:7s} outside 2020-23: {line([r for r in q if not 2020 <= r['e']//100 <= 2023], lambda r: r['m4'], 'yy')}")
    print("          every fourth quarter only: " + "; ".join(line(q[i::4], lambda r: r["m4"], "yy") for i in range(4)))

print("\n12. Live: Lenovo, October-December 2026")
old = [r for r in rows if ("lenovo", r["e"]) not in s.EXCL and r["x"] is not None]
x = (S.d(202612, 1) + S.d(202612, 2)) / 2; raw = s.slope([(-r["x"], r["dy"]) for r in old]); last = M["lenovo"][202609]["g"]
sh = max(0, s.slope([(-r["x"], r["dy"]) for r in R.values() if (r["c"], r["e"]) not in s.EXCL and r["x"] is not None]))
print(f"  last {last:.2f}, x {x:+.1f}, own slope {raw:+.4f} (floor 0), forecast {last - max(0, raw) * x:.2f}; with the shared slope {sh:.4f}: {last - sh * x:.2f}")
print(f"  year ago {M['lenovo'][202512]['g']:.2f}, average of four {sum(M['lenovo'][e]['g'] for e in (202512,202603,202606,202609))/4:.2f}")

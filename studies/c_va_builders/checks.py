"""Looked at after the score, for the write-up only; no rule is changed by it."""
import statistics as st, score as s
from score import cnt, info, nm, cen, REL, loans, C
miss = lambda p, r: abs(p / r["y"] - 1); av = lambda f, rr: sum(f(r) for r in rr) / len(rr)
N, B = "main with national completions instead", "best available"
def line(name, rr):
    if not rr: return print(name, "none")
    m = lambda r: miss(r["f"]["MAIN"], r)
    print(f"{name:44s} n {len(rr):2d} ours {av(m, rr):.2%} | {N[:22]} {av(lambda r: miss(r['o'][N], r), rr):.2%} won {sum(m(r) < miss(r['o'][N], r) for r in rr)} | best available {av(lambda r: miss(r['o'][B], r), rr):.2%} won {sum(m(r) < miss(r['o'][B], r) for r in rr)}")
print("1. By date"); ds = sorted({r["i"] for r in cnt})
for d in ds:
    rr = [r for r in cnt if r["i"] == d]; line(nm(d) + " " + ",".join(r["b"] for r in rr), rr)
print("\n2. One date left out"); [line("without " + nm(d), [r for r in cnt if r["i"] != d]) for d in ds]
print("\n3. One builder left out"); [line("without " + b, [r for r in cnt if r["b"] != b]) for b in s.B6]
print("\n4. National figure: days between its release and the results")
late = []
for r in cnt:
    m = next(m for m in (2, 1) if (r["i"], m) in cen and (r["i"] - 4, m) in cen); d = (r["res"] - cen[r["i"], m][1]).days
    if d < 5: late.append((r["b"], nm(r["i"]), m, str(cen[r["i"], m][1]), str(r["res"]), d))
print("   later than 5 days before:", late); line("only where the national figure was 5 days early", [r for r in cnt if (r["b"], nm(r["i"])) not in {x[:2] for x in late}])
print("\n5. Lead in days (results date less the day the last input was posted)")
L = [(r["res"] - r["date"]).days for r in cnt]; print("   smallest, median, largest", min(L), st.median(L), max(L)); print("   two months used:", sum(r["months"] == 2 for r in cnt), "of", len(cnt))
for d in ds: print("  ", nm(d), " ".join(f"{r['b']}:{(r['res'] - r['date']).days}d/{r['months']}m" for r in cnt if r["i"] == d))
print("\n6. Yearly growth of loans against yearly growth of homes, counted builder-quarters")
x, y = [], []
for r in cnt:
    a, b = loans(r["b"], r["i"])[0], loans(r["b"], r["i"] - 4)[0]; x.append(a / b - 1); y.append(r["y"] / C[r["b"], r["i"] - 4] - 1); r["g"] = x[-1] - y[-1]
print(f"   correlation {st.correlation(x, y):.2f}; loans grew faster than homes in {sum(a > b for a, b in zip(x, y))} of {len(x)}; median gap {st.median(r['g'] for r in cnt):.1%}")
for b in s.B6: rr = [r for r in cnt if r["b"] == b]; print("  ", b, "gap by quarter", " ".join(f"{nm(r['i'])}:{r['g']:+.0%}" for r in rr))
print("   loans per 100 homes, year by year:")
for b in s.B6:
    o = []
    for yy in (2016, 2017, 2018, 2019, 2023, 2024, 2025, 2026):
        q = [yy * 4 + k for k in range(4) if (b, yy * 4 + k) in C and loans(b, yy * 4 + k)[0] is not None]
        if len(q) >= 3: o.append(f"{yy}: {100 * sum(loans(b, i)[0] for i in q) / sum(C[b, i] for i in q):.1f}")
    print("  ", b, " ".join(o))
print("\n7. Does the loan count point the right way from the starting point B?")
hit = [(r["f"]["_implied"] > r["o"][B]) == (r["y"] > r["o"][B]) for r in cnt]; print("   right side:", sum(hit), "of", len(hit))
for a, rr in (("with company forecast", [r for r in cnt if r["guided"]]), ("without", [r for r in cnt if not r["guided"]])): print("  ", a, sum((r["f"]["_implied"] > r["o"][B]) == (r["y"] > r["o"][B]) for r in rr), "of", len(rr))
print("   homes above the company forecast's middle:", sum(r["y"] > r["o"]["company forecast, middle"] for r in cnt if r["guided"]), "of", sum(r["guided"] for r in cnt))
print("\n8. Other weights on the loan count (share w of the distance between start and loans)")
for w in (0, .05, .1, .2, .3, .5): print(f"   w {w}: average miss {av(lambda r: miss(r['o'][B] * (r['f']['_implied'] / r['o'][B]) ** w, r), cnt):.2%}")
print("   weights used: average", round(av(lambda r: r["f"]["_w"], cnt), 2), "by builder", {b: round(av(lambda r: r["f"]["_w"], [r for r in cnt if r["b"] == b]), 2) for b in s.B6})
print("\n9. Largest misses of ours"); 
for r in sorted(cnt, key=lambda r: -miss(r["f"]["MAIN"], r))[:8]: print("  ", r["b"], nm(r["i"]), "homes", int(r["y"]), "ours", round(r["f"]["MAIN"]), "start", round(r["o"][B]), "loans alone", round(r["f"]["_implied"]), f"{miss(r['f']['MAIN'], r):.1%}")

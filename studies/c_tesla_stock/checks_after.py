"""Run after the first score. Nothing here changes the verdict's formula. 1 rebuild by hand, 2 leftovers, 3 size, 4 direction, 5 rivals nobody named, 6 best quarters out, 7 gain and its error."""
import csv, itertools, math, statistics as st, pathlib
import score as s
H = pathlib.Path(__file__).resolve().parent; T = s.T
qs = s.CAND; X = {q: s.forecasts(q) for q in qs}; act = {q: s.actual(q) for q in qs}; lev = st.mean(act.values())
# 1. MAIN rebuilt from the raw files without score.py's functions
raw = {}
for r in csv.DictReader(open(H / "stock.csv", encoding="utf-8")): raw.setdefault(r["quarter"], []).append((r["print_date"], float(r["value"])))
c = {r["quarter"]: float(r["auto_cost"]) for r in csv.DictReader(open(H / "cost.csv", encoding="utf-8"))}; g = {r["quarter"]: r for r in csv.DictReader(open(T / "signals.csv", encoding="utf-8"))}
prev = lambda q: f"{int(q[:4]) - 1}Q4" if q[5] == "1" else f"{q[:5]}{int(q[5]) - 1}"
worst = max(abs(min(raw[prev(q)])[1] + (int(g[q]["production"]) - int(g[q]["deliveries"])) * c[prev(q)] / int(g[prev(q)]["deliveries"]) - X[q][0]["MAIN"]) for q in qs)
print(f"1. rebuilt by hand, largest difference from the scorer: {worst:.3f} million")
# 2. leftovers
left = {q: act[q] - X[q][0]["MAIN"] for q in qs}
print("2. leftover (printed less MAIN), million and as cars at last quarter's cost; change printed; change by MAIN")
for q in qs:
    p = prev(q); L = min(raw[p])[1]; print(f"   {q} {left[q]:+7.0f} {left[q] / (c[p] / int(g[p]['deliveries'])):+8.0f} cars   {act[q] - L:+7.0f} {X[q][0]['MAIN'] - L:+7.0f}")
for nm, z in (("2016-2019", [q for q in qs if q < "2020"]), ("2024 on", [q for q in qs if q > "2020"])): print(f"   {nm}: mean leftover {st.mean(left[q] for q in z):+.0f}, middle size {st.median(abs(left[q]) for q in z):.0f}, mean size of printed change {st.mean(abs(act[q] - min(raw[prev(q)])[1]) for q in z):.0f}")
dp = [act[q] - min(raw[prev(q)])[1] for q in qs]; dm = [X[q][0]["MAIN"] - min(raw[prev(q)])[1] for q in qs]
print(f"   correlation of printed change with MAIN's change: {st.correlation(dp, dm):.2f}")
# 3. size
tot = {r["quarter"]: float(r["value"]) for r in reversed(list(csv.DictReader(open(T / "prints.csv", encoding="utf-8")))) if r["line"] == "total"}
rat = {q: act[q] / tot[q] for q in qs}
print(f"3. stock as share of the quarter's revenue: mean {st.mean(rat.values()):.0%}, lowest {min(rat.values()):.0%}, highest {max(rat.values()):.0%}; last 8 mean {st.mean(rat[q] for q in qs[-8:]):.0%}; under 15%: {[q for q in qs if rat[q] < .15]}")
print(f"   printed change as share of revenue: mean size {st.mean(abs(d) / tot[q] for d, q in zip(dp, qs)):.1%}; change from quarter to quarter as share of the stock: mean size {st.mean(abs(d) / act[q] for d, q in zip(dp, qs)):.1%}")
# 4. direction
print(f"4. up or down called right: {sum((a > 0) == (b > 0) for a, b in zip(dp, dm))} of {len(qs)}; last 8: {sum((a > 0) == (b > 0) for a, b in zip(dp[-8:], dm[-8:]))}; always calling the way of a year ago: {sum((act[q] > min(raw[prev(q)])[1]) == (X[q][1]['A09 last + season'] > X[q][1]['A01 last quarter']) for q in qs)}")
# 5. halves of any two rivals, and of any with production-free words
names = list(X[qs[0]][1]); m = lambda f, how, z=qs: st.mean(abs(f[q] - act[q]) / (act[q] if how == "P" else lev) for q in z); M = {q: X[q][0]["MAIN"] for q in qs}
for how in "PL":
    r = []
    for a, b in itertools.combinations(names, 2):
        f = {q: (X[q][1][a] + X[q][1][b]) / 2 for q in qs}; r.append((m(f, how), sum(abs(M[q] - act[q]) < abs(f[q] - act[q]) for q in qs), sum(abs(M[q] - act[q]) < abs(f[q] - act[q]) for q in qs[-8:]), a, b))
    r.sort(); print(f"5. {how}: MAIN {m(M, how):.2%}; best of {len(r)} half-and-half mixes of two rivals:"); [print(f"   {x[0]:.2%} we win {x[1]}, last 8 {x[2]}: {x[3]} + {x[4]}  -> {s.verdict(26, x[1], x[2], m(M, how), x[0])}") for x in r[:5]]
    print("   fewest wins against any mix within 10% of the best:", min(x[1] for x in r if x[0] <= 1.1 * r[0][0]))
# 6. and 7.
for how in "PL":
    h = min(names, key=lambda k: m({q: X[q][1][k] for q in qs}, how)); gain = {q: (abs(X[q][1][h] - act[q]) - abs(M[q] - act[q])) / (act[q] if how == "P" else lev) for q in qs}
    top = sorted(gain, key=gain.get)[-2:]; z = [q for q in qs if q not in top]; h2 = min(names, key=lambda k: m({q: X[q][1][k] for q in qs}, how, z)); w = [abs(M[q] - act[q]) < abs(X[q][1][h2] - act[q]) for q in z]
    print(f"6. {how}: without our two best quarters {top}: {sum(w)}/{len(z)}, last 8 {sum(w[-8:])}, {m(M, how, z):.2%} v {m({q: X[q][1][h2] for q in qs}, how, z):.2%} {h2} -> {s.verdict(len(z), sum(w), sum(w[-8:]), m(M, how, z), m({q: X[q][1][h2] for q in qs}, how, z))}")
    print(f"7. {how}: mean gain on {h}: {st.mean(gain.values()):.2%}, standard error {st.stdev(gain.values()) / math.sqrt(len(qs)):.2%}")
# 8. company number for the gap joined with every other rival as the fallback, and with halves of two; not named before the score
for how in "PL":
    r = []
    for a in names:
        f = {q: X[q][1]["A38 guided gap, else last"] if q in s.ggap else X[q][1][a] for q in qs}; r.append((m(f, how), sum(abs(M[q] - act[q]) < abs(f[q] - act[q]) for q in qs), sum(abs(M[q] - act[q]) < abs(f[q] - act[q]) for q in qs[-8:]), "guided gap, else " + a))
    for a, b in itertools.combinations(names, 2):
        f = {q: X[q][1]["A38 guided gap, else last"] if q in s.ggap else (X[q][1][a] + X[q][1][b]) / 2 for q in qs}; r.append((m(f, how), sum(abs(M[q] - act[q]) < abs(f[q] - act[q]) for q in qs), sum(abs(M[q] - act[q]) < abs(f[q] - act[q]) for q in qs[-8:]), f"guided gap, else half {a} + half {b}"))
    r.sort(); print(f"8. {how}: best of {len(r)}:"); [print(f"   {x[0]:.2%} we win {x[1]}, last 8 {x[2]}: {x[3]} -> {s.verdict(26, x[1], x[2], m(M, how), x[0])}") for x in r[:4]]
    one = [x for x in r if "half A" not in x[3]][:3]; print("   single fallbacks only:"); [print(f"   {x[0]:.2%} we win {x[1]}, last 8 {x[2]}: {x[3]} -> {s.verdict(26, x[1], x[2], m(M, how), x[0])}") for x in one]

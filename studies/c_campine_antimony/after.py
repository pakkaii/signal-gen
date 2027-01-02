"""Later checks, all made after the first score. Averages and counts only. Cannot change the verdict."""
import csv, collections, sys
import score as s
sys.stdout.reconfigure(encoding="utf-8"); rows = s.build(); C = [r for r in rows if r["ok"] and not r["mid"]]; mean = s.mean; n = len(C)
# 1. second calculation of our formula straight from the files, without score.py's functions
T = {(r["series"], r["month"]): float(r["eur"]) for r in s.rd("data/trade.csv")}; Pr = s.rd("data/prints.csv")
def E(y, h, gb):
    m = range(1, 6) if h == 1 else range(7, 12); z = f"{y}-{'06' if h == 1 else '12'}"
    return sum(T["BE_X_WORLD", f"{y}-{i:02d}"] for i in m) + T["BE_X_EXT", z] - (0 if gb else T.get(("BE_X_GB", z), 0))
def H(y, h, f):
    g = lambda p: next(((float(r["antimony"]), float(r["rest"])) for r in Pr if r["period"] == p and r["foot"] == f), None); a = g(f"{y}H1")
    return a if h == 1 else tuple(u - v for u, v in zip(g(f"{y}FY"), a))
big = 0
for r in rows:
    y, h = r["h"] // 2, r["h"] % 2 + 1; py, ph = (y, 1) if h == 2 else (y - 1, 2); f = "old" if (y, h) < (2018, 2) else "new"; a, b = H(py, ph, f)
    F = a * E(y, h, y > 2020) / E(py, ph, y > 2020) + b; big = max(big, abs(F / r["f"]["OURS"] - 1), abs(sum(H(y, h, f)) / r["act"] - 1))
print(f"second calculation of {len(rows)} forecasts and figures: largest difference {100 * big:.6f}%")
O = lambda r: r["f"]["OURS"]
def ms(f, m, R=C): return 100 * mean([abs(f(r) - r["act"]) / (r["act"] if m == 0 else 1) for r in R]) / (1 if m == 0 else mean([r["act"] for r in R]))
def wins(f, g, R=C): return sum(abs(f(r) - r["act"]) < abs(g(r) - r["act"]) for r in R)
for m in (0, 1):
    print(f"\nmeasure {m + 1}"); V = collections.Counter(); N = list(C[0]["r"])
    for k in N: w = [abs(O(r) - r["act"]) < abs(r["r"][k] - r["act"]) for r in C]; V[s.verdict(sum(w), n, sum(w[-8:]), ms(O, m), ms(lambda r: r["r"][k], m))] += 1
    print(" word if each easy guess alone were the judge:", dict(V), "of", len(N), "| guesses that miss by less than ours:", sum(ms(lambda r: r["r"][k], m) < ms(O, m) for k in N))
    for lab, ok in {"without the company's sales forecast": lambda k: "company" not in k[1], "one base, one public price, no mixing": lambda k: "company" not in k[1] and not k[0].startswith("half ") and k[1] != "exports of the half before",
                    "past figures only": lambda k: k[1] == "as it is"}.items():
        k = min((k for k in N if ok(k)), key=lambda k: ms(lambda r: r["r"][k], m)); g = lambda r: r["r"][k]
        w = [abs(O(r) - r["act"]) < abs(g(r) - r["act"]) for r in C]; print(f" hardest {lab}: {ms(g, m):.1f}% v ours {ms(O, m):.1f}%, won {sum(w)} of {n}, last 8 {sum(w[-8:])}: {s.verdict(sum(w), n, sum(w[-8:]), ms(O, m), ms(g, m))} | {k}")
    # a rival that may only learn from earlier half-years: each time the guess with the smallest miss so far (2020 to 2023 included), from the fifth half-year on
    pick = {}
    for i, r in enumerate(rows):
        if i >= 4: k = min(N, key=lambda k: ms(lambda q: q["r"][k], m, rows[:i])); pick[r["h"]] = r["r"][k]
    R = [r for r in C if r["h"] in pick]; g = lambda r: pick[r["h"]]; print(f" guess chosen each time by its past record: {ms(g, m, R):.1f}% v ours {ms(O, m, R):.1f}%, won {wins(O, g, R)} of {len(R)}")
    g = lambda r: (O(r) + r["r"][("last half", "metal price, antimony part")]) / 2; 
print("\nmisses of ours too low:", sum(O(r) < r["act"] for r in C), "of", n, "| within 10%:", sum(abs(O(r) / r["act"] - 1) < .1 for r in C), "| largest miss %.0f%%" % (100 * max(abs(O(r) / r["act"] - 1) for r in C)))
# what a payer for the price list would know: only where the company later printed a half-year price change (first halves of 2017, 2019, 2026); typed in data/, not tracked
p = {s.ix(r["half"]): float(r["price_on_year_ago"]) for r in s.rd("data/paid_price.csv")}; Q = [r for r in C if r["h"] in p]
def paid(r): D = s.results[r["h"]]; A, R, _ = s.past(r["h"], D); return A[r["h"] - 2] * p[r["h"]] + R[r["h"] - 2]
print(f"year ago x the paid price list, antimony part, {len(Q)} half-years: {ms(paid, 0, Q):.1f}% v ours {ms(O, 0, Q):.1f}%, won {wins(O, paid, Q)}")
x = [s.price("EU_M_METAL", s.months(r["h"]), r["h"] >= 4042) / s.price("EU_M_METAL", s.months(r["h"] - 2), r["h"] >= 4042) for r in Q]; print("customs price of the metal against the paid list, change on a year ago, average gap %.0f points" % (100 * mean([abs(a - p[r["h"]]) for a, r in zip(x, Q)])))
# antimony unit sales per euro exported: how steady
k = [(s.past(r["h"] + 1, s.dt.date(2030, 1, 1))[0][r["h"]]) / s.export(r["h"], True, form="6") * 1000 for r in rows]; print(f"antimony unit's sales / Belgian exports (all countries): {min(k):.2f} to {max(k):.2f}, middle {sorted(k)[len(k) // 2]:.2f}")

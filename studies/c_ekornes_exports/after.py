"""Checks made after the first score. Nothing here changes the verdict. Prints averages, wins and ranges only."""
import csv, json, pathlib, sys
import score as s
H = s.H; rows = s.build(); C = [r for r in rows if r["ok"] and not r["mid"]]; mean = s.mean; names = list(C[0]["r"]); O = lambda r: r["f"]["OURS"]
ape = lambda f, r: abs(f - r["act"]) / r["act"]
# 1 second calculation, straight from the saved files
d = json.loads((H / "data/ssb/seats.json").read_text(encoding="utf-8")); T = list(d["dimension"]["Tid"]["category"]["index"]); i, z = d["id"], d["size"]; kc = list(d["dimension"]["ContentsCode"]["category"]["index"]).index("Verdi"); tot = dict.fromkeys(T, 0)
for n, v in enumerate(d["value"]):
    k, m = {}, n
    for a, b in zip(reversed(i), reversed(z)): k[a] = m % b; m //= b
    if k["ContentsCode"] == kc: tot[T[k["Tid"]]] += v
P = {}
for r in csv.DictReader(open(H / "data/prints.csv", encoding="utf-8")): P.setdefault(r["quarter"], []).append(r)
bad = 0
for r in C:
    q = s.nm(r["q"]); y, k = int(q[:4]), int(q[5]); g = lambda y: sum(tot[f"{y}M{m:02d}"] for m in range(3 * k - 2, 3 * k + 1)); D = f"{y + (k == 4)}-{3 * k % 12 + 1:02d}-16"
    b = [float(x["stressless"]) + (float(x["contract"] or 0) if y == 2018 else 0) for x in sorted(P[f"{y - 1}Q{k}"], key=lambda x: x["printed"]) if x["printed"] <= D][-1]; bad += abs(b * g(y) / g(y - 1) - O(r)) > .01
print("1. forecasts that differ in a second calculation:", bad, "of", len(C))
# 2 how well growth in exports follows growth in revenue
Y = lambda r: r["r"][("year ago", "as it is")]
def corr(a, b): ma, mb = mean(a), mean(b); return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
for tx, Q in (("counted", C), ("2020 to 2023", [r for r in rows if r["mid"]])):
    gr = [r["act"] / Y(r) - 1 for r in Q]
    for n in ("OURS", "B1 window one month earlier", "B2 window half a month earlier"): print(f"2. {tx}: growth in exports v growth in revenue, {n}: correlation {corr([r['f'][n] / Y(r) - 1 for r in Q], gr):.2f}")
    print(f"   usual size of the yearly move: revenue {100 * mean([abs(x) for x in gr]):.1f}%, exports {100 * mean([abs(O(r) / Y(r) - 1) for r in Q]):.1f}%")
# 3 against every single easy guess
V = {}
for n in names:
    w = [abs(O(r) - r["act"]) < abs(r["r"][n] - r["act"]) for r in C]; v = s.verdict(sum(w), len(w), sum(w[-8:]), mean([ape(O(r), r) for r in C]), mean([ape(r["r"][n], r) for r in C])).split(" (")[0]; V[v] = V.get(v, 0) + 1
print("3. ours judged by each of the", len(names), "single guesses:", V)
# 4 a guess picked each time by its record so far (all quarters worked out before, at least 4)
w, a, b = 0, [], []
for r in C:
    past = [x for x in rows if x["q"] < r["q"] and "two months" not in x["why"]]
    if len(past) < 4: continue
    n = min(names, key=lambda n: mean([ape(x["r"][n], x) for x in past])); a.append(ape(O(r), r)); b.append(ape(r["r"][n], r)); w += a[-1] < b[-1]
print(f"4. against a guess picked each time by its past record: won {w} of {len(a)}, {100 * mean(a):.1f}% v {100 * mean(b):.1f}%")
# 5 revision of all furniture exports, first print v final (table 12308)
d = json.loads((H / "data/ssb/rev82.json").read_text(encoding="utf-8")); i, z = d["id"], d["size"]; ix = [list(d["dimension"][x]["category"]["index"]) for x in i]; R = {}
for n, v in enumerate(d["value"]):
    k, m = {}, n
    for a_, b_, l in zip(reversed(i), reversed(z), reversed(ix)): k[a_] = l[m % b_]; m //= b_
    if v: R.setdefault(k["Tid"], {})[k["PubliseringMnd"]] = v
e = []
for t, x in R.items():
    nx = f"{int(t[5:]) % 12 + 1:02d}"
    if nx in x and "14" in x: e.append(x["14"] / x[nx] - 1)
print(f"5. all furniture exports, final v first print, {len(e)} months: average {100 * mean(e):+.1f}%, usual size {100 * mean([abs(x) for x in e]):.1f}%, largest {100 * max(abs(x) for x in e):.0f}%")
# 6 ratio of Stressless revenue to seat exports
q6 = {q: s.P[q]["stressless"] * 1e6 / s.seats(q) for q in range(s.ix("2014Q1"), s.ix("2026Q3") + 1) if not s.P[q]["standin"]}; q4 = list(q6.values())
print(f"6. Stressless revenue / seat exports, all quarters: lowest {min(q4):.2f}, middle {sorted(q4)[len(q4) // 2]:.2f}, highest {max(q4):.2f}; usual change on a year ago {100 * mean([abs(b / a - 1) for a, b in [(q6[q - 4], q6[q]) for q in q6 if q - 4 in q6]]):.0f}%")

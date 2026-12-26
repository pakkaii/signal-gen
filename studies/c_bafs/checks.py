"""checks.py: worked out AFTER the first score, for understanding only. Nothing here can change the verdict."""
import csv, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score as s
H = s.H; D = s.D; mean = s.mean
R = list(csv.DictReader(open(H / "data" / "scores_litres.csv", encoding="utf-8"))); ps = [D(r["period_end"]) for r in R]
col = lambda a: next(k for k in R[0] if k.startswith("miss " + a)); g = lambda a: [float(r[col(a)]) for r in R]
M, H4, R5, S2, B7 = g("M "), g("G4 "), g("R5b"), g("S2"), g("B7")
def say(n, a, b): print(f"{n}: {mean(a):.2f}% v {mean(b):.2f}%, closer in {sum(x < y for x, y in zip(a, b))} of {len(a)}, last 8 {sum(x < y for x, y in zip(a[-8:], b[-8:]))} -> {s.verdict(a, b)}")
say("M v hardest", M, H4); say("M v hardest forecast that uses no company outlook (R5b)", M, R5); say("S2 v hardest", S2, H4); say("S2 v R5b", S2, R5); say("B7 v hardest", B7, H4); say("B7 v R5b", B7, R5)
print("\nWeights with hindsight (litres per flight, domestic = 1): how good could any weighting have been?")
best = []
for bi in (0, 1, 2, 3, 5, 8, 12):
    for di in (0, 1, 2, 3, 5):
        for bd in (0, 1):
            w = {"bkk_int": bi, "dmk_int": di, "bkk_dom": bd or .001, "dmk_dom": 1}
            e = [abs(s.L[s.back(p, 4)] * sum(w[c] * s.F[p][c] for c in w) / sum(w[c] * s.F[s.back(p, 4)][c] for c in w) / s.L[p] - 1) * 100 for p in ps]
            best.append((mean(e), sum(x < y for x, y in zip(e, H4)), sum(x < y for x, y in zip(e[-8:], H4[-8:])), s.verdict(e, H4), (bi, di, bd)))
best.sort(); print("best of", len(best), ":", [(f"{a:.2f}%", f"{b}/26", c, v, w) for a, b, c, v, w in best[:4]]); print("any that would pass or reach caution:", [b for b in best if b[3] != "skip"][:5])
print("\nWithout one calendar year:")
for y in sorted({p.year for p in ps}): ix = [i for i, p in enumerate(ps) if p.year != y]; print(" ", y, s.verdict([M[i] for i in ix], [H4[i] for i in ix]), f"{mean([M[i] for i in ix]):.2f} v {mean([H4[i] for i in ix]):.2f}")
print("\nThe four quarters left out, airport totals from presentations (only the first was in time: 13 February 2026 against 26 February):")
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"data","typed_checks_1.txt"),encoding="utf-8").read())  # typed figures, kept on our computer
for p, (a, b, a0, b0) in T.items():
    p = D(p); y = s.L[s.back(p, 4)]; X = {q: v for q, v in s.L.items() if q < p}; c = s.company(p, D({"2025-12-31": "2026-02-13", "2026-03-31": "2026-04-25", "2026-06-30": "2026-07-25", "2026-09-30": "2026-10-25"}[str(p)]))
    r5 = s.noflight(X, p)["R5b the same, 2020-2023 left out"]; e = lambda v: f"{(v / s.L[p] - 1) * 100:+.1f}%"
    print(" ", p, "total flights", e(y * (a + b) / (a0 + b0)), "| Suvarnabhumi flights", e(y * a / a0), "| R5b", e(r5), "| G4", e(c["G4 half G2, half R3"]))
p, X = D("2026-12-31"), s.L; c = s.company(p, D("2027-01-25")); nf = s.noflight(X, p)
print("Next quarter, October to December 2026, without flights: G4", round(c["G4 half G2, half R3"]), "| R5b", round(nf["R5b the same, 2020-2023 left out"]), "| year ago", X[D("2025-12-31")])

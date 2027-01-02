"""After the first score. Looks at whether the weather step itself helps; none of this can change the verdict."""
import statistics as st, math, score as S
from score import Y, VIEW, sh, W, growth, miss, wins, rivals, ours, bases
strict = sorted(q for q in Y if VIEW[q] == "strict"); wide = sorted(q for q in Y if VIEW[q] in ("strict", "wide"))
def corr(a, b): ma, mb = st.mean(a), st.mean(b); return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
print("1. Same simple forecast with and without this quarter's weather factor (share of own quarter / of average quarter; quarters improved)")
for nm, Q in (("strict", strict), ("wide", wide)):
    for b in ("year ago", "year ago x latest growth", "year ago x half latest growth", "year ago x four-quarter growth", "same quarter, 3 years"):
        P = {q: bases(q, "plain")[b] for q in Q}; F = {q: P[q] * W(q) for q in Q}
        print(f"  {nm:6s} {b:32s} without {miss(P, Q, 'own'):5.1f} / {miss(P, Q, 'pool'):5.1f}   with {miss(F, Q, 'own'):5.1f} / {miss(F, Q, 'pool'):5.1f}   improved {wins(F, P, Q)}/{len(Q)}")
print("2. Correlation of yearly revenue growth with the weather factor, and of the CHANGE in growth against the quarter before with the change in the factor")
for nm, Q in (("strict", strict), ("wide", wide), ("wide to 2019", [q for q in wide if q < "2020"]), ("wide from 2024", [q for q in wide if q > "2023"]), ("wide winter", [q for q in wide if q[5] in "14"])):
    g = [math.log(Y[q] / Y[sh(q, -4)]) for q in Q]; w = [math.log(W(q)) for q in Q]
    R = [q for q in Q if sh(q, -1) in Y and sh(q, -5) in Y]; p = [sh(q, -1) for q in R]
    print(f"  {nm:15s} {corr(g, w):+.2f} (n={len(Q)})   changes {corr([math.log(growth(q, 1)) for q in map(lambda x: sh(x, 1), R)] and [math.log(Y[q] / Y[sh(q, -4)]) - math.log(Y[r] / Y[sh(r, -4)]) for q, r in zip(R, p)], [math.log(W(q)) - math.log(W(r)) for q, r in zip(R, p)]):+.2f} (n={len(R)})")
    print(f"                  typical size: revenue growth {100 * st.mean(map(abs, g)):.0f}%, weather factor {100 * st.mean(map(abs, w)):.0f}%")
print("3. Best side version S3 (weather-cleaned growth) against the hardest rival of each view, and against the same form without weather")
for nm, Q in (("strict", strict), ("wide", wide), ("winter strict", [q for q in strict if q[5] in "14"]), ("winter wide", [q for q in wide if q[5] in "14"])):
    F = {q: ours(q)["S3 main x weather-cleaned growth"] for q in Q}; RV = {q: rivals(q) for q in Q}
    for m in ("own", "pool"):
        h = min(RV[Q[0]], key=lambda r: miss({q: RV[q][r] for q in Q}, Q, m)); H = {q: RV[q][h] for q in Q}; P = {q: RV[q]["plain", "year ago x latest growth"] for q in Q}
        print(f"  {nm:13s} {m:4s} S3 {miss(F, Q, m):5.1f}  hardest {miss(H, Q, m):5.1f} (won {wins(F, H, Q)}/{len(Q)})  same without weather {miss(P, Q, m):5.1f} (won {wins(F, P, Q)}/{len(Q)}, last 8 {wins(F, P, Q[-8:])})")
print("4. Main formula if the first half of 2024 (the price and stock crash) is left out; and with 4.0 instead of 4.1 for 2025Q2")
def line(Q, t):
    F = {q: ours(q)["MAIN"] for q in Q}; RV = {q: rivals(q) for q in Q}
    for m in ("own", "pool"):
        h = min(RV[Q[0]], key=lambda r: miss({q: RV[q][r] for q in Q}, Q, m)); H = {q: RV[q][h] for q in Q}
        print(f"  {t:34s} {m:4s} n={len(Q)} main {miss(F, Q, m):5.1f}  hardest {miss(H, Q, m):5.1f}  won {wins(F, H, Q)}/{len(Q)}; year ago {miss({q: RV[q]['plain', 'year ago'] for q in Q}, Q, m):5.1f}")
line([q for q in strict if q not in ("2024Q1", "2024Q2")], "strict without 2024 first half"); line([q for q in wide if q not in ("2024Q1", "2024Q2")], "wide without 2024 first half")
Y["2025Q2"] = 4.0; line(strict, "strict, 2025Q2 = 4.0")
Y["2025Q2"] = 4.1
print("5. The hardest rival of each view with this quarter's weather factor put on top (picked after the score, so weak evidence)")
for nm, Q, h in (("strict", strict, ("pellet", "half same quarter, 3 years + half year ago x latest growth")), ("wide", wide, ("pellet", "half year ago + half year ago x half latest growth"))):
    H = {q: rivals(q)[h] for q in Q}; F = {q: H[q] * W(q) for q in Q}
    for m in ("own", "pool"): print(f"  {nm:6s} {m:4s} without {miss(H, Q, m):5.1f}  with {miss(F, Q, m):5.1f}  improved {wins(F, H, Q)}/{len(Q)}, last 8 {wins(F, H, Q[-8:])}")

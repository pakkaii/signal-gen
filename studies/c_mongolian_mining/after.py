"""Looked at after the first score. Changes no verdict."""
import statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
import score as S
M = S.counted("MMC")
e = lambda k, q: abs(S.FC[q][k] / float(S.REV[q]["revenue"]) - 1)
A, A2, B, HM = "A mean of last half and year ago x price", "A last half x price", "B last half's average price x new tonnes", "side: half the price move"
for lab, c in (("2017 to 2019", M[:6]), ("2017H2 to 2019", M[1:6]), ("2024 to 2026", M[6:]), ("last 8", M[-8:]), ("without 2017H1", M[1:]), ("without 2025H2", [q for q in M if q[1] != "2025H2"])):
    print(f"{lab:16s} {len(c)}: main {st.mean(e('main', q) for q in c):.1%}, {A} {st.mean(e(A, q) for q in c):.1%} (main wins {sum(e('main', q) < e(A, q) for q in c)}), {A2} {st.mean(e(A2, q) for q in c):.1%}, {B} {st.mean(e(B, q) for q in c):.1%}, half the price move {st.mean(e(HM, q) for q in c):.1%}")
print("\ncoal revenue per tonne sold (USD) and change on the half before, beside the official price's change")
for q in M:
    p = q[1]; b = ("MMC", S.back(p, 1)); t = S.TON[q]
    c = lambda k: float(S.REV[k]["revenue"]) - float(S.REV[k]["gold_revenue"] or 0)
    x, y = c(q) / float(t["tonnes"]) * 1000, c(b) / float(t["tonnes_last_half"]) * 1000
    print(f"  {p}: {x:6.1f}  {x / y - 1:+.0%}   official {S.ratio(p, S.back(p, 1), True) - 1:+.0%}")
c = 586.229 - 94.187
r = S.ratio("2026H2", "2026H1", True)
print(f"\nsecond half of 2026 so far (prices to 20 December, currency to 23 December): official price growth in dollars {r - 1:+.1%}; the main formula gives {c / 5246.5 * r * 1000:.1f} USD per tonne sold; without the price step {c / 5246.5 * 1000:.1f}; half the move {c / 5246.5 * r ** .5 * 1000:.1f}")

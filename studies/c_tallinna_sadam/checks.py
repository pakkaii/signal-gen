"""checks.py: looks taken after the first score. None changes the verdict's formula."""
import re, subprocess, score as s
from score import *
C = COUNTED; A = {q: quarter(q, "own")["total"] for q in C}; F = {q: forecasts(q) for q in C}
m = lambda q, v: abs(v / A[q] - 1) * 100
def comp(name, f, g=None):
    g = g or {q: F[q]["r_year_ago_x_fee"] for q in C}; a = [m(q, f[q]) for q in C]; b = [m(q, g[q]) for q in C]; w = [x < y for x, y in zip(a, b)]
    print(f"  {name:58s} {sum(a)/15:.2f}% v {sum(b)/15:.2f}%, won {sum(w)}, last 8 {sum(w[-8:])}")
print("1. single quarter in the text table against note difference (EUR thousand)")
for q in C:
    t = subprocess.run(["pdftotext", "-table", "-enc", "UTF-8", f"data/rep/{q}.pdf", "-"], capture_output=True).stdout.decode("utf8", "replace")
    want = f"{A[q]:,.0f}"; print("  ", q, "found" if want in t or want.replace(",", " ") in t else "NOT FOUND within report", end=";")
print("\n2. first print against the comparative a year later, %"); print("  ", [(q, round((quarter(back(q, -4), "year_ago")["total"] / quarter(q, "own")["total"] - 1) * 100, 1)) for q in ("2018Q1", "2018Q2", "2018Q3", "2018Q4", "2023Q1", "2023Q2", "2023Q3", "2023Q4", "2024Q1", "2024Q2", "2024Q3", "2024Q4", "2025Q1", "2025Q2", "2025Q3")])
print("   dues:", [(q, round((quarter(back(q, -4), "year_ago")["dues"] / quarter(q, "own")["dues"] - 1) * 100, 1)) for q in ("2018Q2", "2018Q3", "2018Q4", "2023Q1", "2023Q2", "2023Q3", "2023Q4", "2024Q1", "2024Q2", "2024Q3", "2024Q4", "2025Q1", "2025Q2", "2025Q3")])
print("3. weight of a cruise call: main, then counts x fee")
for w in (1, 4, 6, 8, 10, 12, 16):
    f, h = {}, {}
    for q in C:
        fd = fdate(q); b = known(back(q, 4), fd); lb = known(back(q, 5), fd); l = known(back(q), fd)["total"]
        f[q] = plain(q, b, w=w) * l / plain(back(q), lb, w=w); h[q] = plain(q, b, w=w) * fee(q, b)
    comp(f"weight {w}: main", f); comp(f"weight {w}: counts x fee", h)
print("4. the fee step taken all in April 2025, or all in April 2026: rival, main, S1")
keep = dict(s.FERRY)
for n, t in (("all 2025", {2025: (1, 1.041, 1.041, 1.041), 2026: (1.041, 1, 1, 1)}), ("all 2026", {2025: (1,) * 4, 2026: (1, 1.041, 1.041, 1.041)}), ("steps on 1 January", {2025: (1.0202,) * 4, 2026: (1.0202,) * 4})):
    s.FERRY.clear(); s.FERRY.update(t); G = {q: forecasts(q) for q in C}; r = {q: G[q]["r_year_ago_x_fee"] for q in C}
    comp(n + ": main", {q: F[q]["MAIN"] for q in C}, r); comp(n + ": S1", {q: G[q]["S1_counts_x_published_fee"] for q in C}, r)
s.FERRY.clear(); s.FERRY.update(keep)
print("5. rivals not named beforehand")
g = lambda *k: {q: sum(F[q]["r_" + x] for x in k) / len(k) for q in C}
for k in (("year_ago_x_fee", "average_two_years", "average_last_4_with_season"), ("year_ago_x_fee", "average_two_years", "year_ago_x_growth"), ("year_ago", "average_two_years", "average_last_4_with_season", "year_ago_x_fee"), ("year_ago_x_fee", "average_last_3_with_season"), ("average_last_3_with_season", "average_two_years")):
    for n in ("MAIN", "S1_counts_x_published_fee", "B_calls_part_only"): comp(n + " v mean of " + "+".join(x.replace("average", "avg") for x in k), {q: F[q][n] for q in C}, g(*k))
print("6. does each count move with its own line? growth in count and in line, year on year, %")
def cor(x, y): mx, my = st.mean(x), st.mean(y); return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** .5
D, P, N, M = [], [], [], []
for q in C: o, y = quarter(q, "own"), quarter(q, "year_ago"); D.append(o["dues"] / y["dues"]); P.append(o["pax"] / y["pax"]); N.append(cnt(q) / cnt(q, False)); M.append(cnt(q, True, W, "p") / cnt(q, False, W, "p"))
print(f"   dues with weighted calls {cor(D, N):.2f}; fees with passengers {cor(P, M):.2f}; whole segment with calls {cor([quarter(q, 'own')['total'] / quarter(q, 'year_ago')['total'] for q in C], N):.2f}")
print("   share of dues and fees in the segment:", [round((quarter(q, "own")["dues"] / A[q]) * 100) for q in C], [round((quarter(q, "own")["pax"] / A[q]) * 100) for q in C])
print("7. right side of the year-ago figure:", sum((F[q]["MAIN"] > F[q]["r_year_ago"]) == (A[q] > F[q]["r_year_ago"]) for q in C), "of 15")
big = sorted(C, key=lambda q: -abs(A[q] / F[q]["r_year_ago"] - 1))[:5]; print("   five biggest moves", big, "won", sum(m(q, F[q]["MAIN"]) < m(q, F[q]["r_year_ago_x_fee"]) for q in big))
print("8. Q2 to Q4 2018, with year-ago figures only printed later (not a fair test): main, no leftover, year ago, %")
for q in ("2018Q2", "2018Q3", "2018Q4"):
    b, a = quarter(q, "year_ago"), quarter(q, "own")["total"]; p = back(q); pl = quarter(p, "own")["total"] / plain(p, quarter(p, "year_ago"))
    print("  ", q, *[f"{(v / a - 1) * 100:+.1f}" for v in (plain(q, b) * pl, plain(q, b), b["total"])])
print("9. next quarter, Q4 2026: benchmarks, EUR million")
Y = quarter("2025Q4", "own"); l, lb = quarter("2026Q3", "own")["total"], quarter("2026Q3", "year_ago"); K["2026Q4"] = {"cruise_ya": K["2025Q4"]["cruise"], "ferry_ya": K["2025Q4"]["ferry"]}
print(f"   year ago {Y['total']/1000:.2f}; x fees {Y['total']*fee('2026Q4', Y)/1000:.2f}; x latest growth {Y['total']*l/lb['total']/1000:.2f}; leftover growth of Q3 2026 x{l/plain('2026Q3', lb):.3f}; fee step x{fee('2026Q4', Y):.3f}; dues {Y['dues']/Y['total']:.2f}, fees {Y['pax']/Y['total']:.2f} of the segment")

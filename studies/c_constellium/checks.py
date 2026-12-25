"""Looks taken after the first score. Information only: none of this decides."""
import random
import statistics as st
import score as S
A = S.actual
allq = [q for q in sorted(S.FIG) if q >= "2016Q4"]
F = {q: S.forecasts(q)[0] for q in allq}
core = [q for q in allq if not "2020" <= q[:4] <= "2023"]
last8 = core[-8:]
seen = {"2025Q1", "2025Q2", "2025Q3", "2026Q1", "2026Q2", "2026Q3"}
scale = {c: st.mean(abs(A(q)) for q in core if S.cur(q) == c) for c in ("EUR", "USD")}


def line(name, g, ref="price slope", h=None):
    """g: forecasts being judged against the main one"""
    out = []
    for qs in (core, last8, [q for q in core if q not in seen], [q for q in allq if q not in core]):
        qs = [q for q in qs if g.get(q) is not None]
        m = st.mean(abs(g[q] - A(q)) for q in qs)
        sh = st.mean(abs(g[q] - A(q)) / scale[S.cur(q)] for q in qs)
        w = sum(abs(F[q]["main"] - A(q)) < abs(g[q] - A(q)) for q in qs)
        out.append(f"{m:5.1f} {sh:4.0%} {w:2d}/{len(qs)}")
    print(f"{name:46s}" + " | ".join(out))


print("miss, share of the line, main closer | counted 24 | last 8 | without seen | 2020 to 2023")
line("main", {q: F[q]["main"] for q in allq})
line("price slope (hardest, frozen)", {q: F[q]["price slope"] for q in allq})


def slope_of(x):
    r = {}
    for q in allq:
        c = S.cur(q)
        past = [p for p in sorted(S.FIG) if p < q]
        b = S.fit0([(x(p, c), A(p, c)) for p in past], 6)
        r[q] = b * x(q, c)
    return r


def last_month(q, c, d):
    p = S.q_add(q, -1)
    if p not in S.CO:
        return None
    f = lambda m: S.PR[m][0] * (1 + (S.DUT[m] if d else 0)) / (1 if c == "USD" else S.PR[m][1])
    return float(S.CO[p]["shipments_kt"]) * (f(S.months(q)[-1]) - f(S.months(p)[-1])) / 1000


line("slope x price change, last month to last month", slope_of(lambda q, c: last_month(q, c, False)))
line("same, with the US duty", slope_of(lambda q, c: last_month(q, c, True)))
usd = lambda q, c, d: None if S.q_add(q, -1) not in S.CO else float(S.CO[S.q_add(q, -1)]["shipments_kt"]) * (S.price_q(q, "USD", d) - S.price_q(S.q_add(q, -1), "USD", d)) / 1000 / (1 if c == "USD" else S.fx(q))
line("slope x quarterly dollar price change", slope_of(lambda q, c: usd(q, c, False)))
half = {q: .5 * S.dprice(q, S.cur(q)) for q in allq}
line("half the plain price change, nothing fitted", half)
base = S.stock_months
for n in (1.0, 1.5, 2.0, 2.5, 3.0):
    S.stock_months = lambda q, n=n: n
    line(f"main with stock fixed at {n} months", {q: S.main(q) for q in allq})
S.stock_months = base

print("\nquarters lost to the price slope:", [q for q in core if abs(F[q]["main"] - A(q)) >= abs(F[q]["price slope"] - A(q))])
e = {q: F[q]["main"] - A(q) for q in core}
print("average signed miss, main:", round(st.mean(e.values()), 1), " largest:", sorted(((round(v, 1), q) for q, v in e.items()), key=lambda t: -abs(t[0]))[:4])
corr = {"2025Q1": 39, "2025Q2": -19}
print("against the later corrected values:", {q: (v, "main", round(F[q]["main"], 1), "slope", round(F[q]["price slope"], 1)) for q, v in corr.items()})
print("median miss, main and slope:", *(round(st.median(abs(F[q][k] - A(q)) for q in core), 1) for k in ("main", "price slope")))
# duty: quarters in which the duty term changes the forecast by more than 3 million
print("duty matters (> 3m):", [(q, round(F[q]["S1 no duty"], 1), round(F[q]["main"], 1), A(q)) for q in core if abs(F[q]["main"] - F[q]["S1 no duty"]) > 3])
random.seed(1)
d = [abs(F[q]["price slope"] - A(q)) - abs(F[q]["main"] - A(q)) for q in core]
boot = [st.mean(random.choices(d, k=len(d))) for _ in range(20000)]
print(f"gain over the slope {st.mean(d):.1f}m a quarter; below zero in {sum(b <= 0 for b in boot) / len(boot):.1%} of redrawn samples")

print("\nS1 (no duty) closer than the slope:", *(f"{sum(abs(F[q]['S1 no duty'] - A(q)) < abs(F[q]['price slope'] - A(q)) for q in qs)}/{len(qs)}" for qs in (core, last8)))
old = [q for q in core if q < "2025"]
print("counted quarters up to 2024 only:", len(old), *(f"{k} {st.mean(abs(F[q][k] - A(q)) for q in old if F[q][k] is not None):.1f}m" for k in ("main", "S1 no duty", "S2 month older", "S3 scaled", "price slope", "last quarter", "zero")),
      "main closer than slope", sum(abs(F[q]["main"] - A(q)) < abs(F[q]["price slope"] - A(q)) for q in old))
wins = [sum(abs(F[q]["main"] + random.gauss(0, 5) - A(q)) < abs(F[q]["price slope"] - A(q)) for q in core) for _ in range(5000)]
print("with a random error of 5m added to the main forecast, middle number of wins:", st.median(wins))

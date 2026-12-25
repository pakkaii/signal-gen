"""October to December 2026 (results expected 17 February 2027). Run again after 7 January 2027 with the new prices.csv:
until the December price is in the file it stands in the November price and rate, and says so."""
import score as S
Q = "2026Q4"
def run(p, r):
    if "2026-12" not in REAL:
        S.PR["2026-12"] = (p, r)
    S.MONTHS = sorted(S.PR)
    S.DUT = {m: S.duty(m) for m in S.MONTHS}
    return S.forecasts(Q)[0]
REAL = set(S.PR)
p, r = S.PR["2026-11"]
f = run(p, r)
print("complete" if "2026-12" in REAL else "PROVISIONAL: December price and rate taken as November's", "| tonnes", S.CO["2026Q3"]["shipments_kt"], "| stock months", round(S.stock_months("2026Q3"), 2), "| US share", S.US[-1][1])
print("prices", {m: S.PR[m] for m in ("2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11")})
for k, v in f.items():
    print(f"  {k:20s} {v:8.1f}")
if "2026-12" not in REAL:
    for d in (-200, -100, 100, 200):
        print(f"  December price {d:+d} dollars: main {run(p + d, r)['main']:6.1f}")

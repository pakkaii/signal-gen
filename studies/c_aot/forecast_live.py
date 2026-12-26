"""forecast_live.py INTL DOM: forecast of the charge revenue for October to December 2026 (million baht) from the quarter's passengers.
INTL and DOM are all international and domestic passengers of the six airports, October to December 2026, from the company's traffic page.
Without arguments it prints what-if cases, which are not forecasts."""
import sys, datetime as dt, math
sys.path.insert(0, __file__.rsplit("forecast_live.py", 1)[0] or ".")
import score as s
p, a, b = dt.date(2026, 12, 31), dt.date(2026, 9, 30), dt.date(2025, 12, 31)
def go(i, o):
    m = s.R[a] * s.C(p, i, o) / s.C(a); s1 = s.R[a] * s.C(p, i, o, True) / s.C(a, phase=True); s2 = s.R[b] * s.C(p, i, o) / s.C(b); t = i + o
    r7b = s.R[a] * t / s.T[a] * s.mixcharge(p, a); r6 = s.R[b] * t / s.T[b] * s.mixcharge(p, b)
    return f"main {m:,.0f}  S1 {s1:,.0f}  S2 {s2:,.0f}  | rivals R7b {r7b:,.0f}  R6 {r6:,.0f}"
if len(sys.argv) > 2: print(go(*map(float, sys.argv[1:3])))
else:
    I, O = s.I[b], s.O[b]
    for n, i, o in (("same passengers as a year ago", I, O), ("down as in July to September (-1.9%, -5.2%)", I * s.I[a] / s.I[dt.date(2025, 9, 30)], O * s.O[a] / s.O[dt.date(2025, 9, 30)]), ("international +5%, domestic same", I * 1.05, O)): print(f"{n:45}", go(i, o))

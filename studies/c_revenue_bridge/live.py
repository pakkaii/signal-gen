"""Forecast for October to December 2026 with the frozen formula. Run again on 1 January 2027 with the full quarter of ECB rates."""
import datetime as dt
import sys
import score as s

sys.stdout.reconfigure(encoding="utf-8")
Q = "2026Q4"
print("ECB rates up to", max(s.ecb), "| made on 2026-12-26, before the quarter's end")
print(f"{'group':<12}{'forecast':>10}{'R3':>9}{'R2':>9}{'year ago':>10}  currency%  days%  purchases%  report date last year")
for g in s.FIRMS:
    s.fig[g, Q] = dict(rev=1.0, rel=dt.date(2027, 2, 1), org=None, pur=None, restated=None)
    r, why = s.forecast(g, Q)
    if not r:
        print(g, why)
        continue
    o = r["out"]
    print(f"{g:<12}{o['MAIN']:10.0f}{o['R3_constant_fx']:9.0f}{o['R2_organic_fx']:9.0f}{o['SAME_YEAR']:10.0f}  {r['fx']:+8.1f} {r['dn']:+6.1f} {r['p']:+9.1f}    {s.fig[g, '2025Q4']['rel']}")

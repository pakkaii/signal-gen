"""Dates on other monthly files still on Eurocontrol's site: how long after month end are they posted?"""
import sys
import net
B = "https://www.eurocontrol.int/sites/default/files/"
for y, m in [(2026, 10), (2026, 8), (2026, 7), (2026, 5), (2026, 4), (2026, 2), (2026, 1), (2025, 11), (2025, 10), (2025, 8)]:
    fy, fm = (y + 1, 1) if m == 12 else (y, m + 1)
    s, h, _ = net.fetch(f"{B}{fy}-{fm:02d}/eurocontrol-{m:02d}-{y}-monthly-monitoring-of-traffic.xls", head=True)
    print(y, m, s, {k.lower(): v for k, v in h.items()}.get("last-modified", "") if s == 200 else "", flush=True)
    if s in (401, 403, 429): sys.exit("refused")
s, h, _ = net.fetch(B + "2025-09/eurocontrol-chart-2-sus-follow-up-2025-after-8-months.pdf", head=True)
print("August 2025 chart", s, h.get("Last-Modified"))

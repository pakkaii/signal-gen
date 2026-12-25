"""Look for Eurocontrol's past monthly files (dated proof of posting, and the values as first posted)."""
import sys
import net
B = "https://www.eurocontrol.int/sites/default/files/"
Q = [(2024, 3), (2024, 6), (2024, 9), (2024, 12), (2025, 3), (2025, 6), (2025, 9), (2025, 12), (2026, 3), (2026, 6), (2026, 9)]
for y, m in reversed(Q):
    fy, fm = (y + 1, 1) if m == 12 else (y, m + 1)
    names = [f"eurocontrol-{m:02d}-{y}-monthly-monitoring-of-traffic.xls",
             f"eurocontrol-chart-2-sus-follow-up-after-{m}-months.pdf",
             f"eurocontrol-chart-2-sus-follow-up-{y}-after-{m}-months.pdf"]
    for n in names:
        s, h, _ = net.fetch(f"{B}{fy}-{fm:02d}/{n}", head=True)
        print(y, m, n, s, {k.lower(): v for k, v in h.items()}.get("last-modified", "") if s == 200 else "", flush=True)
        if s == 200:
            break
        if s in (401, 403, 429):
            sys.exit("refused")

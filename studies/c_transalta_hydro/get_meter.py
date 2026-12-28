"""Downloads the missing months of AESO's hourly metered volumes (all plants, one month per request, 10 seconds apart).
The months of July 2018 to December 2019 and 2024 to 2026 were copied from the Maxim Power study. Stops for good at the first answer
that is not 200. Tables stay in data/ (private use). Can be stopped and started again."""
import calendar, gzip, sys
from net import fetch, DATA
VOL = "http://ets.aeso.ca/ets_web/ip/Market/Reports/PublicSummaryAllReportServlet?beginDate={}&endDate={}&contentType=csv"
M = [(2023, m) for m in range(12, 0, -1)] + [(2018, m) for m in range(6, 0, -1)]
for y, m in M:
    dest = DATA / f"aeso/vol_{y}_{m:02d}.csv.gz"
    if dest.exists(): continue
    s, h, b = fetch(VOL.format(f"{m:02d}01{y}", f"{m:02d}{calendar.monthrange(y, m)[1]:02d}{y}"))
    if s != 200 or b"Metered Volumes" not in b[:3000]: print("STOP", s, y, m, len(b), flush=True); sys.exit(1)
    dest.write_bytes(gzip.compress(b, 6)); print("ok", dest.name, len(b), flush=True)
print("done")

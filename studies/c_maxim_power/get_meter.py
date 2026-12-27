"""Downloads AESO's hourly pool price and metered volumes (all plants, one month per request) and keeps HRM's rows.
One request at a time, 10 seconds apart; stops at the first answer that is not 200. Tables stay in data/ (private use)."""
import calendar, csv, gzip, re, sys
from net import fetch, DATA
B = "http://ets.aeso.ca/ets_web/ip/Market/Reports/"        # the server refuses an https connection (tried once, 27 December 2026)
PRICE = B + "HistoricalPoolPriceReportServlet?beginDate={}&endDate={}&contentType=csv"
VOL = B + "PublicSummaryAllReportServlet?beginDate={}&endDate={}&contentType=csv"
d = lambda y, m, k: f"{m:02d}{k:02d}{y}"
def get(url, dest, need):
    if dest.exists(): return True
    s, h, b = fetch(url)
    if s != 200 or need not in b[:3000]:
        print("STOP", s, url, b[:200]); return False
    dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(gzip.compress(b, 6)); print("ok", dest.name, len(b), flush=True); return True
def prices():
    for y in range(2017, 2027):
        for a, z in ((1, 6), (7, 12)):                   # the price report leaves out its end date, so ask for one day more
            if (y, a) == (2017, 1): continue
            if not get(PRICE.format(d(y, a, 1), d(2026, 12, 27) if (y, z) == (2026, 12) else d(y + z // 12, z % 12 + 1, 1)), DATA / f"aeso/price_{y}_{a:02d}.csv.gz", b"Pool Price"): return False
    return True
def meters(months):
    for y, m in months:
        e = 26 if (y, m) == (2026, 12) else calendar.monthrange(y, m)[1]
        if not get(VOL.format(d(y, m, 1), d(y, m, e)), DATA / f"aeso/vol_{y}_{m:02d}.csv.gz", b"Metered Volumes"): return False
    return True
if __name__ == "__main__":
    M = [(2018, m) for m in range(7, 13)] + [(2019, m) for m in range(1, 13)] + [(2024, m) for m in range(1, 13)] + [(2025, m) for m in range(1, 13)] + [(2026, m) for m in range(1, 13)]
    if prices(): meters(M)

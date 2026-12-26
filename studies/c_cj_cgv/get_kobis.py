"""KOBIS public pages (Korean Film Council; permission reported by the owner, 26 December 2026).
monthly national takings, one page a year; and the chain table for one Friday and Saturday a week.
10 seconds between requests; any answer other than 200 with the expected table stops the run."""
import datetime as dt, re, sys
from net import fetch, DATA
B = "https://www.kobis.or.kr/kobis/business/stat/"
def need(url, dest, mark):
    s, _, b = fetch(url, DATA / dest)
    if s != 200 or mark not in b.decode("utf-8", "replace"):
        print("STOP", s, url); (DATA / dest).unlink(missing_ok=True); sys.exit(1)
for y in range(2026, 2014, -1):
    need(B + f"them/findMonthlyTotalList.do?loadVal=0&searchType=search&selectYear={y}", f"month/{y}.html", f"{y}-0")
S = []
for a, b in (("2023-01-01", "2026-09-30"), ("2016-04-01", "2019-12-31")):
    d, e = dt.date.fromisoformat(a), dt.date.fromisoformat(b); w = []
    while d <= e:
        if d.weekday() == 5: w.append(d)
        d += dt.timedelta(1)
    S += w[::-1]
print(len(S), "weeks", flush=True)
if "--months" in sys.argv: sys.exit()
for d in S:
    f = d - dt.timedelta(1)
    need(B + f"boxs/findDailyMultichainList.do?loadEnd=0&dmlMode=search&startDate={f}&endDate={d}", f"chain/{d}.html", "직영")
print("done", flush=True)

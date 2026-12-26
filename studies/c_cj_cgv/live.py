"""After the score. Running quarter October to December 2026: daily totals for December, chain table for its Fridays and Saturdays."""
import datetime as dt, html, re, sys
from net import fetch, DATA
sys.stdout.reconfigure(encoding="utf-8")
B = "https://www.kobis.or.kr/kobis/business/stat/"
def need(url, dest):
    s, _, b = fetch(url, DATA / dest)
    if s != 200: print("STOP", s); (DATA / dest).unlink(missing_ok=True); sys.exit(1)
    return b.decode("utf-8", "replace")
num = lambda s: int(re.sub(r"[^\d]", "", s) or 0); D = {}
for y in (2025, 2026):
    t = need(B + f"them/findDailyTotalList.do?loadVal=0&searchType=search&selectYear={y}&selectMonth=12", f"live/d{y}.html")
    for r in re.findall(r"<tr.*?</tr>", t, re.S):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", x))).strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
        if c and re.match(r"20\d\d-12-\d\d", c[0]): D[c[0][:10]] = (num(c[-2]), num(c[-1])) if "%" not in c[-1] else (num(c[-3]), num(c[-2]))
d = dt.date(2026, 10, 3)
while d < dt.date(2026, 12, 26):
    need(B + f"boxs/findDailyMultichainList.do?loadEnd=0&dmlMode=search&startDate={d - dt.timedelta(1)}&endDate={d}", f"chain/{d}.html"); d += dt.timedelta(7)
print(len(D), "December days"); last = min(x for x in (max(k for k in D if k < "2026" and D[k][0]), max(k for k in D if k > "2026" and D[k][0])))
for y in (2025, 2026):
    k = [x for x in D if x.startswith(str(y)) and D[x][0] > 0]; print(y, min(k), max(k), sum(D[x][0] for x in k) / 1e8)
for n in (24, 25, 26): print("1 to", n, [round(sum(D.get(f"{y}-12-{i:02d}", (0, 0))[0] for i in range(1, n + 1)) / 1e8, 1) for y in (2025, 2026)])

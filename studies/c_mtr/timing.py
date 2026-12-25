"""Reads every saved Internet Archive copy of the patronage page: which month was the newest on that day. Writes copies.csv (date of copy, newest month) and
timing.csv (months of each half shown to be in print on the forecast date). Also checks the counts shown then against today's export (revisions)."""
import csv, datetime as dt, gzip, pathlib, re, sys, zlib
import score_dates as S
M = "January February March April May June July August September October November December".split()
C = {}
for f in sorted(pathlib.Path("data/snaps").glob("*.html")):
    b = f.read_bytes()
    if b[:2] == b"\x1f\x8b": b = zlib.decompressobj(47).decompress(b)
    t = b.decode("utf-8", "replace"); m = re.search(r"Patronage Figures for\s+(\w+)\s+(\d{4})", t)
    if not m: print("no month in", f.name, len(b)); continue
    cells = [c.replace(",", "") for c in re.findall(r"<td>\s*([\d,]+)\s*</td>", t)][:5]
    C[f.stem] = (int(m[2]), M.index(m[1]) + 1, cells)
with open("copies.csv", "w", newline="") as h:
    w = csv.writer(h); w.writerow(["copy_taken_utc", "newest_month_shown", "link"])
    for k, (y, m, _) in C.items(): w.writerow([k, f"{y}-{m:02d}", f"https://web.archive.org/web/{k}/https://www.mtr.com.hk/en/corporate/investor/patronage.php"])
day = lambda k: dt.date(int(k[:4]), int(k[4:6]), int(k[6:8]))
with open("timing.csv", "w", newline="") as h:
    w = csv.writer(h); w.writerow(["half", "forecast_date", "months_used", "basis", "copy", "first_copy_showing_last_month"])
    for i in range(2010 * 2, 2026 * 2 + 1):
        y, k = i // 2, i % 2 + 1; hf = f"{y}H{k}"; fd = S.fdate(hf); last = (y, 6 * k)
        before = {c: v[:2] for c, v in C.items() if day(c) <= fd and v[:2] >= (y, 6 * k - 5)}
        first = min((c for c, v in C.items() if v[:2] >= last), default=""); first = first if first and (day(first) - fd).days < 40 else ""
        if any(v >= last for v in before.values()): n, b, c = 6, "last month shown by a dated copy", min(c for c, v in before.items() if v >= last)
        elif before: n, b, c = 5, "copy before the forecast date does not show the last month: five months used", max(before)
        else: n, b, c = 5, "no copy: by timetable, five months used", ""
        w.writerow([hf, fd, n, b, c, first])
print("copies read:", len(C)); print(open("timing.csv").read())
now = {}
for r in csv.reader(open("data/patronage_export.bin", encoding="utf-8-sig")):
    m = re.match(r"([A-Z][a-z]+) (\d{4})$", r[0]) if r else None
    if m: now[int(m[2]), M.index(m[1]) + 1] = [r[i].replace(",", "") for i in (1, 3, 5, 7, 9)]
d = 0
for k, (y, m, c) in C.items():
    a = now[y, m]
    if [x for x in c if x][:4] != a[:4]: d += 1; print("differs from today's export:", k, y, m, "then", c, "now", a)
print("copies whose counts differ from today's export:", d)

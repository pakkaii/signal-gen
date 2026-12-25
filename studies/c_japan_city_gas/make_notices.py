"""Reads the print date on the first line of each Ministry of Finance notice into notices.csv."""
import csv, glob, re, unicodedata, pdfplumber
rows = []
for f in sorted(glob.glob("data/cus/gaiyo*.pdf")):
    y, m = re.search(r"gaiyo(\d{4})_(\d\d)", f).groups()
    with pdfplumber.open(f) as p: t = unicodedata.normalize("NFKC", p.pages[0].extract_text() or "")
    d = re.search(r"(平成|令和)\s*(\d+|元)\s*年\s*(\d+)\s*月\s*(\d+)\s*日", t)
    a = re.search(r"(平成|令和)\s*(\d+|元)\s*年\s*(\d+)\s*月分", t)
    yy = lambda e, n: (1988 if e == "平成" else 2018) + (1 if n == "元" else int(n))
    pr = f"{yy(d[1], d[2])}-{int(d[3]):02d}-{int(d[4]):02d}" if d else ""
    ok = bool(a) and (yy(a[1], a[2]), int(a[3])) == (int(y), int(m))
    rows.append([y, m, pr, ok])
csv.writer(open("notices.csv", "w", newline="", encoding="utf-8")).writerows([["year", "month", "printed", "month_checked_in_text"]] + rows)
print(len(rows)); print([(r[0] + r[1], r[2], r[3]) for r in rows])

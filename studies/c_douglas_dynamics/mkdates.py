"""release_dates.csv from the company's own release list; outlook.csv from the saved releases (ranges read by eye, checked against the text here)."""
import csv, io, re, runpy, contextlib, datetime as dt
import outlook as o
with contextlib.redirect_stdout(io.StringIO()): rows = runpy.run_path("titles.py")["rows"]
Q = {"First": 1, "Second": 2, "Third": 3, "Fourth": 4}; best = {}
for k, (d, t, u) in rows.items():
    if "to Release" in t or "Preliminary" in t or t.startswith("UPDATE"): continue
    m = re.search(r"(First|Second|Third|Fourth) Quarter", t); y = re.search(r"20\d\d", t)
    if not re.search("Results", t) or not y: continue
    q = Q[m[1]] if m else (4 if "2015 Results" in t else None)
    if q: best[f"{y[0]}Q{q}"] = (dt.datetime.strptime(d, "%b %d, %Y").date().isoformat(), u)
w = csv.writer(open("release_dates.csv", "w", newline="", encoding="utf-8")); w.writerow(["period", "release_date", "url"])
for p in sorted(best): w.writerow([p, *best[p]])
OUT = [("2010Q4", 175, 205, "166"), ("2012Q1", 160, 225, "135"), ("2012Q4", 160, 190, "126"), ("2013Q1", 155, 215, "123"), ("2013Q4", 175, 200, "114"), ("2014Q1", 200, 260, "109"),
 ("2014Q4", 265, 295, "101"), ("2015Q1", 320, 380, "95"), ("2015Q4", 385, 420, "86"), ("2016Q1", 310, 370, "82"), ("2016Q4", 395, 450, "70"), ("2017Q1", 470, 530, "66"), ("2017Q4", 450, 500, "57"),
 ("2018Q1", 475, 535, "54"), ("2018Q4", 490, 535, "45"), ("2019Q1", 510, 570, "42"), ("2019Q4", 520, 560, "32"), ("2020Q1", 530, 590, "26"), ("2021Q1", 505, 565, "10"), ("2021Q4", 525, 565, "181"),
 ("2022Q1", 570, 630, "184"), ("2022Q4", 600, 630, "195"), ("2023Q1", 620, 680, "198"), ("2023Q4", 610, 640, "207"), ("2024Q1", 600, 660, "211"), ("2024Q4", 570, 600, "222"), ("2025Q1", 610, 650, "226"),
 ("2025Q4", 635, 660, "239"), ("2026Q1", 710, 760, "242"), ("2026Q4", 770, 805, "250")]
w = csv.writer(open("outlook.csv", "w", newline="", encoding="utf-8")); w.writerow(["for_period", "low_usd_m", "high_usd_m", "printed", "url", "note"])
for p, a, b, i in OUT:
    t = o.text(i); assert re.search(rf"\$\s*{a}(\.0)?\b", t) and re.search(rf"\$\s*{b}(\.0)?\b", t), p
    w.writerow([p, a, b, dt.datetime.strptime(rows[i][0], "%b %d, %Y").date().isoformat(), rows[i][2], "quoted afterwards as the prior guidance; the November 2012 release is not on the site" if i == "126" else ""])
w = csv.writer(open("purchases.csv", "w", newline="", encoding="utf-8")); w.writerow(["name", "completed", "yearly_sales_usd_m", "printed", "url", "note"])
w.writerow(["TrynEx", "2013-05-06", "", "2013-05-06", rows["120"][2], "price $26 million; no sales figure"])
w.writerow(["Henderson", "2014-12-31", 76, "2014-11-24", rows["100"][2], "twelve months to September 2014"])
w.writerow(["Dejana", "2016-07-15", 145, "2016-06-16", rows["77"][2], "twelve months to March 2016; completion announced 18 July 2016, day assumed mid-July"])
w.writerow(["Venco Venturo", "2025-11-03", "", "2025-11-03", rows["238"][2], "no sales figure"])
print(len(best), len(OUT))

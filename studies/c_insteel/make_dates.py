"""print_dates.csv: release date of each preliminary steel file used (middle month of the quarter), from the cover page of its PDF.
If the cover gives none, the web file's own date is used when it is from 2022 or later. Months without a preliminary file get 'none'."""
import csv, datetime as dt, email.utils, os, re, subprocess
LM = {}
for r in csv.DictReader(open("requests_log.csv", encoding="utf8")):
    if r["last_modified"]: LM[r["url"].rsplit("/", 1)[1]] = email.utils.parsedate_to_datetime(r["last_modified"]).date()
M = "January February March April May June July August September October November December".split()
rows = []
for y in range(2011, 2027):
    for m in (2, 5, 8, 11):
        ym = f"{y%100:02d}{m:02d}"; p = f"data/pdf/steelp_{ym}.pdf"; d, how, alld = "", "", []
        if os.path.exists(p):
            t = subprocess.run(["pdftotext", "-l", "3", "-layout", p, "-"], capture_output=True).stdout.decode("utf8", "replace")
            for a, b, c in re.findall(r"(" + "|".join(M) + r")\s+(\d{1,2}),?\s+(20\d\d)", t, re.I):
                x = dt.date(int(c), M.index(a.capitalize()) + 1, int(b))
                if x not in alld: alld.append(x)
            e = dt.date(y + (m == 12), m % 12 + 1, 1)
            c = [x for x in alld if e <= x <= e + dt.timedelta(days=120)]
            if c: d, how = min(c), "cover page"
        n = next((x for x in (f"steelp-excel_{ym}.zip", f"steelp_{ym}.zip") if os.path.exists("data/zip/" + x)), None)
        if not d and n and LM.get(n, dt.date(2000, 1, 1)) >= dt.date(2022, 1, 1): d, how = LM[n], "web file date"
        if not n: d, how = "", "no preliminary file"
        first = f"{y%100:02d}{m-1:02d}"
        rows.append([f"{y}-{m:02d}", d, how, ";".join(map(str, alld)), LM.get(f"steelf-excel_{first}.zip", "")])
# October 2025: the final file came out on 8 January 2026 (web file date), after the quarter ended; no preliminary was made (government shutdown)
rows.append(["2025-10", "late", "final file dated 2026-01-08 on the web", "", ""])
with open("print_dates.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("month prelim_release how dates_seen web_date_of_final_month1".split()); w.writerows(rows)
for r in rows: print(*r)

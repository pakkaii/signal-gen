"""Download CD PROJEKT's own investor pages (free, no sign-up). cdprojekt.com has no robots.txt (HTTP 404 on
22 Nov 2026) and its terms of service say nothing on automated reading; we still wait 6 s between requests.
Run only one copy at a time. Files go to data/cdprojekt/."""
import os, time, urllib.request
OUT = "data/cdprojekt"; os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "research-script/1.0"}
def get(url, name):
    p = os.path.join(OUT, name)
    if os.path.exists(p) and os.path.getsize(p) > 0:
        return
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
            open(p, "wb").write(r.read())
        print("ok", name)
    except Exception as e:
        print("FAIL", name, e)
    time.sleep(6)
# 1. the company's multi-year workbook of key financial data (one sheet per reporting period)
get("https://www.cdprojekt.com/en/wp-content/uploads-en/2026/09/key-financial-data-h1-2026.xlsx", "key_h1_2026.xlsx")
# 2. the result-centre listing, Polish version (the English filter links are broken), for publication dates
for y in range(2015, 2027):
    for t in ("quarter", "half-year", "year"):
        get(f"https://www.cdprojekt.com/pl/inwestorzy/centrum-wynikow/?rok-obrotowy={y}&typ-informacji-prasowej={t}", f"pl_rc_{y}_{t}.html")
# 3. regulatory announcements (current reports) by year, all pages: titles and timestamps only,
#    used to look for sales updates or preliminary figures published before the periodic reports
import re
for y in range(2015, 2027):
    for pg in range(1, 15):
        name = f"ra_{y}_p{pg}.html"
        url = "https://www.cdprojekt.com/en/investors/regulatory-announcements/" + (f"page/{pg}/" if pg > 1 else "") + f"?accounting-year={y}"
        get(url, name)
        p = os.path.join(OUT, name)
        if not os.path.exists(p):
            break
        s = open(p, encoding="utf-8", errors="replace").read()
        if "<article " not in s or f"page/{pg + 1}/" not in s:
            break
# 4. documents read by hand for client shares, revenue recognition and one-off deals (text via pdftotext)
EN = "https://www.cdprojekt.com/en/wp-content/uploads-en/"
for u in ("2026/09/press-release-h1-2026-earnings.pdf",
          "2026/09/management-board-report-on-cd-projekt-red-group-activities-in-h1-2026.pdf",
          "2026/06/management-board-report-for-cd-projekt-group-activities-in-2025-1.pdf",
          "2025/03/management-board-report-on-cd-projekt-group-activities-in-2024.pdf",
          "2024/03/management-board-report-on-cd-projekt-group-activities-in-2023.pdf",
          "2023/03/management-board-report-on-cd-projekt-group-activities-in-2022-1.pdf",
          "2022/04/cdr-management-board-report-fy2021-1.pdf",
          "2021/04/management-board-report-on-the-activities-of-the-cd-projekt-group-and-cdc-projekt-sa-in-2020.pdf",
          "2021/04/fy-2020-presentation.pdf",
          "2020/04/sprawozdanie-fy-2019-en-preview08-small.pdf",
          "2019/03/board_report_for_2018_en-1.pdf",
          "2018/03/management-board-report-on-the-cd-projekt-capital-group-activity-in-2017-2.pdf"):
    get(EN + u, u.split("/")[-1])

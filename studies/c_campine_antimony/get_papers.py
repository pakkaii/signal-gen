"""Saves the company's own papers that stand on its shareholder page and archive page (addresses read from those pages, none guessed). Stops for good at the first refusal."""
import re, sys, pathlib
from net import fetch, DATA
L = re.findall(r'href="(https://www\.campine\.com/wp-content/uploads/[^"]+\.pdf)"', (DATA / "list/share.html").read_text("utf8") + (DATA / "list/archive.html").read_text("utf8"))
want = """24-pers-half-GB-1 23-year-eng 23-pers-half-GB 23-03-13-year-22 22-pers-half-GB 2022-02-28-year 21-press-half 2021-03-23-year 200924half-year-results 2019-03-26-year 180927half_year_results 2017-02-24_year
interim_financial_report 2019-interim-financial-report Annual_report_2016 JVS_2017_ENG 2018-JV-eng-web-enkel Campine_jaarverslag_2019_A4_ENG_WEB Annual_Financial_Report_2015 24-rep-half-ENG-deff 25-rep-half-eng 26-rep-half-eng
campine-jaarverslag-2024-a4-eng campine-jaarverslag-2025-a4-eng-esef-digi Campine_annual-report-2023 23-rep-half-ENG
241212profiteng 240821antimony 250731duties-eng 250528-campine-profits-eng-1 200211-eng 230104-profit 180516_eng Persbericht_170623_ENG 20171027_interimdividend_EN 170208_Decision_in_EU_investigation growth220706 261218steuneng
Annual_Financial_Report_2014 Annual-Financial-Report-2013""".split()
for n in want:
    u = next((x for x in L if x.endswith("/" + n + ".pdf")), None)
    if not u: print("not on the list:", n); continue
    s, h, b = fetch(u, DATA / "pap" / (n + ".pdf")); print(s, len(b), n, flush=True)
    if s != 200: sys.exit("stopped at the first refusal")
for y in range(2008, 2013):                       # older yearly reports: only to see whether they print half-years by unit
    n = f"Annual-Financial-Report-{y}"; u = next(x for x in L if x.endswith("/" + n + ".pdf"))
    s, h, b = fetch(u, DATA / "pap" / (n + ".pdf")); print(s, len(b), n, flush=True)
    if s != 200: sys.exit("stopped at the first refusal")
for n in "2020-interim-financial-report DEF-ENG 21-interim-financial-report Campine-BE-2021-annual-report_en 22-rep-half-GB report-2022-eng-3".split():   # 2020 to 2022: bases and the part not counted
    u = next(x for x in L if x.endswith("/" + n + ".pdf"))
    s, h, b = fetch(u, DATA / "pap" / (n + ".pdf")); print(s, len(b), n, flush=True)
    if s != 200: sys.exit("stopped at the first refusal")

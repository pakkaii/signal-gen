"""Downloads Contact Energy's own monthly operating reports and results documents, by the file names on the
company's two list pages (saved copies in data/). Polite: net.py, 10 s between requests. Usage: get_files.py ops|res"""
import html, pathlib, re, sys
from net import fetch, DATA
OPS = """2016-12:operating-report-for-the-month-ended-31-december-2016.pdf 2017-06:operating-report-for-the-month-ended-30-june-2017.pdf
2018-06:operating-report-for-the-month-ended-30-june-2018.pdf 2019-06:operating-report-for-june-2019.pdf 2024-06:operating-report-for-june-2024.pdf
2024-12:operating-report-for-december-2024.pdf 2025-12:Operating-Report-for-December-2025.pdf 2026-11:November-2026-Operating-Report-v2.pdf
2020-06:operating-report-for-june-2020.pdf 2020-12:operating-report-for-december-2020.pdf 2021-06:operating-report-for-june-2021.pdf
2021-12:operating-report-for-december-2021.pdf 2022-06:operating-report-for-june-2022.pdf 2022-12:operating-report-for-december-2022.pdf
2023-06:operating-report-for-june-2023.pdf 2023-12:operating-report-for-december-2023.pdf""".split()
RES = """ar15:2015-annual-report.pdf hy15:2015-half-year-report.pdf hy16:2016-half-year-report.pdf ar16:2016-annual-report.pdf ar17:2017-annual-report-version-2.pdf
hy18:2018-half-year-report.pdf fy18p:contact-energy-annual-results-investor-presentation-2018.pdf ar18:annual-report-2018-contact-energy.pdf
hy19p:hy19-interim-results-presentation.pdf fy19p:contact-full-year-results-presentation-fy19.pdf hy20p:fy20-interim-results-presentation-10feb2020.pdf
hy23p:fy23-interim-financial-statements-presentation.pdf fy23p:fy23-full-year-results-presentation.pdf hy24p:fy24-interim-financial-statements-presentation.pdf
fy24p:fy24-full-year-results-presentation.pdf hy25p:HY25-results-Investor-presentation.pdf fy25p:Contact-Energy-FY25-results-Investor-presentation.pdf
hy26p:HY26-results-Investor-presentation.pdf fy26p:2026-full-year-results-presentation.pdf fy20p:fy20-results-presentation-10aug2020.pdf
hy21p:2021-interim-results-presentation.pdf fy21p:fy21-annual-results-presentation.pdf hy22p:2022-interim-results-presentation.pdf fy22p:fy22-annual-results-presentation.pdf""".split()
if __name__ == "__main__":
    kind = sys.argv[1]; page = {"ops": "contact_oplist.html", "res": "contact_results.html"}[kind]
    t = html.unescape((DATA / page).read_text(encoding="utf-8", errors="replace"))
    urls = {}
    for u in re.findall(r'[^"\s]*getContentAsset/[^"\s\\]*', t): urls.setdefault(u.split("/")[-1].split("?")[0], u)
    for item in {"ops": OPS, "res": RES}[kind]:
        k, name = item.split(":"); u = urls[name]
        if u.startswith("/"): u = "https://contact.co.nz" + u
        s, h, b = fetch(u, DATA / kind / (k + ".pdf"))
        print(k, s, len(b), b[:4], flush=True)
        if s in (401, 403, 429, 503): print("refused, stopping"); break

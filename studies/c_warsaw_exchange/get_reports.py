"""Finds and downloads the consolidated periodic reports needed for first-printed revenue.
Step 1 (pages): one page per report. Step 2 (pdfs): the file with the revenue note. Stops at the first refusal."""
import re
import sys
import time

from net import DATA, fetch

IDS = {"2016Q3": 501, "2016Q4": 559, "2017Q1": 577, "2017Q2": 606, "2017Q3": 622, "2017Q4": 637, "2018Q1": 666, "2018Q2": 704,
       "2018Q3": 708, "2018Q4": 715, "2019Q1": 732, "2019Q2": 758, "2019Q3": 778, "2019Q4": 800, "2023Q3": 1040, "2023Q4": 1067,
       "2024Q1": 1072, "2024Q2": 1108, "2024Q3": 1114, "2024Q4": 1129, "2025Q1": 1138, "2025Q2": 1154, "2025Q3": 1158,
       "2025Q4": 1165, "2026Q1": 1174, "2026Q2": 1192, "2026Q3": 1202}


def get(url, dest):
    for _ in range(3):
        s, h, b = fetch(url, dest)
        if s == 200:
            return b
        if isinstance(s, int):
            sys.exit(f"STOP: {url} answered {s}")
        time.sleep(30)
    print("broke off three times:", url, flush=True)


def links(q):
    t = (DATA / "pages" / f"{q}.html").read_text(encoding="utf-8", errors="replace")
    out = []
    for a in re.findall(r"<a\s[^>]*>", t):
        m = re.search(r'href="([^"]+\.(?:pdf|zip|xhtml|xhtm|html|xml))"', a, re.I)
        if m and " download" not in a and re.search("raport|/RI/", m[1], re.I) and "regulacje" not in m[1]:
            out.append(m[1].replace("https://www.gpw.pl", ""))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "pages":
        for q, i in IDS.items():
            get(f"https://www.gpw.pl/pl-ri-raporty-okresowe?geri_id={i}&ph_main_01_start=show", DATA / "pages" / f"{q}.html")
            print(q, links(q), flush=True)
    else:
        for line in (DATA / "report_links.txt").read_text(encoding="utf-8").splitlines():
            q, u = line.split()
            b = get("https://www.gpw.pl/" + u.lstrip("/"), DATA / "reports" / f"{q}.pdf")
            print(q, len(b or b""), flush=True)

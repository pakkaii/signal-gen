"""Downloads Porsche SE's own reports for 2013 to 2026 (annual, half-year, quarterly) from its publications page, one at a time through net.py."""
import re, pathlib, csv
from net import fetch, DATA
B = "https://www.porsche-se.com"
page = (DATA / "pubs.html").read_text(encoding="utf-8")
links = re.findall(r'href="(/fileadmin/[^"]+?\.pdf)"', page)
MAP = {}
def add(per, frag):
    m = [l for l in dict.fromkeys(links) if frag in l]
    assert len(m) == 1, (per, frag, m); MAP[per] = m[0]
for y, f in {2013: "Annual_Report_Fiscal_Year_2013", 2014: "Annual_Report_Fiscal_Year_2014", 2015: "Annual_Report_Fiscal_Year_2015", 2016: "PSE_GB2016", 2017: "PSE_GB2017", 2018: "PSE_GB2018",
             2019: "PSE_GB2019", 2020: "PSE2020_Annual", 2021: "PSE2021_Annual", 2022: "PSE2022_Annual", 2023: "PSE2023_Annual", 2024: "PSE2024_Annual", 2025: "PSE-GB_Englisch_2025"}.items(): add(f"{y}Q4", f)
for y, f in {2013: "report_as_of_30_June_2013", 2014: "report_as_of_30_June_2014", 2015: "report_as_of_30_June_2015", 2016: "report_as_of_30_June_2016", 2017: "HYFR_2017", 2018: "HB_2018", 2019: "HB_2019", 2020: "HJFB_2020",
             2021: "HYFR_2021", 2022: "PSE2022_HJFB", 2023: "PSE2023_HYFR", 2024: "PSE2024_HYFR", 2025: "PSE_HJ2025", 2026: "PSE_HJ2026"}.items(): add(f"{y}Q2", f)
for y, (a, b) in {2013: ("0101-13052013", "0101-04112013"), 2014: ("0101-14052014", "0101-10112014"), 2015: ("0101-13052015", "0101-09112015"), 2016: ("1st_Quarter_2016", "3rd_Quarter_2016"), 2017: ("1st_Quarter_2017", "3rd_Quarter_2017"),
                  2018: ("1Q2018", "3Qu2018"), 2019: ("Q12019", "Q3_2019"), 2020: ("Q1_2020", "Q3_2020"), 2021: ("Q1_2021", "Q3_2021"), 2022: ("2022_Q1", "Q3_2022"), 2023: ("2023_Q1", "Q3_2023"),
                  2024: ("Q1_2024", "Q32024"), 2025: ("Q1E_14052025", "2025_Q3"), 2026: ("Q1E_2026", "2026_Q3")}.items(): add(f"{y}Q1", a); add(f"{y}Q3", b)
if __name__ == "__main__":
    with open("documents.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["period", "link"]); w.writerows([p, B + MAP[p]] for p in sorted(MAP))
    for p in sorted(MAP, reverse=True):
        s, h, b = fetch(B + MAP[p], DATA / f"{p}.pdf"); print(p, s, len(b), flush=True)
        if s != 200: break

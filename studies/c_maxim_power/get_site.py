"""Maxim Power's own releases and reports, from the links on its news and financials pages. One at a time, 10 seconds apart;
stops at the first answer that is not 200. Files stay in data/pdf."""
from net import fetch, DATA
B = "https://maximpowercorp.com/wp-content/uploads/"
R = """2018_May7 2018_May8_update 2018_Aug9 2018_Sep5 2018_Nov8 2019_Mar18 2019_May9 2019_Aug7 2019_Aug27 2019_Sep25 2019_Nov7 2020_Mar19 2022_Nov8 2022_Dec13 2023_Mar16 2023_May9
2023_Jul27 2023_Aug10 2023_Oct24 2023_Nov6 2024_Mar14 2024_May7 2024_June5 2024_August6 2024_October17 2024_November7 2025_March21 2025_May8 2025_June3 2025_August7 2025_November6
2026_February9 2026_March19 2026_May7 2026_Jun2 2026_Aug6 2026_Nov5 2026_Dec17 2018_Mar15""".split()
L = [f"NewsRelease_{r}.pdf" for r in R] + [f"{q}_FinancialStatements.pdf" for q in ("Q4_2023", "Q1_2024", "Q2_2024", "Q3_2024", "Q4_2024", "Q3_2026")]
for f in L:
    s, h, b = fetch(B + f, DATA / "pdf" / f)
    print(f, s, len(b), next((v for k, v in h.items() if k.lower() == "last-modified"), ""), flush=True)
    if s != 200: break

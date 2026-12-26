"""AbbVie's results releases from its own news site, one at a time, 10 s apart. Stops at any refusal or after five wrong addresses."""
import sys
from net import fetch, DATA
D = """2018Q2 2018-07-27|2018Q4 2019-01-25|2019Q1 2019-04-25|2019Q2 2019-07-26|2019Q3 2019-11-01|2019Q4 2020-02-07|2020Q1 2020-05-01|2020Q2 2020-07-31|2020Q3 2020-10-30|2020Q4 2021-02-03|2021Q1 2021-04-30|2021Q2 2021-07-30|2021Q3 2021-10-29|2021Q4 2022-02-02|2022Q1 2022-04-29|2022Q2 2022-07-29|2022Q3 2022-10-28|2022Q4 2023-02-09|2023Q1 2023-04-27|2023Q2 2023-07-27|2023Q3 2023-10-27|2023Q4 2024-02-02|2024Q1 2024-04-26|2024Q2 2024-07-25|2024Q3 2024-10-30|2024Q4 2025-01-31|2025Q1 2025-04-25|2025Q2 2025-07-31|2025Q3 2025-10-31|2025Q4 2026-02-04|2026Q1 2026-04-29|2026Q2 2026-07-31|2026Q3 2026-10-30"""
N = {"1": "First-Quarter", "2": "Second-Quarter", "3": "Third-Quarter", "4": "Full-Year-and-Fourth-Quarter"}; bad = 0
for x in D.split("|"):
    q, d = x.split(); u = f"https://news.abbvie.com/{d}-AbbVie-Reports-{N[q[-1]]}-{q[:4]}-Financial-Results"
    s, h, b = fetch(u, DATA / f"abbv_{q}.html"); ok = s == 200 and (b"avyret" in b or b"AVYRET" in b); print(q, d, s, len(b), "has Mavyret" if ok else "NO", flush=True)
    if s in (401, 403, 429, 503) or str(s).startswith("ERR"): sys.exit("stopped: refusal")
    if s != 200 or b"HUMIRA" not in b.upper():
        bad += 1; (DATA / f"abbv_{q}.html").rename(DATA / f"bad_{q}.html") if (DATA / f"abbv_{q}.html").exists() else None
        if bad >= 5: sys.exit("stopped: five wrong addresses")

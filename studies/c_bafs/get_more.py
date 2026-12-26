"""get_more.py: the company's announcement, presentation and newsletter lists by year. Stops at the first refusal."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
B = "https://www.bafsthai.com/en/investor-relations/"
U = [(f"newsroom/set-announcements?year={y}", f"ann_{y}.html") for y in range(2026, 2013, -1)]
U += [(f"document/presentations?year={y}", f"pres_{y}.html") for y in (2025, 2024, 2023, 2020, 2019, 2018, 2017, 2016, 2015)]
for u, d in U:
    s, _, b = fetch(B + u, DATA / d); print(s, len(b), d, flush=True)
    if s != 200: sys.exit("stopped: " + str(s))

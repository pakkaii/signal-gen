"""get_lists.py: the company's own list pages (financial statements by year; exchange announcements). Stops at the first refusal."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
B = "https://www.bafsthai.com/en/investor-relations/"
U = [("newsroom/set-announcements", "ann_latest.html"), ("document/presentations", "pres_latest.html"), ("document/newsletters", "news_latest.html"), ("calendar", "calendar.html")]
U += [(f"document/financial-statements?year={y}", f"fs_{y}.html") for y in range(2026, 2009, -1)]
for u, d in U:
    s, _, b = fetch(B + u, DATA / d); print(s, len(b), d, flush=True)
    if s != 200: sys.exit("stopped: " + str(s))

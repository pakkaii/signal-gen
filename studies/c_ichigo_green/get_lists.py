"""Downloads the fund's own yearly lists of monthly output notices (fund years ending June 2017 to June 2027)."""
from net import fetch, DATA
for y in range(2017, 2028):
    s, h, b = fetch(f"https://www.ichigo-green.co.jp/ir/news/{y}/plant/", DATA / f"list_{y}.html")
    print(y, s, len(b), flush=True)
    if s != 200: break

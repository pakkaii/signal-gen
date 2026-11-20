"""Downloads Cameco's uranium price page (month-end spot and long-term prices) into data/ and
extracts the monthly table to data/uranium_prices.csv.

Source: https://www.cameco.com/invest/markets/uranium-price (CSV Name "Cameco uranium prices").
The page gives no units; they are US$ per pound of U3O8 (the series match the levels Cameco
quotes in US$/lb in its reports).

Run from the project folder:
    .venv/Scripts/python -I studies/c_cameco/get_data.py
"""
import csv
import html
import re
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
URL = "https://www.cameco.com/invest/markets/uranium-price"
raw = DATA / "uranium-price.html"

with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "signal-research-script/0.1"}),
                            timeout=120) as r:
    raw.write_bytes(r.read())
text = raw.read_text(encoding="utf-8", errors="replace")

rows = {}
for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", text, flags=re.S | re.I):
    cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
             for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)]
    if len(cells) >= 2 and re.fullmatch(r"\d{4}/\d{2}/\d{2}", cells[0]):
        spot = cells[1].replace(",", "") or None
        lt = (cells[2].replace(",", "") if len(cells) > 2 else "") or None
        rows[cells[0]] = (spot, lt)

with open(DATA / "uranium_prices.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["date", "spot", "long_term"])
    for d in sorted(rows):
        w.writerow([d.replace("/", "-"), *rows[d]])
print(len(rows), "monthly rows;", min(rows), "to", max(rows))

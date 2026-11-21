"""CEZ deep test: download the extra inputs (Stage 1's get_data.py already
fetched Czech generation by source from the Energy-Charts API).

Everything is keyless and cached in data/ (a file is fetched again only if missing,
except the current year's price file).
1. CEZ's quarterly results spreadsheets (cez.cz), URLs taken from
   data/reported_collected.csv: electricity balance by source, EBITDA.
2. Energy-Charts chart data files for the Czech zone, one per year: hourly
   day-ahead power price and the EU carbon allowance auction price
   (https://www.energy-charts.info/charts/price_spot_market/data/cz/year_YYYY.json).
   These are the files behind the site's own price chart, not the documented API.
3. Open-Meteo historical weather for Prague (daily mean temperature, precipitation).
4. World Bank Pink Sheet monthly prices (gas, coal); copied from
   studies/3_gas_storage/data if the download fails.
data/guidance_collected.csv (CEZ's EBITDA outlook at each release) was gathered
by hand-reading CEZ press releases; it is not downloaded here.

Run: .venv/Scripts/python -I studies/c_cez/deep_get_data.py
"""
import csv
import datetime
import pathlib
import re
import shutil
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
UA = {"User-Agent": "study-script/1.0"}


def fetch(url, out, tries=5, pause=2):
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                out.write_bytes(r.read())
            print("ok ", out.name, out.stat().st_size)
            time.sleep(pause)
            return True
        except urllib.error.HTTPError as e:
            if e.code == 429 and a < tries - 1:
                print("rate limited, waiting", 60 * (a + 1), "s")
                time.sleep(60 * (a + 1))
                continue
            print("ERR", url, e)
            return False
        except Exception as e:
            print("ERR", url, e)
            return False


def main():
    today = datetime.date.today()
    # 1. CEZ spreadsheets
    xdir = DATA / "cez_xlsx"
    xdir.mkdir(parents=True, exist_ok=True)
    for r in csv.DictReader(open(DATA / "reported_collected.csv", encoding="utf-8")):
        u = r["source_url"]
        if not u.endswith(".xlsx"):
            continue
        kind, year = r["period_label"].split()
        out = xdir / f"{year}_{kind}.xlsx"
        if not out.exists():
            fetch(u, out, pause=1)
    # 2. price and carbon
    for y in range(2015, today.year + 1):
        out = DATA / f"ec_price_cz_{y}.json"
        if not out.exists() or y == today.year:
            fetch(f"https://www.energy-charts.info/charts/price_spot_market/data/cz/year_{y}.json", out, pause=3)
    # 3. weather
    out = DATA / "openmeteo_prague.json"
    end = min(today - datetime.timedelta(days=7), datetime.date(today.year, 12, 31))
    fetch("https://archive-api.open-meteo.com/v1/archive?latitude=50.08&longitude=14.44"
          f"&start_date=2014-01-01&end_date={end}&daily=temperature_2m_mean,precipitation_sum"
          "&timezone=Europe%2FPrague", out)
    # 4. Pink Sheet
    out = DATA / "CMO-Historical-Data-Monthly.xlsx"
    ok = False
    try:
        page = urllib.request.urlopen(urllib.request.Request(
            "https://www.worldbank.org/en/research/commodity-markets", headers=UA), timeout=60
        ).read().decode("utf-8", "ignore")
        links = re.findall(r'https://thedocs\.worldbank\.org[^"]*CMO-Historical-Data-Monthly\.xlsx', page)
        ok = bool(links) and fetch(links[0], out)
    except Exception as e:
        print("Pink Sheet page:", e)
    if not ok and not out.exists():
        shutil.copy(HERE.parent / "3_gas_storage" / "data" / out.name, out)
        print("copied Pink Sheet from studies/3_gas_storage/data")


if __name__ == "__main__":
    main()

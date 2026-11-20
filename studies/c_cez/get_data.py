"""Download Czech public net power generation by source from the keyless
Energy-Charts API (Fraunhofer ISE), one file per year, 2015 to today.

https://api.energy-charts.info/public_power?country=cz&start=YYYY-01-01&end=YYYY-12-31
Writes data/ec_public_power_cz_<year>.json (raw API reply). Rerunnable; the
current year is always re-downloaded, past years only if missing.
"""
import datetime
import json
import os
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
URL = "https://api.energy-charts.info/public_power?country=cz&start={a}&end={b}"


def main():
    today = datetime.date.today()
    for year in range(2015, today.year + 1):
        out = os.path.join(DATA, f"ec_public_power_cz_{year}.json")
        if os.path.exists(out) and year < today.year:
            continue
        u = URL.format(a=f"{year}-01-01", b=f"{year}-12-31")
        for attempt in range(6):
            try:
                with urllib.request.urlopen(u, timeout=600) as r:
                    raw = r.read()
                break
            except urllib.error.HTTPError as e:
                if e.code != 429 or attempt == 5:
                    raise
                print(year, "rate limited, waiting")
                time.sleep(60 * (attempt + 1))
        d = json.loads(raw)
        with open(out, "wb") as f:
            f.write(raw)
        print(year, len(d["unix_seconds"]), "points")
        time.sleep(10)


if __name__ == "__main__":
    main()

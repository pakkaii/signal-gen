"""Download every EVgo station (all statuses) from the US DOE Alternative Fueling
Station Locator API, using the public DEMO_KEY (no registration).

NREL was renamed in 2025 and the API now lives at developer.nlr.gov
(developer.nrel.gov no longer resolves). The network code is 'eVgo Network'.

Writes data/afdc_evgo_<date>.json (raw API reply) and data/afdc_evgo_latest.json.
"""
import datetime
import json
import os
import shutil
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)

URL = ("https://developer.nlr.gov/api/alt-fuel-stations/v1.json?api_key=DEMO_KEY"
       "&fuel_type=ELEC&ev_network=eVgo%20Network&status=all&access=all&limit=all")


def main():
    with urllib.request.urlopen(URL, timeout=300) as r:
        raw = r.read()
    d = json.loads(raw)
    stamp = datetime.date.today().isoformat()
    out = os.path.join(DATA, f"afdc_evgo_{stamp}.json")
    with open(out, "wb") as f:
        f.write(raw)
    shutil.copyfile(out, os.path.join(DATA, "afdc_evgo_latest.json"))
    print("stations:", d.get("total_results"), "saved", out)


if __name__ == "__main__":
    main()

"""Downloads Airbus's own monthly orders-and-deliveries Excel files for the 2026 quarter ends
into data/, and records the server's Last-Modified date for each (a check on when the
quarter-end file was posted).

Source page: https://www.airbus.com/en/products-services/commercial-aircraft/orders-and-deliveries
The yearly ZIP archives for 2021 to 2025 sit on www.airbus.com/sites/default/files/, which
answers scripts with a bot-protection page (Incapsula). They were not fetched and that block was
not worked around. Earlier quarters' deliveries by family are taken instead from Airbus's own
results releases (see data/releases_transcribed.csv and results.md).

Run from the project folder:
    .venv/Scripts/python -I studies/c_airbus/get_data.py
"""
import csv
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "signal-research-script/0.1"}

FILES = {
    "od_2026_03.xlsx": "https://mediaassets.airbus.com/pm_38_896_896007-es3a2f7r1s.xlsx?fileName=orders-and-deliveries-march-2026.xlsx",
    "od_2026_06.xlsx": "https://mediaassets.airbus.com/pm_38_916_916467-n2i4wn7nm3.xlsx?fileName=orders-and-deliveries-june-2026.xlsx",
    "od_2026_09.xlsx": "https://mediaassets.airbus.com/pm_38_939_939975-odikj5baje.xlsx?fileName=orders-and-deliveries-september-2026.xlsx",
    "od_2026_10.xlsx": "https://mediaassets.airbus.com/pm_38_944_944535-rv04x5cqqi.xlsx?fileName=orders-and-deliveries-october-2026.xlsx",
}


def fetch(url, dest):
    """Download url to dest (unless already there); return the Last-Modified header."""
    err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA, method="HEAD" if dest.exists() else "GET")
            with urllib.request.urlopen(req, timeout=120) as r:
                lm = r.headers.get("Last-Modified", "")
                if not dest.exists():
                    body = r.read()
                    if body[:2] != b"PK":  # an xlsx is a zip; anything else is an error page
                        return f"not an xlsx ({len(body)} bytes)"
                    dest.write_bytes(body)
            return lm
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 * (attempt + 1))
    return f"failed: {err}"


rows = []
for name, url in FILES.items():
    lm = fetch(url, DATA / name)
    print(name, lm)
    rows.append({"file": name, "url": url, "last_modified": lm})

with open(DATA / "file_dates.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["file", "url", "last_modified"])
    w.writeheader()
    w.writerows(rows)

"""Download the data for study 5 (German truck toll mileage vs industrial production).

Run: .venv/Scripts/python -I studies/5_german_truck_toll/get_data.py
Writes into studies/5_german_truck_toll/data/.
"""
import pathlib
import urllib.request

DATA = pathlib.Path(__file__).resolve().parent / "data"
DATA.mkdir(exist_ok=True)

SOURCES = {
    # Destatis, Statistischer Bericht "Taeglicher Lkw-Maut-Fahrleistungsindex" (daily, from 1 Jan 2008).
    # Linked from https://www.destatis.de/DE/Themen/Branchen-Unternehmen/Industrie-Verarbeitendes-Gewerbe/Tabellen/Lkw-Maut-Fahrleistungsindex-Daten.html
    "truck_toll_daily.xlsx": "https://www.destatis.de/DE/Themen/Branchen-Unternehmen/Industrie-Verarbeitendes-Gewerbe/"
    "Publikationen/Downloads-Konjunktur/statistischer-bericht-lkw-maut-fahrleistungsindex-5421901.xlsx?__blob=publicationFile",
    # Eurostat sts_inpr_m: industrial production, Germany, B-D (industry excl. construction),
    # seasonally and calendar adjusted, index 2021=100.
    "eurostat_ip_de.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sts_inpr_m"
    "?geo=DE&nace_r2=B-D&s_adj=SCA&unit=I21&format=JSON&lang=EN",
    # Eurostat ei_bsin_m_r2: EU Commission industry survey for Germany (stand-in for ifo, see results.md).
    "eurostat_industry_survey_de.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/ei_bsin_m_r2"
    "?geo=DE&format=JSON&lang=EN",
}

# ifo history file: the ifo site answers automated requests with a JavaScript "Client Challenge"
# page, so it cannot be downloaded by script. We try once and record the outcome; we do not get around it.
IFO_TRY = "https://www.ifo.de/sites/default/files/secure/timeseries/gsk-e-202611.xlsx"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "study-script/1.0 (python urllib)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read(), r.headers.get("Content-Type", "")


for name, url in SOURCES.items():
    body, ctype = fetch(url)
    (DATA / name).write_bytes(body)
    print(f"saved {name}: {len(body):,} bytes ({ctype})")

try:
    body, ctype = fetch(IFO_TRY)
    if "html" in ctype.lower():
        print(f"ifo: got an HTML page ({len(body)} bytes), not a spreadsheet -> blocked by bot check, not used")
    else:
        (DATA / "ifo_gsk.xlsx").write_bytes(body)
        print(f"ifo: saved ifo_gsk.xlsx ({len(body):,} bytes)")
except Exception as e:  # noqa: BLE001
    print(f"ifo: download failed ({e}), not used")

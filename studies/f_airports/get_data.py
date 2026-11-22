"""Downloads for the airports deep test. Free, keyless sources only; one request at a time with a pause.

Run:  .venv/Scripts/python -I studies/f_airports/get_data.py [eurocontrol] [ourairports] [eurostat] [operators]
(no argument = everything). Files already in data/ are kept unless --refresh is given.

Every download is logged in data/manifest.csv with the server's Last-Modified date, which is the only
record of when Eurocontrol published each file (take the publication date from the file, not from a web page).
"""
import csv
import datetime as dt
import pathlib
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
UA = {"User-Agent": "airport-traffic-research-script/1.0 (python urllib)"}
PAUSE = 3
REFRESH = "--refresh" in sys.argv
EC = "https://www.eurocontrol.int/performance/data/download/csv/airport_traffic_{y}.csv"
OURAIRPORTS = "https://davidmegginson.github.io/ourairports-data/airports.csv"
ESTAT = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/avia_paoa?format=JSON&freq=M"
         "&unit={unit}&tra_meas={meas}&schedule=TOTAL&tra_cov=TOTAL&sinceTimePeriod=2015-01")


def fetch(url, dest, pause=PAUSE):
    dest = pathlib.Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0 and not REFRESH:
        return dest
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180)
        body = r.read()
    except Exception as e:  # noqa: BLE001
        print("  FAILED", url, e)
        time.sleep(pause)
        return None
    dest.write_bytes(body)
    with open(DATA / "manifest.csv", "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([dest.relative_to(DATA).as_posix(), url, dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                r.headers.get("Last-Modified", ""), len(body)])
    print("  saved", dest.name, len(body), r.headers.get("Last-Modified", ""))
    time.sleep(pause)
    return dest


def eurocontrol():
    for y in range(2016, dt.date.today().year + 1):
        fetch(EC.format(y=y), DATA / "eurocontrol" / f"airport_traffic_{y}.csv")


def ourairports():
    fetch(OURAIRPORTS, DATA / "ourairports" / "airports.csv")


def eurostat():
    """Eurostat avia_paoa: monthly passengers by reporting airport (all main airports).
    PAS_CRD = passengers carried (arriving + departing, direct transit counted once); CAF_PAS = commercial passenger
    flights. Published about two to three months late: used for the reported history, never as a signal."""
    for unit, meas in (("PAS", "PAS_CRD"), ("FLIGHT", "CAF_PAS")):
        fetch(ESTAT.format(unit=unit, meas=meas), DATA / "eurostat" / f"avia_paoa_{meas}.json", pause=5)


def operators():
    import operators as ops
    ops.download(fetch, DATA)
    ops.download_fraport(fetch, DATA)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    DATA.mkdir(exist_ok=True)
    todo = [a for a in sys.argv[1:] if not a.startswith("--")] or ["eurocontrol", "ourairports", "eurostat", "operators"]
    for t in todo:
        print(t)
        globals()[t]()

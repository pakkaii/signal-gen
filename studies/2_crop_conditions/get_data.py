"""Download the data for study 2 (crop conditions against production).

Sources (all keyless):
  * USDA NASS reports as archived on ESMIS (USDA National Agricultural Library):
      - weekly Crop Progress reports (corn condition by state), July and August, 2000-2025
      - Crop Production Annual Summary (final corn yield by state), 1995-2026 releases
    NASS Quick Stats itself (quickstats.nass.usda.gov and www.nass.usda.gov, incl. the
    bulk files at https://www.nass.usda.gov/datasets) has robots.txt "Disallow: /",
    so it is not scripted here.
  * US Drought Monitor data service (usdmdataservices.unl.edu): weekly state and US
    drought statistics, 2000-2025.
  * USDA PSD Online bulk file (grains): national corn yield, used as a cross-check.

Rerunnable: files already present in data/ are not downloaded again.
Usage: .venv/Scripts/python -I studies/2_crop_conditions/get_data.py
"""
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
ESMIS = "https://esmis.nal.usda.gov"
UA = {"User-Agent": "python-urllib/3 (study script; low rate)"}

YEARS = range(2000, 2026)
# Drought Monitor state FIPS codes: Iowa, Illinois, Nebraska
DROUGHT_STATES = {"IA": 19, "IL": 17, "NE": 31}


def fetch(url, timeout=120):
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            print(f"  retry {attempt + 1} for {url}: {e}", file=sys.stderr)
            time.sleep(3)
    raise RuntimeError(f"failed: {url}")


def save(path, url, binary=True):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = fetch(url)
    with open(path, "wb") as f:
        f.write(data)
    time.sleep(0.5)
    return True


def listing_txt_links(pub, date=None, page=None):
    url = f"{ESMIS}/publication/{pub}"
    q = []
    if date:
        q.append(f"date={date}")
    if page is not None:
        q.append(f"page={page}")
    if q:
        url += "?" + "&".join(q)
    html = fetch(url).decode("utf-8", "replace")
    time.sleep(0.5)
    return sorted(set(re.findall(r'href="(/sites/default/release-files/[^"]+\.txt)"', html)))


def get_crop_progress():
    out = os.path.join(DATA, "crop_progress")
    n = 0
    for y in YEARS:
        for m in ("07", "08"):
            for link in listing_txt_links("crop-progress", date=f"{y}-{m}"):
                name = link.rsplit("/", 1)[1]
                # keep only dated weekly reports from this month (skip "latest release" sidebar links)
                # names are CropProg-MM-DD-YYYY.txt up to 2018, progWWYY.txt (week, year) after
                mm = re.search(r"(\d{2})-(\d{2})-(\d{4})", name)
                mw = re.fullmatch(r"prog(\d{2})(\d{2})\.txt", name)
                if mm:
                    if mm.group(3) != str(y) or mm.group(1) != m:
                        continue
                elif mw:
                    if int(mw.group(2)) != y % 100:
                        continue
                else:
                    continue
                if save(os.path.join(out, name), ESMIS + link):
                    n += 1
    print(f"crop progress: {n} new files")


def get_annual_summaries():
    out = os.path.join(DATA, "annual_summary")
    links = set()
    for p in range(0, 12):
        got = listing_txt_links("crop-production-annual-summary", page=p)
        if not got:
            break
        links.update(got)
    n = 0
    for link in sorted(links):
        name = link.rsplit("/", 1)[1]
        if not (name.startswith("CropProdSu") or name.startswith("cropan")):
            continue  # skip notices
        if save(os.path.join(out, name), ESMIS + link):
            n += 1
    print(f"annual summaries: {n} new files ({len(links)} links seen)")


def get_drought():
    out = os.path.join(DATA, "drought")
    base = "https://usdmdataservices.unl.edu/api"
    rng = "startdate=1/1/2000&enddate=12/31/2025&statisticsType=1"
    for st, fips in DROUGHT_STATES.items():
        save(os.path.join(out, f"{st}_dsci.csv"), f"{base}/StateStatistics/GetDSCI?aoi={fips}&{rng}")
        save(os.path.join(out, f"{st}_area_pct.csv"),
             f"{base}/StateStatistics/GetDroughtSeverityStatisticsByAreaPercent?aoi={fips}&{rng}")
    save(os.path.join(out, "US_dsci.csv"), f"{base}/USStatistics/GetDSCI?aoi=us&{rng}")
    print("drought: done")


def get_psd():
    save(os.path.join(DATA, "psd", "psd_grains_pulses_csv.zip"),
         "https://apps.fas.usda.gov/psdonline/downloads/psd_grains_pulses_csv.zip")
    print("psd: done")


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    get_drought()
    get_psd()
    get_annual_summaries()
    get_crop_progress()

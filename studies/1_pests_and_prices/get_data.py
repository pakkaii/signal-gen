"""Download the data for study 1 (pest and disease detections vs commodity prices).

Run from the project folder:
    .venv/Scripts/python -I studies/1_pests_and_prices/get_data.py

Everything lands in studies/1_pests_and_prices/data/.

One file cannot be fetched by script (see APHIS_NOTE below): the USDA APHIS
list of confirmed bird flu detections is only offered as a "Crosstab" download
button inside a Tableau dashboard. This script checks that it is present and
prints how to refresh it by hand.
"""
import pathlib
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)

UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}

DOWNLOADS = {
    # FRED (CSV Name "FRED"), originally BLS: average US retail price, grade A large eggs, $/dozen, monthly
    "fred_APU0000708111_eggs.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=APU0000708111",
    # FRED, originally IMF: global price of swine (US hogs, 51-52% lean), US cents/lb, monthly
    "fred_PPORKUSDM_pork.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=PPORKUSDM",
    # USDA PSD Online (CSV Name "USDA PSD Online"): livestock and meat supply/trade by country and year
    "psd_livestock_csv.zip": "https://apps.fas.usda.gov/psdonline/downloads/psd_livestock_csv.zip",
}

APHIS_FILE = DATA / "aphis_hpai_detections_crosstab.csv"
APHIS_NOTE = """
USDA APHIS bird flu detections (outside the CSV) must be refreshed by hand:
  1. Open https://publicdashboards.dl.usda.gov/t/MRP_PUB/views/VS_Avian_HPAIConfirmedDetections2022/HPAI2022ConfirmedDetections
     (embedded on https://www.aphis.usda.gov/livestock-poultry-disease/avian/avian-influenza/hpai-detections/commercial-backyard-flocks)
  2. Download > Crosstab > sheet "X - Table by Confirmation Date" > CSV.
  3. Save it as data/aphis_hpai_detections_crosstab.csv (UTF-16, tab separated, as Tableau writes it).
"""


def fetch(name, url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read()
    (DATA / name).write_bytes(body)
    print(f"saved {name}: {len(body):,} bytes")


def main():
    for name, url in DOWNLOADS.items():
        fetch(name, url)
    if APHIS_FILE.exists():
        print(f"found {APHIS_FILE.name}: {APHIS_FILE.stat().st_size:,} bytes (downloaded by hand 20 Nov 2026)")
    else:
        print("MISSING", APHIS_FILE.name)
    print(APHIS_NOTE)


if __name__ == "__main__":
    main()

"""Download the keyless EIA files used by study 4 into data/.

Rerunnable: overwrites the files each time.
- dpr-data.xlsx: EIA Drilling Productivity Report data, rigs (Baker Hughes count,
  published by EIA) and oil/gas production by shale region, monthly.
- MCRFPUS2m.xls: US crude oil field production, monthly (thousand barrels/day).
- N9070US2m.xls: US dry natural gas production, monthly (MMcf).
- E_ERTRRO / E_ERTRRG: US oil-directed / gas-directed rigs, monthly.
"""
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)

FILES = {
    "dpr-data.xlsx": "https://www.eia.gov/petroleum/drilling/xls/dpr-data.xlsx",
    "MCRFPUS2m.xls": "https://www.eia.gov/dnav/pet/hist_xls/MCRFPUS2m.xls",
    "N9070US2m.xls": "https://www.eia.gov/dnav/ng/hist_xls/N9070US2m.xls",
    # US rotary rigs targeting oil / gas, monthly averages of the weekly
    # Baker Hughes count, republished by EIA (runs to the latest month).
    "E_ERTRRO_XR0_NUS_Cm.xls": "https://www.eia.gov/dnav/pet/hist_xls/E_ERTRRO_XR0_NUS_Cm.xls",
    "E_ERTRRG_XR0_NUS_Cm.xls": "https://www.eia.gov/dnav/pet/hist_xls/E_ERTRRG_XR0_NUS_Cm.xls",
}

for name, url in FILES.items():
    req = urllib.request.Request(url, headers={"User-Agent": "study-script/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
        with open(os.path.join(DATA, name), "wb") as f:
            f.write(body)
        print(f"OK   {name}  {len(body):,} bytes  from {url}")
    except Exception as e:  # report and carry on; do not retry around blocks
        print(f"FAIL {name}  {url}  -> {e}")

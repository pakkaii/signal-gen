"""Download the data for study 3 (European gas storage vs gas price).

Sources (all keyless):
- Eurostat database, dataset nrg_stk_gasm (Gas products stock levels - monthly data)
- World Bank Pink Sheet monthly Excel (CMO-Historical-Data-Monthly.xlsx)

AGSI gas storage was tried first; its API answers "Invalid or missing API key"
without a registered key, so it is not used (no sign-up, per the brief).
"""
import pathlib
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)

EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
FILES = {
    # EU-27 aggregate, all stock types, both units, all months
    "eurostat_nrg_stk_gasm_EU27.json":
        EUROSTAT + "nrg_stk_gasm?format=JSON&geo=EU27_2020&unit=MIO_M3",
    # Country-level closing stock (national territory), for coverage checks
    "eurostat_nrg_stk_gasm_countries.json":
        EUROSTAT + "nrg_stk_gasm?format=JSON&unit=MIO_M3&stk_flow=STKCL_NAT",
    "CMO-Historical-Data-Monthly.xlsx":
        "https://thedocs.worldbank.org/en/doc/18675f1d1639c7a34d463f59263ba0a2-"
        "0050012025/related/CMO-Historical-Data-Monthly.xlsx",
    # Probe only: saved so the results can show the AGSI refusal
    "agsi_probe.json": "https://agsi.gie.eu/api?type=eu",
}


PINK_PAGE = "https://www.worldbank.org/en/research/commodity-markets"


def current_pink_sheet_url():
    """The Pink Sheet file URL changes with each release; read it off the page."""
    import re
    req = urllib.request.Request(PINK_PAGE, headers={"User-Agent": "study-script/1.0"})
    try:
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
        links = re.findall(r'https://thedocs\.worldbank\.org[^"]*CMO-Historical-Data-Monthly\.xlsx',
                           html)
        if links:
            return links[0]
    except Exception as e:
        print("  could not read Pink Sheet page:", e)
    return None


def main():
    live = current_pink_sheet_url()
    if live:
        FILES["CMO-Historical-Data-Monthly.xlsx"] = live
    for name, url in FILES.items():
        print("GET", url)
        req = urllib.request.Request(url, headers={"User-Agent": "study-script/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                body = r.read()
        except Exception as e:  # keep going; analyse.py reports what is missing
            body = getattr(e, "read", lambda: b"")() or str(e).encode()
            print("  failed:", e)
        (DATA / name).write_bytes(body)
        print("  saved", name, len(body), "bytes")


if __name__ == "__main__":
    main()

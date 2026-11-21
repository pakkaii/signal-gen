"""Downloads the free signals for the European exporters test into data/ (no keys, no sign-ups).

Run:  .venv/Scripts/python -I studies/f_europe_exporters/get_data.py [--refresh]

  Eurostat Comext (dataset DS-045409, monthly exports by product and partner; SDMX API)
     NL 848620  machines for making chips                       -> ASML
     DK 30 (all pharmaceuticals), 3004, TOTAL: the insulin and hormone lines (300431, 300439) are confidential -> Novo Nordisk
     IT 87032410 new petrol cars over 3,000 cc; 87036010 / 87034010 new plug-in / other petrol hybrids -> Ferrari
     FR 22082012, 22082062  cognac in bottles and in bulk       -> Remy Cointreau
  Statistics Norway table 03024 (weekly salmon exports, tonnes and price)   -> Mowi
  ECB reference rates (USD, NOK per euro, monthly averages)
  RDW open data (Dutch vehicle register): Ferraris by month of first registration
Company figures are collected by get_reported.py.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C  # noqa: E402

REFRESH = "--refresh" in sys.argv
COMEXT = "https://ec.europa.eu/eurostat/api/comext/dissemination/sdmx/2.1/data/DS-045409/M.{rep}.{par}.{prod}.2.{ind}?startPeriod=2010-01&format=SDMX-CSV"
JOBS = {  # name: (reporter, products, indicators)
    "asml": ("NL", ["848620", "8486"], ["VALUE_IN_EUROS"]),
    "novo": ("DK", ["30", "3004", "TOTAL"], ["VALUE_IN_EUROS"]),
    "ferrari": ("IT", ["87032410", "87036010", "87034010"], ["VALUE_IN_EUROS", "SUPPLEMENTARY_QUANTITY"]),
    "remy": ("FR", ["22082012", "22082062"], ["VALUE_IN_EUROS", "SUPPLEMENTARY_QUANTITY"]),
}


def comext():
    for name, (rep, prods, inds) in JOBS.items():
        for prod in prods:
            for ind in inds:
                url = COMEXT.format(rep=rep, par="", prod=prod, ind=ind)
                try:
                    b = C.get(url, cache=f"comext/{name}_{prod}_{ind}.csv", refresh=REFRESH, timeout=300)
                    print(f"comext {name} {rep} {prod} {ind}: {b.count(10) - 1} rows; update stamp {b.split(b',')[9 + 1][:17].decode() if b.count(10) > 1 else ''}")
                except Exception as e:  # noqa: BLE001
                    print(f"comext {name} {rep} {prod} {ind}: FAILED {e!r}"[:200])


def ssb():
    q = {"query": [{"code": "VareGrupper2", "selection": {"filter": "item", "values": ["01", "02"]}},
                   {"code": "ContentsCode", "selection": {"filter": "item", "values": ["Vekt", "Kilopris"]}}],
         "response": {"format": "json-stat2"}}
    b = C.get("https://data.ssb.no/api/v0/en/table/03024", data=json.dumps(q).encode(), headers={"Content-Type": "application/json"},
              cache="ssb_03024.json", refresh=REFRESH)
    j = json.loads(b)
    weeks = list(j["dimension"]["Tid"]["category"]["index"])
    print("ssb 03024:", len(j["value"]), "values;", weeks[0], "to", weeks[-1], "| updated", j.get("updated"))


def ecb():
    for cur in ("USD", "NOK", "DKK"):
        b = C.get(f"https://data-api.ecb.europa.eu/service/data/EXR/M.{cur}.EUR.SP00.A?format=csvdata&startPeriod=2010-01", cache=f"ecb_{cur}.csv", refresh=REFRESH)
        print("ecb", cur, b.count(10) - 1, "months")


def rdw():
    url = ("https://opendata.rdw.nl/resource/m9d7-ebf2.json?$select=substring(datum_eerste_toelating,1,6)%20as%20ym,count(*)%20as%20n"
           "&$where=merk=%27FERRARI%27%20and%20voertuigsoort=%27Personenauto%27%20and%20datum_eerste_toelating=datum_eerste_tenaamstelling_in_nederland"
           "&$group=ym&$order=ym&$limit=5000")
    try:
        b = C.get(url, cache="rdw_ferrari_new.json", refresh=REFRESH)
        j = json.loads(b)
        print("rdw: months", len(j), j[-3:])
    except Exception as e:  # noqa: BLE001
        print("rdw FAILED", repr(e)[:300])


if __name__ == "__main__":
    for f in (ssb, ecb, rdw, comext):
        try:
            f()
        except Exception as e:  # noqa: BLE001
            print(f.__name__, "FAILED", repr(e)[:300])

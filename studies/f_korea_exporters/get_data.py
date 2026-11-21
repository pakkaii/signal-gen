"""Downloads for the Korean exporters deep test. Everything is keyless (or a public demo key).

Run:  .venv/Scripts/python -I studies/f_korea_exporters/get_data.py [comtrade] [ecos] [samsung] [wiki] [micron]
      (no argument = all). Files already in data/ are not downloaded again.

Sources
  comtrade  UN Comtrade public preview API (no key; one month per call, 500 rows a call).
            Korea's own monthly exports by HS code and partner, 2013-01 to 2025-12 (2026 not loaded yet).
  ecos      Bank of Korea ECOS API with its public demo key "sample" (no registration; 10 rows a call).
            Export value index by product (built from customs data, monthly to last month),
            export price index by product, and the monthly average won/dollar rate.
  samsung   Samsung Electronics earnings slides (PDF) from its investor-relations page.
  wiki      Wikimedia pageviews API, monthly views of company and brand pages.
  micron    SEC XBRL company facts for Micron (a peer that reports a month earlier).
  SK hynix releases are fetched by get_skhynix.py.
"""
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}


def get(url, tries=6, wait=4, binary=False):
    last = None
    for i in range(tries):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
            return raw if binary else raw.decode("utf-8")
        except Exception as e:  # 429 = rate limit: wait and retry
            last = e
            time.sleep(wait * (i + 1))
    raise last


# ------------------------------------------------------------------ UN Comtrade
HS = "190230,3304,8542,854232,8703"      # instant noodles (pasta, cooked/prepared); beauty and skin-care; chips; memory chips; cars
PARTNERS = "0,156,344,842"                # world, China, Hong Kong, United States


def comtrade():
    d = DATA / "comtrade"
    d.mkdir(exist_ok=True)
    for y in range(2013, 2027):
        for m in range(1, 13):
            p = f"{y}{m:02d}"
            f = d / f"{p}.json"
            if f.exists() or p > "202610":
                continue
            u = ("https://comtradeapi.un.org/public/v1/preview/C/M/HS?reporterCode=410"
                 f"&period={p}&cmdCode={HS}&flowCode=X&partnerCode={PARTNERS}")
            txt = get(u)
            j = json.loads(txt)
            if "data" not in j:
                print("comtrade", p, txt[:120])
                time.sleep(10)
                continue
            if j.get("count", 0) == 0:
                print("comtrade", p, "no rows (not yet loaded)")
                if p > "202512":
                    break
            else:
                f.write_text(txt, encoding="utf-8")
            time.sleep(4)
    # when each month was first loaded by Comtrade (not the Korean publication date)
    f = DATA / "comtrade_availability.json"
    if not f.exists():
        f.write_text(get("https://comtradeapi.un.org/public/v1/getDA/C/M/HS?reporterCode=410"), encoding="utf-8")


# ------------------------------------------------------------------ Bank of Korea ECOS (demo key)
ECOS = {
    # name: (table, item code, optional second item code)
    "fx_krw_usd": ("731Y004", "0000001", "0000100"),          # won per dollar, monthly average
    "xval_noodles": ("403Y001", "301152AA", None),            # export value index (2020=100)
    "xval_cosmetics": ("403Y001", "305622AA", None),
    "xval_semis": ("403Y001", "3091AA", None),
    "xval_cars": ("403Y001", "312111AA", None),
    "xvol_semis": ("403Y002", "3091AA", None),                # export volume index
    "xvol_noodles": ("403Y002", "301152AA", None),
    "xvol_cosmetics": ("403Y002", "305622AA", None),
    "xpx_dram": ("402Y016", "30911201AA", "D"),               # export price index, dollar basis
    "xpx_flash": ("402Y016", "30911202AA", "D"),
    "xpx_noodles": ("402Y016", "30115201AA", "D"),
    "xpx_cosmetics": ("402Y016", "30562201AA", "D"),
    "xval_total": ("403Y001", "*AA", None),
}


def ecos_series(table, item, item2, start="201201", end="202610"):
    rows, s = [], 1
    code = item + ("/" + item2 if item2 else "")
    while True:
        u = f"https://ecos.bok.or.kr/api/StatisticSearch/sample/json/kr/{s}/{s + 9}/{table}/M/{start}/{end}/{code}"
        j = json.loads(get(u))
        if "StatisticSearch" not in j:
            if s == 1:
                print("ecos", table, code, str(j)[:150])
            break
        rows += j["StatisticSearch"]["row"]
        if s + 9 >= j["StatisticSearch"]["list_total_count"]:
            break
        s += 10
        time.sleep(0.3)
    return rows


def ecos(extra=None):
    d = DATA / "ecos"
    d.mkdir(exist_ok=True)
    todo = dict(ECOS)
    todo.update(extra or {})
    for name, (table, item, item2) in todo.items():
        f = d / f"{name}.json"
        if f.exists():
            continue
        rows = ecos_series(table, item, item2)
        print("ecos", name, len(rows), rows[0]["ITEM_NAME1"] if rows else "")
        if rows:
            f.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")


# ------------------------------------------------------------------ Samsung slides
def samsung():
    d = DATA / "samsung"
    d.mkdir(exist_ok=True)
    page = get("https://www.samsung.com/global/ir/financial-information/earnings-release/")
    (DATA / "samsung_ir_page.html").write_text(page, encoding="utf-8")
    for path in sorted(set(re.findall(r"ir/docs/[^\"']*conference_eng[^\"']*\.pdf", page))):
        f = d / path.split("/")[-1]
        if f.exists():
            continue
        try:
            f.write_bytes(get("https://images.samsung.com/is/content/samsung/assets/global/" + path, binary=True, tries=2))
        except Exception as e:
            print("samsung", path, e)
        time.sleep(1)


# ------------------------------------------------------------------ Wikipedia pageviews
WIKI = {"samyang": [("en", "Samyang_Foods"), ("en", "Buldak"), ("ko", "삼양식품"), ("ko", "불닭볶음면")],
        "skhynix": [("en", "SK_Hynix"), ("ko", "SK하이닉스")],
        "samsung_mem": [("en", "Samsung_Electronics"), ("ko", "삼성전자")],
        "apr": [("en", "APR_(company)"), ("ko", "에이피알")],
        "nongshim": [("en", "Nongshim"), ("en", "Shin_Ramyun"), ("ko", "농심")]}


def wiki():
    d = DATA / "wiki"
    d.mkdir(exist_ok=True)
    for co, pages in WIKI.items():
        for lang, title in pages:
            f = d / f"{co}__{lang}__{urllib.parse.quote(title, safe='')[:60].replace('%', '')}.json"
            if f.exists():
                continue
            u = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
                 f"{lang}.wikipedia/all-access/user/{urllib.parse.quote(title, safe='')}/monthly/2015070100/2026103100")
            try:
                f.write_text(get(u, tries=2), encoding="utf-8")
            except Exception as e:
                print("wiki", lang, title, e)
            time.sleep(0.5)


# ------------------------------------------------------------------ Micron (SEC XBRL)
def micron():
    f = DATA / "micron_revenues.json"
    if f.exists():
        return
    for tag in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"):
        try:
            (DATA / f"micron_{tag}.json").write_text(
                get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK0000723125/us-gaap/{tag}.json", tries=2), encoding="utf-8")
        except Exception as e:
            print("micron", tag, e)
        time.sleep(0.5)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    want = [a for a in sys.argv[1:] if not a.startswith("-")] or ["comtrade", "ecos", "samsung", "wiki", "micron"]
    for w in want:
        print("==", w, flush=True)
        globals()[w]()

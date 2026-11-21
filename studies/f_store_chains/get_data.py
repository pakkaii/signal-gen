"""Downloads for the pooled store-and-restaurant-chain deep test (studies/f_store_chains).

Run all steps in order, or name some:
  .venv/Scripts/python -I studies/f_store_chains/get_data.py [sec] [wiki] [tranco] [hiring] [census] [eia]

sec      SEC EDGAR, keyless (SEC asks for a plain User-Agent and under 10 requests a second):
         the ticker-to-CIK table, each company's XBRL "companyfacts" JSON (every tagged figure
         in its 10-Q and 10-K filings) and its "submissions" JSON (the list of filings, used
         for the date of each earnings release: 8-K item 2.02).
wiki     Wikimedia REST pageviews API: daily views by people (agent "user", which leaves out
         known bots) of each brand's English Wikipedia article, from 1 July 2015. Free and
         open (CC0 data); one request per article title, one a second.
tranco   Tranco list (https://tranco-list.eu, free with citation: Le Pochat et al., NDSS 2019):
         the daily top-one-million web domain ranking. ONE list a month (the 15th) from
         December 2018; only the ranks of the panel's domains are kept, the list itself is
         not saved. One list every few seconds.
hiring   Indeed Hiring Lab job postings tracker (GitHub hiring-lab/job_postings_tracker,
         CC BY 4.0): daily US job-postings index by sector, from February 2020.
census   US Census Bureau advance monthly retail and food-services sales by kind of business
         (https://www.census.gov/retail/marts/www/adv<code>.txt; public domain). These files
         hold the latest revised figures, not the first prints.
eia      EIA weekly US regular gasoline retail price (public domain), for the fuel sellers.

Not fetched: the Census API (now needs a registered key), Google Trends (no keyless API),
app-store ranks and Similarweb (no free history). See studies/collector_list.csv.

Rerunnable: sec, hiring, census and eia are refreshed on each run; wiki and tranco skip what
is already saved.
"""
import csv
import io
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from companies import COMPANIES, CENSUS_NAMES   # noqa: E402

DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "study-script/1.0 (python urllib)"}     # no personal details, as in f_refiners


def get(url, timeout=180, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404) or k == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if k == tries - 1:
                raise
        time.sleep(5 * (k + 1))


# ---------------------------------------------------------------- SEC EDGAR
# Companies no longer in SEC's ticker table in November 2026 (names checked against the submissions JSON):
# Sleep Number (now SNBRQ, deregistered August 2026), Leslie's (now LESLQ), Mister Car Wash (deregistered May 2026).
CIK_OVERRIDES = {"SNBR": 827187, "LESL": 1821806, "MCW": 1853513}


def sec(only=None):
    d = DATA / "sec"
    d.mkdir(exist_ok=True)
    tick = json.loads(get("https://www.sec.gov/files/company_tickers.json"))
    cik = {v["ticker"]: int(v["cik_str"]) for v in tick.values()}
    cik.update(CIK_OVERRIDES)
    (d / "ciks.json").write_text(json.dumps({t: cik.get(t) for t in COMPANIES}, indent=1))
    for t in COMPANIES:
        if only and t not in only:
            continue
        if t not in cik:
            print("SEC: no CIK for ticker", t, flush=True)
            continue
        c = f"CIK{cik[t]:010d}"
        time.sleep(0.4)
        (d / f"{t}_facts.json").write_bytes(get(f"https://data.sec.gov/api/xbrl/companyfacts/{c}.json"))
        time.sleep(0.4)
        subs = json.loads(get(f"https://data.sec.gov/submissions/{c}.json"))
        blocks = [subs["filings"]["recent"]]
        for f in subs["filings"].get("files", []):
            time.sleep(0.4)
            blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
        rows = sorted({(b["filingDate"][i], b["form"][i], b["accessionNumber"][i], b["items"][i], b["reportDate"][i])
                       for b in blocks for i in range(len(b["form"]))
                       if b["form"][i] in ("8-K", "8-K/A", "10-Q", "10-K", "10-KT", "10-Q/A", "10-K/A") and b["filingDate"][i] >= "2013-01-01"})
        with open(d / f"{t}_filings.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["filing_date", "form", "accession", "items", "report_date"])
            w.writerows(rows)
        print("SEC", t, c, subs.get("name"), len(rows), "filings", flush=True)


# ---------------------------------------------------------------- Wikipedia pageviews
def wiki():
    d = DATA / "wiki"
    d.mkdir(exist_ok=True)
    end = time.strftime("%Y%m%d", time.gmtime(time.time() - 2 * 86400))
    for t, row in COMPANIES.items():
        for title in row[3]:
            out = d / f"{t}__{urllib.parse.quote(title, safe='')}.csv"
            if out.exists():
                continue
            url = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
                   + urllib.parse.quote(title, safe="") + f"/daily/20150701/{end}")
            time.sleep(1.0)
            try:
                items = json.loads(get(url))["items"]
            except urllib.error.HTTPError as e:
                print("wiki", t, title, "HTTP", e.code, flush=True)
                continue
            with open(out, "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["date", "views"])
                for it in items:
                    ts = it["timestamp"]
                    w.writerow([f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}", it["views"]])
            print("wiki", t, title, len(items), "days", flush=True)


# ---------------------------------------------------------------- Tranco
def tranco():
    d = DATA / "tranco"
    d.mkdir(exist_ok=True)
    want = {row[4] for row in COMPANIES.values()} | {"burlingtoncoatfactory.com", "vioc.com", "tjmaxx.com", "ihop.com",
                                                     "rossdressforless.com", "lesliespool.com", "walmart.com"}
    y, m = 2018, 12
    now = time.gmtime()
    while (y, m) <= (now.tm_year, now.tm_mon):
        for day in (15, 16, 14, 17, 13):
            date = f"{y}-{m:02d}-{day:02d}"
            if date >= time.strftime("%Y-%m-%d", now):
                break
            out = d / f"{y}-{m:02d}.csv"
            if out.exists():
                break
            time.sleep(1.5)
            try:
                meta = json.loads(get(f"https://tranco-list.eu/api/lists/date/{date}"))
            except urllib.error.HTTPError as e:
                print("tranco", date, "HTTP", e.code, flush=True)
                continue
            if not meta.get("available") or not meta.get("download"):
                print("tranco", date, "not available", flush=True)
                continue
            time.sleep(1.5)
            try:
                body = get(meta["download"], timeout=600)
            except urllib.error.HTTPError as e:
                print("tranco", date, "download HTTP", e.code, flush=True)
                continue
            if body[:2] == b"PK":
                with zipfile.ZipFile(io.BytesIO(body)) as z:
                    body = z.read(z.namelist()[0])
            found, n = [], 0
            for line in body.decode("utf-8", "replace").splitlines():
                n += 1
                r, _, dom = line.partition(",")
                if dom in want:
                    found.append((date, meta["list_id"], dom, r))
            with open(out, "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["list_date", "list_id", "domain", "rank"])
                w.writerows(found)
            print("tranco", date, meta["list_id"], n, "domains in list,", len(found), "of ours found;",
                  "providers:", ",".join(meta.get("configuration", {}).get("providers", [])), flush=True)
            break
        m += 1
        if m == 13:
            y, m = y + 1, 1


# ---------------------------------------------------------------- Indeed, Census, EIA
def hiring():
    body = get("https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/master/US/job_postings_by_sector_US.csv")
    (DATA / "indeed_job_postings_by_sector_US.csv").write_bytes(body)
    print("Indeed Hiring Lab sector postings", len(body), "bytes", flush=True)


def census():
    d = DATA / "census"
    d.mkdir(exist_ok=True)
    for code, name in CENSUS_NAMES.items():
        time.sleep(0.5)
        body = get(f"https://www.census.gov/retail/marts/www/adv{code}00.txt")
        (d / f"adv{code}00.txt").write_bytes(body)
        print("Census", code, name, len(body), "bytes", flush=True)


def eia():
    body = get("https://www.eia.gov/dnav/pet/hist_xls/EMM_EPMR_PTE_NUS_DPGw.xls")
    (DATA / "EMM_EPMR_PTE_NUS_DPGw.xls").write_bytes(body)
    print("EIA weekly US regular gasoline price", len(body), "bytes", flush=True)


if __name__ == "__main__":
    steps = sys.argv[1:] or ["sec", "census", "eia", "hiring", "wiki", "tranco"]
    for s in steps:
        {"sec": sec, "wiki": wiki, "tranco": tranco, "hiring": hiring, "census": census, "eia": eia}[s]()

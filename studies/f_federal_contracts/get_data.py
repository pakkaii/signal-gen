"""Downloads for the federal-contracts deep test (studies/f_federal_contracts).

  .venv/Scripts/python -I studies/f_federal_contracts/get_data.py [sec] [mms] [usa] [check] [TICKER ...]

sec    SEC EDGAR (keyless; plain User-Agent; under 10 requests a second): each company's XBRL
       "companyfacts" JSON and the list of its filings (for 8-K item 2.02 release dates).
mms    Maximus only: the Financial_Report.xlsx that SEC builds for every 10-Q and 10-K, which holds
       the segment table (segment revenue is not in companyfacts).
usa    USAspending API (https://api.usaspending.gov, keyless, US government data, free to use).
       Per company: (1) the list of recipients its search terms match
       (/api/v2/search/spending_by_category/recipient/), saved for recipients.csv; (2) ONE
       transaction download (/api/v2/download/transactions/) of every contract action (award
       types A to D) for those terms, with the action date, the dollars obligated, the awarding
       agency and the date the action was first reported (initial_report_date). One request at a
       time, at least a second apart; the generated file is polled every 10 seconds.
check  USAspending spending-over-time by month for Defense and three civilian departments, this
       year and last, to show how complete the latest months are today (the publication lag).

Rerunnable: usa skips companies whose file is already saved (delete the file to refresh).
"""
import csv
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from companies import COMPANIES   # noqa: E402

DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "study-script/1.0 (python urllib)"}     # no personal details, as in f_store_chains
API = "https://api.usaspending.gov"
CONTRACTS = ["A", "B", "C", "D"]
TODAY = time.strftime("%Y-%m-%d")
COLS = ["award_id_piid", "modification_number", "action_date", "federal_action_obligation", "awarding_agency_name",
        "awarding_sub_agency_name", "recipient_name", "recipient_uei", "recipient_parent_name", "initial_report_date",
        "last_modified_date", "period_of_performance_start_date", "period_of_performance_current_end_date"]


def get(url, body=None, timeout=300, tries=4):
    for k in range(tries):
        try:
            h = dict(UA)
            if body is not None:
                h["Content-Type"] = "application/json"
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403, 404, 422) or k == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if k == tries - 1:
                raise
        time.sleep(10 * (k + 1))


def sec():
    d = DATA / "sec"
    d.mkdir(exist_ok=True)
    tick = json.loads(get("https://www.sec.gov/files/company_tickers.json"))
    cik = {v["ticker"]: int(v["cik_str"]) for v in tick.values()}
    (d / "ciks.json").write_text(json.dumps({t: cik.get(t) for t in COMPANIES}, indent=1))
    for t in COMPANIES:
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


def mms():
    d = DATA / "mms_reports"
    d.mkdir(exist_ok=True)
    cik = json.loads((DATA / "sec" / "ciks.json").read_text())["MMS"]
    for f in csv.DictReader(open(DATA / "sec" / "MMS_filings.csv")):
        if f["form"] not in ("10-Q", "10-K") or f["report_date"] < "2014-10-01":
            continue
        out = d / f"{f['report_date']}_{f['form']}_{f['accession']}.xlsx"
        if out.exists():
            continue
        time.sleep(0.4)
        try:
            out.write_bytes(get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{f['accession'].replace('-', '')}/Financial_Report.xlsx"))
            print("MMS report", f["report_date"], f["form"], flush=True)
        except urllib.error.HTTPError as e:
            # filings from mid-2025 have no workbook: take the rendered segment pages (R<n>.htm) instead
            base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{f['accession'].replace('-', '')}/"
            if list(d.glob(f"{f['report_date']}_{f['form']}_{f['accession']}_R*.htm")):
                continue
            time.sleep(0.4)
            summ = get(base + "FilingSummary.xml").decode("utf8", "replace")
            n = 0
            for rep in re.findall(r"<Report[ >].*?</Report>", summ, flags=re.S):
                short = re.search(r"<ShortName>(.*?)</ShortName>", rep, flags=re.S)
                page = re.search(r"<HtmlFileName>(R\d+\.htm)</HtmlFileName>", rep)
                if short and page and "egment" in short.group(1) and "(Details)" in short.group(1):
                    time.sleep(0.4)
                    (d / f"{f['report_date']}_{f['form']}_{f['accession']}_{page.group(1)}").write_bytes(get(base + page.group(1)))
                    n += 1
            print("MMS report", f["report_date"], f["form"], "workbook HTTP", e.code, "->", n, "segment pages", flush=True)


def usa(only=None):
    d = DATA / "usa"
    d.mkdir(exist_ok=True)
    for t, c in COMPANIES.items():
        if only and t not in only:
            continue
        out = d / f"{t}_transactions.zip"
        if out.exists():
            print("USAspending", t, "already saved", flush=True)
            continue
        filt = {"recipient_search_text": c["terms"], "award_type_codes": CONTRACTS,
                "time_period": [{"start_date": c["usa_start"], "end_date": TODAY}]}
        rec, page = [], 1
        while True:
            time.sleep(1.0)
            r = json.loads(get(API + "/api/v2/search/spending_by_category/recipient/", {"filters": filt, "limit": 100, "page": page}))
            rec += r["results"]
            if not r["page_metadata"]["hasNext"] or page >= 10:
                break
            page += 1
        (d / f"{t}_recipients.json").write_text(json.dumps(rec))
        time.sleep(1.0)
        n = json.loads(get(API + "/api/v2/download/count/", {"filters": filt}))
        print("USAspending", t, len(rec), "recipients matched;", n.get("calculated_count"), "transactions", flush=True)
        if n.get("rows_gt_limit"):
            print("  over the 500,000-row download limit: skipped", flush=True)
            continue
        time.sleep(1.0)
        job = json.loads(get(API + "/api/v2/download/transactions/", {"filters": filt, "columns": COLS, "file_format": "csv"}))
        s = {}
        for k in range(360):
            time.sleep(10)
            s = json.loads(get(API + "/api/v2/download/status/?file_name=" + job["file_name"]))
            if s.get("status") in ("finished", "failed"):
                break
        if s.get("status") != "finished":
            print("  download", s.get("status"), s.get("message"), flush=True)
            continue
        time.sleep(1.0)
        out.write_bytes(get(s["file_url"], timeout=900))
        (d / f"{t}_download.json").write_text(json.dumps({"downloaded": TODAY, "file_url": s["file_url"], "rows": s.get("total_rows"), "filters": filt}))
        print("  saved", s.get("total_rows"), "rows,", out.stat().st_size, "bytes", flush=True)


def check():
    out = []
    for ag in ("Department of Defense", "Department of Health and Human Services", "Department of Veterans Affairs", "Department of Homeland Security"):
        for a, b in (("2025-06-01", "2025-11-30"), ("2026-06-01", TODAY)):
            time.sleep(1.0)
            r = json.loads(get(API + "/api/v2/search/spending_over_time/", {"group": "month", "filters": {
                "award_type_codes": CONTRACTS, "time_period": [{"start_date": a, "end_date": b}],
                "agencies": [{"type": "awarding", "tier": "toptier", "name": ag}]}}))
            for x in r["results"]:
                fy, m = int(x["time_period"]["fiscal_year"]), int(x["time_period"]["month"])
                cal = f"{fy - 1 if m <= 3 else fy}-{(m + 8) % 12 + 1:02d}"
                out.append({"agency": ag, "month": cal, "obligations_usd_m": round(x["aggregated_amount"] / 1e6, 1), "as_seen_on": TODAY})
    with open(DATA / "usa" / "recent_months_check.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r, flush=True)


if __name__ == "__main__":
    steps = sys.argv[1:] or ["sec", "mms", "usa", "check"]
    only = [s for s in steps if s in COMPANIES]
    for s in steps:
        if s == "usa":
            usa(only or None)
        elif s in ("sec", "mms", "check"):
            {"sec": sec, "mms": mms, "check": check}[s]()

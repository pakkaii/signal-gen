"""Downloads for the US airlines deep test. Rerunnable: anything already in data/ is not fetched again.

    python -I get_data.py ontime     BTS on-time files (transtats.bts.gov/PREZIP), January 2018 on
    python -I get_data.py sec        SEC EDGAR: filing lists and results releases (8-K item 2.02)
    python -I get_data.py extra      one-off page reads for source_notes.md (robots files, terms pages)

Rules kept here
  * one downloader per host at a time: a lock file data/_lock_<host> is held for the whole run and
    names the process that holds it; a second copy stops at once
  * at least 6.5 seconds between requests to one host; every request is written to data/requests.log
  * plain generic User-Agent, no cookies, no log-in, no personal detail anywhere
    (sec.gov gets the same string the other studies in this repository use)
  * the big on-time zips are reduced on arrival to a small airline-by-day table (data/bts/daily)
"""
import calendar
import csv
import datetime as dt
import io
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
LOG = DATA / "requests.log"
GAP = 6.5
UA_SEC = "study-script/1.0 (python urllib)"      # exactly as f_store_chains, f_federal_contracts, c_boeing
UA = "research-script/1.0"
FIRST = (2018, 1)                                 # first on-time month fetched (2018 is the year-ago base for 2019)

# company -> (SEC company number, name)
SEC = {"LUV": (92380, "Southwest Airlines"), "AAL": (6201, "American Airlines"),
       "ALK": (766421, "Alaska Air Group"), "JBLU": (1158463, "JetBlue"),
       "SKYW": (793733, "SkyWest"), "ALGT": (1362468, "Allegiant"),
       "SAVE": (1498710, "Spirit"), "ULCC": (1670076, "Frontier")}

_last = {}
_locks = []


def lock(host):
    p = DATA / ("_lock_" + host.replace(":", "_"))
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        sys.exit(f"another downloader holds {p.name} ({p.read_text()!r}); not starting a second one")
    os.write(fd, f"pid {os.getpid()} since {time.strftime('%Y-%m-%d %H:%M:%S')}".encode())
    os.close(fd)
    _locks.append(p)


def unlock():
    for p in _locks:
        try:
            p.unlink()
        except OSError:
            pass


def fetch(url, dest=None, stop_at=None, cap=None, timeout=120):
    """One GET. Returns (status, bytes or None). With dest, streams to the file.
    stop_at: list of byte markers; reading stops soon after the first one is seen (for SEC
    full-submission files, where pictures follow the text documents)."""
    host = urllib.parse.urlparse(url).netloc
    wait = GAP - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": UA_SEC if host.endswith("sec.gov") else UA})
    code, body, n = -1, None, 0
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            code = r.status
            if dest is not None:
                tmp = pathlib.Path(str(dest) + ".part")
                with open(tmp, "wb") as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        f.write(b)
                        n += len(b)
                tmp.replace(dest)
            else:
                chunks = []
                tail = b""
                while True:
                    b = r.read(1 << 18)
                    if not b:
                        break
                    chunks.append(b)
                    n += len(b)
                    if stop_at and any(m in tail + b for m in stop_at):
                        break
                    if cap and n > cap:
                        break
                    tail = b[-40:]
                body = b"".join(chunks)
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:  # noqa: BLE001  (logged, reported, never retried in a loop)
        code = -1
        print("   error", repr(e)[:120])
    _last[host] = time.time()
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}\t{host}\tGET\t{code}\t{n}\t{url}\n")
    return code, body


# ------------------------------------------------------------------ BTS on-time
PREZIP = "https://transtats.bts.gov/PREZIP/"
NAME = "On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{y}_{m}.zip"
USE = ["FlightDate", "Reporting_Airline", "Cancelled", "Diverted", "Flights", "Distance",
       "CancellationCode", "Origin", "Dest"]


def reduce_zip(zp, out):
    """One month's zip -> airline-by-day rows: scheduled, cancelled, diverted, miles of flown flights,
    and flights touching Hawaii (HNL OGG KOA LIH ITO), kept for the Alaska/Hawaiian scope check."""
    import pandas as pd
    z = zipfile.ZipFile(zp)
    info = [i for i in z.infolist() if i.filename.lower().endswith(".csv")][0]
    df = pd.read_csv(io.TextIOWrapper(z.open(info), encoding="latin-1"), usecols=USE, low_memory=False)
    df["flown"] = df["Flights"] * (1 - df["Cancelled"])
    df["miles_flown"] = df["Distance"] * df["flown"]
    hi = {"HNL", "OGG", "KOA", "LIH", "ITO"}
    df["hawaii_flown"] = df["flown"] * (df["Origin"].isin(hi) | df["Dest"].isin(hi))
    g = df.groupby(["Reporting_Airline", "FlightDate"]).agg(
        scheduled=("Flights", "sum"), cancelled=("Cancelled", "sum"), diverted=("Diverted", "sum"),
        flown=("flown", "sum"), miles_flown=("miles_flown", "sum"), hawaii_flown=("hawaii_flown", "sum")).reset_index()
    g["file_internal_date"] = "%04d-%02d-%02d" % info.date_time[:3]
    g["rows_in_file"] = len(df)
    g.to_csv(out, index=False)
    return len(df), g["Reporting_Airline"].nunique()


def ontime():
    lock("transtats.bts.gov")
    (DATA / "bts" / "zips").mkdir(parents=True, exist_ok=True)
    (DATA / "bts" / "daily").mkdir(parents=True, exist_ok=True)
    idx = DATA / "bts" / f"prezip_index_{dt.date.today():%Y%m%d}.html"
    if not idx.exists():
        code, body = fetch(PREZIP)
        if code != 200:
            sys.exit(f"directory listing refused: {code}")
        idx.write_bytes(body)
    t = idx.read_text(encoding="utf-8", errors="replace")
    stamps = {}
    for d, tm, sz, n in re.findall(r'(\d+/\d+/\d+)\s+(\d+:\d+ [AP]M)\s+(\d+) <A HREF="[^"]*">([^<]+)</A>', t):
        m = re.match(r"On_Time_Reporting_Carrier_On_Time_Performance_1987_present_(\d{4})_(\d+)\.zip$", n)
        if m:
            mm, dd, yy = map(int, d.split("/"))
            stamps[(int(m.group(1)), int(m.group(2)))] = (dt.date(yy, mm, dd), int(sz))
    with open(HERE / "ontime_release_dates.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "month", "listing_stamp", "days_after_month_end", "zip_bytes", "stamp_usable", "listing_read_on"])
        for (y, m), (d, sz) in sorted(stamps.items()):
            if (y, m) < FIRST:
                continue
            end = dt.date(y, m, calendar.monthrange(y, m)[1])
            lag = (d - end).days
            # stamps of months before January 2019, and any stamp more than 150 days late, are later re-stamps
            w.writerow([y, m, d, lag, sz, int((y, m) >= (2019, 1) and lag <= 150), idx.stem[-8:]])
    todo = [k for k in sorted(stamps) if k >= FIRST]
    total = sum(stamps[k][1] for k in todo)
    print(f"{len(todo)} monthly files listed from {FIRST}, {total/1e9:.2f} GB in all")
    for y, m in todo:
        zp = DATA / "bts" / "zips" / NAME.format(y=y, m=m)
        out = DATA / "bts" / "daily" / f"ontime_{y}_{m:02d}.csv"
        if out.exists():
            continue
        if not (zp.exists() and zp.stat().st_size == stamps[(y, m)][1]):
            code, _ = fetch(PREZIP + NAME.format(y=y, m=m), dest=zp, timeout=300)
            if code != 200:
                print("  FAILED", y, m, code)
                continue
        try:
            n, c = reduce_zip(zp, out)
            print(f"  {y}-{m:02d}: {n} flights, {c} airlines", flush=True)
        except Exception as e:  # noqa: BLE001
            print("  could not read", zp.name, repr(e)[:100])


# ------------------------------------------------------------------ SEC
# The first attempt asked for each filing's single-file ".txt" version (one request per filing);
# www.sec.gov answered 403 to all 11 such requests. The way the other studies read filings
# (index.json, then the exhibit) is accepted, so that is what is used: two requests per filing.
# To stay near 400 requests on www.sec.gov, results releases are read for six companies only
# (FULL); Allegiant and Spirit are listed (their 8-K lists come from the filing list alone).
FULL = ["LUV", "AAL", "SKYW", "JBLU", "ALK", "ULCC"]
SINCE = "2018-03-01"       # the Q1 to Q3 2018 releases give the 2017 comparatives
# Second sitting: to keep www.sec.gov near 400 requests, Frontier is read from its Q4 2021 release on
# (it listed in April 2021; its quarters before 2024 fall in 2020 to 2023 anyway).
SINCE_BY = {"ULCC": "2022-01-01"}


def pick_exhibit(items, primary):
    htm = [(d["name"], int(d["size"] or 0)) for d in items
           if d["name"].lower().endswith((".htm", ".html")) and "index" not in d["name"].lower() and d["name"] != primary]
    if not htm:
        return None
    named = [h for h in htm if re.search(r"99[-_.]?1|ex[-_]?99(?![-_.]?[2-9])|earningsrelease|pressrelease|^er-|xerdoc", h[0].lower())]
    return max(named or htm, key=lambda h: h[1])[0]


def sec():
    lock("sec.gov")
    sd = DATA / "sec"
    sd.mkdir(parents=True, exist_ok=True)
    allrows = []
    for tick, (cik, name) in SEC.items():
        sub = sd / f"sub_{cik}.json"
        if not sub.exists():
            code, body = fetch(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
            if code != 200:
                print("  filing list refused", tick, code)
                continue
            sub.write_bytes(body)
        r = json.loads(sub.read_text())["filings"]["recent"]
        for i in range(len(r["form"])):
            if r["form"][i] in ("8-K", "8-K/A") and r["filingDate"][i] >= "2018-01-01":
                allrows.append([tick, r["filingDate"][i], r["form"][i], r["items"][i], r["accessionNumber"][i],
                                r["primaryDocument"][i]])
    with open(HERE / "sec_8k_list.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["company", "filing_date", "form", "items", "accession", "primary_document"])
        w.writerows(sorted(allrows))
    want = [r for r in sorted(allrows) if "2.02" in r[3] and r[2] == "8-K" and r[0] in FULL
            and r[1] >= SINCE_BY.get(r[0], SINCE)]
    want += [r for r in sorted(allrows) if r[4] in EXTRA_FILINGS]
    print(len(want), "filings to read", flush=True)
    refused = 0
    for tick, date, form, items, acc, primary in want:
        cik = SEC[tick][0]
        d = sd / tick
        d.mkdir(exist_ok=True)
        done = d / f"{date}_{acc}.done"
        if done.exists():
            continue
        base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/"
        ip = d / f"{date}_{acc}_index.json"
        if not ip.exists():
            code, body = fetch(base + "index.json")
            if code != 200:
                print("  FAILED index", tick, date, code, flush=True)
                refused += 1
                if refused >= 3:
                    sys.exit("three refusals: stopping, not retrying")
                continue
            ip.write_bytes(body)
        name = pick_exhibit(json.loads(ip.read_text())["directory"]["item"], primary)
        if acc in EXTRA_FILINGS and name is None:
            name = primary
        if name is None:
            done.write_text("no exhibit")
            continue
        code, body = fetch(base + name)
        if code != 200 or not body:
            print("  FAILED doc", tick, date, code, flush=True)
            refused += 1
            if refused >= 3:
                sys.exit("three refusals: stopping, not retrying")
            continue
        (d / f"{date}_{acc}_{name}").write_bytes(body)
        done.write_text(name)
        print(f"  {tick} {date} items {items}: {name} {len(body)//1000} kB", flush=True)


EXTRA_FILINGS = set()      # accession numbers of filings other than results releases read for the pre-announcement check
_ef = HERE / "extra_filings.txt"
if _ef.exists():
    EXTRA_FILINGS = {x.strip() for x in _ef.read_text().split() if x.strip()}


# ------------------------------------------------------------------ one-off page reads
EXTRA_PAGES = []           # (host lock, url, file name) filled from extra_pages.csv
_ep = HERE / "extra_pages.csv"
if _ep.exists():
    EXTRA_PAGES = [r for r in csv.reader(open(_ep)) if r and not r[0].startswith("#")]


def extra():
    (DATA / "pages").mkdir(parents=True, exist_ok=True)
    for host in sorted({r[0] for r in EXTRA_PAGES}):
        lock(host)
    for host, url, name in EXTRA_PAGES:
        p = DATA / "pages" / name
        if p.exists():
            continue
        code, body = fetch(url, cap=3_000_000)
        p.write_bytes(body or f"HTTP {code}".encode())
        print(code, url, len(body or b""))


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    try:
        {"ontime": ontime, "sec": sec, "extra": extra}[sys.argv[1]]()
    finally:
        unlock()

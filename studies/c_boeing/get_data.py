"""Downloads for the Boeing deep test (studies/c_boeing).

Run:  .venv/Scripts/python -I studies/c_boeing/get_data.py [sec] [dates] [airbus]

sec     SEC EDGAR, keyless (plain User-Agent, well under 10 requests a second): Boeing's list of
        filings (CIK 12927) and, for every earnings 8-K (item 2.02) filed from January 2015,
        the press-release exhibit (EX-99.1). That exhibit holds the Commercial Airplanes revenue
        and the table of deliveries by programme for the quarter. Saved as data/sec/<date>_ex99.htm.
dates   The dates of Boeing's quarterly deliveries press releases, from the news list of
        Boeing's investor site (robots.txt allows it, crawl delay 10 seconds; see dates()).
airbus  Nothing is downloaded: the Airbus deliveries used as a cross-check are read from
        studies/c_airbus/data (already collected by that study).

Rerunnable: files already saved are skipped.
"""
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request
import urllib.robotparser

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
SEC = DATA / "sec"
SEC.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "study-script/1.0 (python urllib)"}     # generic, no personal details
CIK = 12927
PAUSE = 0.4                                                  # about 2.5 requests a second


def get(url, timeout=120, tries=3):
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


def filings():
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{CIK:010d}.json"))
    (DATA / "submissions.json").write_text(json.dumps(sub))
    blocks = [sub["filings"]["recent"]]
    for f in sub["filings"]["files"]:
        time.sleep(PAUSE)
        blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
    rows = []
    for b in blocks:
        for i, form in enumerate(b["form"]):
            if form == "8-K" and "2.02" in b["items"][i] and b["filingDate"][i] >= "2015-01-01":
                rows.append({"filing_date": b["filingDate"][i], "accession": b["accessionNumber"][i],
                             "primary": b["primaryDocument"][i]})
    rows.sort(key=lambda r: r["filing_date"])
    return rows


def sec():
    rows = filings()
    out = []
    for r in rows:
        acc = r["accession"].replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc}/"
        dest = SEC / f"{r['filing_date']}_ex99.htm"
        meta = SEC / f"{r['filing_date']}_index.json"
        if not meta.exists():
            time.sleep(PAUSE)
            meta.write_bytes(get(base + "index.json"))
        items = json.loads(meta.read_text())["directory"]["item"]
        names = [i["name"] for i in items if i["name"].lower().endswith((".htm", ".html"))
                 and i["name"] != r["primary"] and "index" not in i["name"].lower()]
        # the press release is the largest exhibit that is not the 8-K cover page
        sizes = {i["name"]: int(i["size"] or 0) for i in items if i["name"] in names}
        if not names:
            print("no exhibit found", r)
            continue
        pick = max(names, key=lambda n: sizes.get(n, 0))
        if not dest.exists():
            time.sleep(PAUSE)
            dest.write_bytes(get(base + pick))
        out.append({**r, "exhibit_url": base + pick})
        print(r["filing_date"], pick, dest.stat().st_size)
    (DATA / "earnings_filings.json").write_text(json.dumps(out, indent=1))


def dates():
    """Dates of Boeing's quarterly deliveries press releases. Boeing does not file them with the
    SEC, so they come from the news list of Boeing's investor site (investors.boeing.com), whose
    robots.txt allows all readers with a crawl delay of 10 seconds. One request per year, 11
    seconds apart, plain User-Agent. (www.boeing.com's orders-and-deliveries page, which refused
    a script in an earlier look, is not touched. Boeing's press room, boeing.mediaroom.com, was
    also tried: it holds these releases only up to January 2013 and for October 2026.)
    Only the headline, date and link of releases with "Deliveries" in the headline are kept."""
    import csv
    import datetime
    feed = ("https://investors.boeing.com/feed/PressRelease.svc/GetPressReleaseList?LanguageId=1&bodyType=0"
            "&pressReleaseDateFilter=3&categoryId=1cb807d2-208f-4bc3-9133-6a9ad45ac3b0&pageSize=-1&pageNumber=0"
            "&tagList=&includeTags=true&excludeSelection=1&year=")
    rows = []
    for year in range(2015, datetime.date.today().year + 1):
        dest = DATA / f"investor_news_{year}.json"
        if not dest.exists() or year >= datetime.date.today().year:
            time.sleep(11)
            items = json.loads(get(feed + str(year)))["GetPressReleaseListResult"]
            keep = [{"headline": i["Headline"], "date": i["PressReleaseDate"],
                     "url": "https://investors.boeing.com" + i["LinkToDetailPage"]}
                    for i in items if "deliver" in i["Headline"].lower()]
            dest.write_text(json.dumps(keep, indent=1))
        rows += json.loads(dest.read_text())
    with open(DATA / "deliveries_release_links.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["release_date", "headline", "url"])
        for r in sorted(rows, key=lambda r: datetime.datetime.strptime(r["date"][:10], "%m/%d/%Y")):
            d = datetime.datetime.strptime(r["date"][:10], "%m/%d/%Y").strftime("%Y-%m-%d")
            w.writerow([d, r["headline"], r["url"]])
            print(d, r["headline"])


if __name__ == "__main__":
    steps = sys.argv[1:] or ["sec", "dates"]
    if "sec" in steps:
        sec()
    if "dates" in steps:
        dates()

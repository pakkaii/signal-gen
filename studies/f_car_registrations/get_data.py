"""Downloads for the car-registrations deep test. Everything is keyless and read with a plain script identity.

Run:  .venv/Scripts/python -I studies/f_car_registrations/get_data.py [kba] [acea] [fin] [rdw] [ofv] [sec]
      (no argument = all). Files already in data/ are not downloaded again.

Sources
  kba   Germany, Kraftfahrt-Bundesamt, table FZ 10 (new passenger-car registrations by brand and model series,
        with fuel columns), one spreadsheet per month. robots.txt asks for 30 seconds between requests; kept.
  acea  ACEA monthly press releases (Europe-wide registrations by maker group), listed through the site's own
        WordPress API with each release's publication date; one PDF per month.
  fin   Finland, Traficom PX-Web API: first registrations of passenger cars by make, fuel and month.
  rdw   Netherlands, RDW open data (Socrata API). Server-side group-by: new cars per make and month.
        (On 22 Nov 2026 the portal was down: RDW's own page reported a technical fault. Rerun later.)
  ofv   Norway, OFV's public export file (running month by make, updated daily; no history, so a dated snapshot is saved).
  sec   SEC EDGAR: filing lists for Tesla (8-K), Polestar and NIO (6-K), and the release exhibits for Tesla and Polestar.
"""
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}   # no personal details, no browser disguise


def get(url, tries=3, wait=5, binary=True, data=None, headers=None):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={**UA, **(headers or {})}, data=data)
            raw = urllib.request.urlopen(req, timeout=120).read()
            return raw if binary else raw.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (400, 403, 404):
                raise
            time.sleep(wait * (i + 1))
        except Exception as e:
            last = e
            time.sleep(wait * (i + 1))
    raise last


# ------------------------------------------------------------------ KBA (Germany)
KBA_BASE = "https://www.kba.de/SharedDocs/Downloads/DE/Statistik/Fahrzeuge/FZ10/"
KBA_DELAY = 30          # robots.txt: Crawl-delay: 30


KBA_LIST = "https://www.kba.de/DE/Statistik/Produktkatalog/produkte/Fahrzeuge/fz10/fz10_gentab.html"


def kba(first_year=2015):
    """File names come from KBA's own catalogue page (they changed twice: _xls.xls to 2017, _xlsx.xlsx to 2020,
    plain .xlsx since). Newest first, 30 seconds apart."""
    out = DATA / "kba"
    out.mkdir(exist_ok=True)
    cat = out / "_catalogue.html"
    if not cat.exists() or time.time() - cat.stat().st_mtime > 86400:
        cat.write_bytes(get(KBA_LIST))
        time.sleep(KBA_DELAY)
    names = sorted(set(re.findall(r"fz10_20\d{2}_\d{2}[a-z_]*\.xlsx?", cat.read_text(encoding="utf-8", errors="replace"))), reverse=True)
    for name in names:
        stem = name[:12]
        if int(stem[5:9]) < first_year or list(out.glob(stem + ".*")):
            continue
        try:
            raw = get(KBA_BASE + name + "?__blob=publicationFile")
            (out / (stem + (".xlsx" if raw[:2] == b"PK" else ".xls"))).write_bytes(raw)
            print("kba", name, len(raw), flush=True)
        except Exception as e:
            print("kba FAILED", name, e, flush=True)
        time.sleep(KBA_DELAY)


# ------------------------------------------------------------------ ACEA (Europe-wide, by maker group)
def acea():
    out = DATA / "acea"
    out.mkdir(exist_ok=True)
    posts = []
    for page in range(1, 20):
        try:
            raw = get("https://www.acea.auto/wp-json/wp/v2/pr-pc?per_page=50&page=%d&_fields=id,date,slug,title,content" % page, binary=False)
        except urllib.error.HTTPError:
            break
        got = json.loads(raw)
        if not got:
            break
        for g in got:
            links = re.findall(r'href="([^"]+\.pdf)"', g["content"]["rendered"])
            posts.append({"id": g["id"], "date": g["date"], "slug": g["slug"], "title": g["title"]["rendered"], "pdfs": links})
        time.sleep(2)
    (out / "_posts.json").write_text(json.dumps(posts, indent=0), encoding="utf-8")
    print("acea posts", len(posts), flush=True)
    for p in posts:
        for i, u in enumerate(p["pdfs"][:2]):
            f = out / ("%s_%s_%d.pdf" % (p["date"][:10], p["id"], i))
            if f.exists():
                continue
            try:
                f.write_bytes(get(u))
                print("acea", f.name, flush=True)
            except Exception as e:
                print("acea FAILED", u, e, flush=True)
            time.sleep(2)


# ------------------------------------------------------------------ Finland (Traficom PX-Web)
MAKES = ["TESLA", "POLESTAR", "BMW", "MINI", "VOLKSWAGEN", "VW", "AUDI", "SKODA", "SEAT", "CUPRA", "PORSCHE", "RENAULT",
         "DACIA", "ALPINE", "NIO"]


def fin():
    out = DATA / "fin"
    out.mkdir(exist_ok=True)
    url = "https://trafi2.stat.fi/PXWeb/api/v1/en/TraFi/Ensirekisteroinnit/050_ensirek_tau_105.px"
    meta = json.loads(get(url, binary=False))
    (out / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    var = meta["variables"]
    model, fuel = var[1], var[2]
    sel = [c for c, t in zip(model["values"], model["valueTexts"])
           if t == "Passenger cars total" or (t.endswith(" total") and t[:-6].strip().upper() in MAKES)]
    fsel = [c for c, t in zip(fuel["values"], fuel["valueTexts"]) if t in ("Total", "Electricity")]
    q = {"query": [{"code": var[0]["code"], "selection": {"filter": "item", "values": [var[0]["values"][0]]}},
                   {"code": model["code"], "selection": {"filter": "item", "values": sel}},
                   {"code": fuel["code"], "selection": {"filter": "item", "values": fsel}}],
         "response": {"format": "json-stat2"}}
    raw = get(url, data=json.dumps(q).encode(), headers={"Content-Type": "application/json"})
    (out / "first_registrations.json").write_bytes(raw)
    print("fin", len(raw), "makes", len(sel))


# ------------------------------------------------------------------ Netherlands (RDW, Socrata)
def rdw():
    """Passenger cars whose first admission date equals their first Dutch registration date (new cars, not used
    imports), per make and month. with_cylinders counts cars with an engine; the rest are battery-electric (or hydrogen)."""
    out = DATA / "rdw"
    out.mkdir(exist_ok=True)
    base = "https://opendata.rdw.nl/resource/m9d7-ebf2.json?"
    makes = ",".join("'%s'" % m for m in MAKES)
    where = ("voertuigsoort='Personenauto' AND datum_eerste_toelating=datum_eerste_tenaamstelling_in_nederland "
             "AND datum_eerste_toelating>='20140101'")
    jobs = {"by_make_month.json": {"$select": "merk, substring(datum_eerste_toelating,1,6) as ym, count(*) as n, count(aantal_cilinders) as with_cylinders",
                                   "$where": where + " AND merk in (%s)" % makes, "$group": "merk, ym", "$limit": 50000},
            "all_month.json": {"$select": "substring(datum_eerste_toelating,1,6) as ym, count(*) as n", "$where": where,
                               "$group": "ym", "$limit": 50000}}
    for name, params in jobs.items():
        if (out / name).exists():
            continue
        try:
            raw = get(base + urllib.parse.urlencode(params), tries=1)
        except Exception as e:
            print("rdw FAILED (portal down?)", name, e)
            continue
        (out / name).write_bytes(raw)
        print("rdw", name, len(raw))
        time.sleep(3)


# ------------------------------------------------------------------ Norway (OFV daily export; no history)
def ofv():
    out = DATA / "ofv"
    out.mkdir(exist_ok=True)
    raw = get("https://ofv.no/api/statistikk/export.json")
    (out / ("export_%s.json" % time.strftime("%Y-%m-%d"))).write_bytes(raw)
    print("ofv snapshot", len(raw))


# ------------------------------------------------------------------ SEC EDGAR (company releases)
SEC = {"tesla": ("1318605", ("8-K",)), "polestar": ("1884082", ("6-K",)), "nio": ("1736541", ("6-K",))}


def sec():
    out = DATA / "sec"
    out.mkdir(exist_ok=True)
    for name, (cik, forms) in SEC.items():
        d = out / name
        d.mkdir(exist_ok=True)
        sub = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % int(cik), binary=False))
        recs = [sub["filings"]["recent"]]
        for f in sub["filings"].get("files", []):
            time.sleep(0.3)
            recs.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"], binary=False)))
        rows = []
        for r in recs:
            for acc, form, date, doc in zip(r["accessionNumber"], r["form"], r["filingDate"], r["primaryDocument"]):
                if form in forms and date >= "2015-01-01":
                    rows.append({"acc": acc, "form": form, "date": date, "doc": doc})
        (d / "_filings.json").write_text(json.dumps(rows, indent=0))
        print("sec", name, "filings", len(rows), flush=True)
        if name == "nio":
            continue                      # Stage 0 only: the list shows the monthly releases exist
        for r in rows:
            day, month = int(r["date"][8:]), int(r["date"][5:7])
            if month not in (1, 4, 7, 10) or day > (12 if name == "tesla" else 20):
                continue
            folder = "https://www.sec.gov/Archives/edgar/data/%d/%s/" % (int(cik), r["acc"].replace("-", ""))
            idx_f = d / ("%s_%s_index.json" % (r["date"], r["acc"]))
            if not idx_f.exists():
                time.sleep(0.3)
                try:
                    idx_f.write_bytes(get(folder + "index.json"))
                except Exception as e:
                    print("sec index FAILED", r["acc"], e)
                    continue
            for it in json.loads(idx_f.read_text())["directory"]["item"]:
                n = it["name"].lower()
                if n.endswith((".htm", ".html")) and "index" not in n:
                    f = d / ("%s_%s_%s" % (r["date"], r["acc"], it["name"]))
                    if not f.exists():
                        time.sleep(0.3)
                        try:
                            f.write_bytes(get(folder + it["name"]))
                        except Exception as e:
                            print("sec doc FAILED", it["name"], e)
        print("sec", name, "done", flush=True)


# ------------------------------------------------------------------ Volkswagen Group press releases (robots.txt: no limits)
def vw():
    """Every English press release with 'deliver' in its address, found through the site's own sitemap. The monthly
    (to 2020) and quarterly (from 2023) releases carry a table of deliveries by market with year-to-date columns."""
    out = DATA / "vw"
    out.mkdir(exist_ok=True)
    sm = get("https://www.volkswagen-group.com/sitemap.xml", binary=False)
    urls = sorted(u for u in re.findall(r"<loc>([^<]+)</loc>", sm) if "/en/press-releases/" in u and "deliver" in u)
    (out / "_urls.json").write_text(json.dumps(urls, indent=0))
    for u in urls:
        f = out / (u.rsplit("-", 1)[-1] + ".html")
        if f.exists():
            continue
        try:
            f.write_bytes(get(u))
        except Exception as e:
            print("vw FAILED", u, e)
        time.sleep(1)
    print("vw pages", len(urls))


STEPS = {"kba": kba, "acea": acea, "fin": fin, "rdw": rdw, "ofv": ofv, "sec": sec, "vw": vw}

if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a in STEPS] or list(STEPS)
    for s in want:
        print("==", s, flush=True)
        STEPS[s]()

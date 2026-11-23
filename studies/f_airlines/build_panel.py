"""Builds reported.csv (company figures with release dates) and panel.csv (one row per company, figure, signal
and period, with the flight counts that go with it). Prints nothing about the figures themselves: the
analysis script does that, and hides the holdout when asked.

Run after get_data.py and signals.py:
    .venv/Scripts/python -I studies/f_airlines/build_panel.py
"""
import csv
import glob
import html
import json
import pathlib
import re
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(0, str(HERE.parent / "f_korea_exporters"))
import pdftext  # noqa: E402

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]

# Airline groups (Eurocontrol names) and stand-in airports, fixed before any scoring.
OPERATOR_GROUPS = {
    "Ryanair": ["Ryanair Group"],
    "Lufthansa": ["Lufthansa Airlines", "SWISS Group", "Austrian Airlines", "Brussels Airlines", "Eurowings Group"],
    "easyJet": ["easyJet Group"],
    "Wizz Air": ["Wizz Air Group"],
}
AIRPORT_SETS = {
    "Ryanair": ["EGSS", "EIDW", "LIME", "EBCI"],          # Stansted, Dublin, Bergamo, Charleroi
    "Lufthansa": ["EDDF", "EDDM", "LSZH", "LOWW", "EBBR"],  # Frankfurt, Munich, Zurich, Vienna, Brussels
    "easyJet": ["EGKK", "EGGW", "LSGG", "LFSB"],          # Gatwick, Luton, Geneva, Basel
    "Wizz Air": ["LHBP", "LROP", "EGGW"],                 # Budapest, Bucharest, Luton
}


# ------------------------------------------------------------------ reported figures
def ryanair():
    h = (DATA / "ryanair/traffic.html").read_text(encoding="utf-8")
    cur, prior = {}, {}
    for t in re.findall(r"<table.*?</table>", h, flags=re.S):
        rows = [[html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S)]
                for tr in re.findall(r"<tr.*?</tr>", t, flags=re.S)]
        fy = [int(x[2:]) + 2000 for x in rows[1] if re.fullmatch(r"FY\d\d", x)][:2]
        for r in rows[2:]:
            mon = r[0].lower().strip(".")[:3]
            if mon not in MONTHS or len(r) < 3:
                continue
            mi = MONTHS.index(mon) + 1
            for col, fyear, store in ((1, fy[0], prior), (2, fy[1], cur)):
                if r[col]:
                    y = fyear - 1 if mi >= 4 else fyear          # financial year ends 31 March
                    store[f"{y}-{mi:02d}"] = float(r[col])
    # release dates: the corporate site's dated traffic news posts
    posts = []
    for f in sorted(glob.glob(str(DATA / "ryanair/news_traffic_*.json"))):
        posts += json.load(open(f, encoding="utf-8"))
    dated = {}
    names = {"january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7, "august": 8,
             "september": 9, "sept": 9, "october": 10, "november": 11, "december": 12,
             "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
    for p in posts:
        if "traffic" not in p["slug"]:
            continue
        d = pd.Timestamp(p["date"][:10])
        prev = (d.to_period("M") - 1)
        toks = re.split(r"[^a-z]+", p["slug"])
        if any(names.get(t) == prev.month for t in toks) and d.day <= 12:
            dated.setdefault(str(prev), str(d.date()))
    gaps = [(pd.Timestamp(v) - pd.Period(k, freq="M").end_time.normalize()).days for k, v in dated.items()]
    typical = int(np.median(gaps))
    out = []
    restated = 0
    for per in sorted(set(cur) | set(prior)):
        val = cur.get(per, prior.get(per))
        if per in cur and per in prior and cur[per] != prior[per]:
            restated += 1
        pe = pd.Period(per, freq="M").end_time.normalize()
        rd = dated.get(per) or str((pe + pd.Timedelta(days=typical)).date())
        out.append({"company": "Ryanair", "figure": "guests_m", "freq": "M", "period": per,
                    "period_end": str(pe.date()), "reported_value": val, "release_date": rd,
                    "release_dated": per in dated, "source_url": "https://investor.ryanair.com/traffic/",
                    "note": "" if per in dated else f"release date assumed: month end + {typical} days (median of {len(gaps)} dated posts)"})
    meta = {"ryanair_dated_releases": len(gaps), "ryanair_gap_min": min(gaps), "ryanair_gap_median": typical,
            "ryanair_gap_max": max(gaps), "ryanair_months_shown_differently_in_two_tables": restated}
    return out, meta


LH_PDFS = {  # file name ending -> (kind, year); kind q1 / q2 / q3 / fy
    "q1-keyfigures-en.pdf": ("q1", 2025), "lufthansagroupq1-2026kennzahlenkeyfigures.pdf": ("q1", 2026),
    "q2-2025-kennzahlen-keyfigures.pdf": ("q2", 2025), "kennzahlen_key-figures_lufthansagroupq2-2026.pdf": ("q2", 2026),
    "lufthansagroupq3-2025.pdf": ("q3", 2025), "lufthansagroupq3kennzahlenkeyfigures2026.pdf": ("q3", 2026),
    "2024-keyfigures-en.pdf": ("fy", 2024), "keyfigureslufthansagroup2025.pdf": ("fy", 2025),
}


def _lh_numbers(text, start, stop):
    i = text.find(start)
    j = text.find(stop, i)
    seg = text[i:j]
    seg = re.sub(r"(\d)\s*\|\s*,\s*\|\s*(\d)", r"\1,\2", seg)
    seg = re.sub(r"(\d,)\s*\|\s*(\d)", r"\1\2", seg)
    seg = re.sub(r"(\d)\s*\|\s*(,\d)", r"\1\2", seg)
    return [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+", seg)]


def lufthansa():
    """Flights (number) and passengers (thousands) from the two-page key-figures PDFs. Each quarter is taken from
    the document that first printed it where that document parses; 2024 quarters exist only as the
    previous-year column of the 2025 documents."""
    pr_date, pr_url = {}, {}
    for f in glob.glob(str(DATA / "lufthansa/pr/*.html")):
        h = open(f, encoding="utf-8", errors="replace").read()
        d = re.search(r'datePublished": "([^"]+)"', h)
        u = re.search(r'<link rel="canonical" href="([^"]+)"', h)
        for link in re.findall(r'href="https://newsroom\.lufthansagroup\.com/download/[^"]+/([^"/]+\.pdf)"', h):
            pr_date[link] = d.group(1)[:10] if d else ""
            pr_url[link] = u.group(1) if u else ""
    vals = {}     # (figure, period) -> (value, release_date, source, note)
    cum = {}
    for f in sorted(glob.glob(str(DATA / "lufthansa/pdf/*.pdf"))):
        name = f.split("__")[-1]
        if name not in LH_PDFS:
            continue
        kind, year = LH_PDFS[name]
        text = "".join(pdftext.extract(f)).replace("\n", " | ")
        fl = _lh_numbers(text, "Flights", "Passengers")
        pa = _lh_numbers(text, "Passengers", "Available seat")
        rd, src = pr_date.get(name, ""), pr_url.get(name, "")
        for fig, v in (("flights", fl), ("passengers_k", pa)):
            if kind == "q1":
                new = {f"{year}Q1": (v[0], "first print"), f"{year - 1}Q1": (v[1], "previous-year column")}
            elif kind in ("q2", "q3"):
                q = kind.upper()
                new = {f"{year}{q}": (v[2], "first print"), f"{year - 1}{q}": (v[3], "previous-year column")}
                cum[(fig, year, kind)] = v[0]
                cum[(fig, year - 1, kind)] = v[1]
            else:
                cum[(fig, year, "fy")] = v[0]
                cum[(fig, year - 1, "fy")] = v[1]
                cum[(fig, year, "fy_date")] = rd
                cum[(fig, year, "fy_src")] = src
                new = {}
            for per, (val, how) in new.items():
                key = (fig, per)
                if key not in vals or (how == "first print" and vals[key][3] != "first print"):
                    vals[key] = (val, rd if how == "first print" else "", src, how)
    for fig in ("flights", "passengers_k"):
        for year in (2024, 2025):
            if (fig, year, "fy") in cum and (fig, year, "q3") in cum:
                first = (fig, year, "fy_date") in cum
                vals[(fig, f"{year}Q4")] = (cum[(fig, year, "fy")] - cum[(fig, year, "q3")],
                                             cum.get((fig, year, "fy_date"), ""), cum.get((fig, year, "fy_src"), ""),
                                             "full year minus nine months" + ("" if first else " (previous-year columns)"))
    # release dates of the 2024 quarters and Q4 2024 (from the dated press releases; the figures themselves were in
    # the interim reports on the investor-relations host, which was not read)
    known = {"2024Q1": "2024-04-30", "2024Q2": "2024-07-31", "2024Q3": "2024-10-29", "2024Q4": "2025-03-06"}
    out = []
    for (fig, per), (val, rd, src, how) in sorted(vals.items()):
        pe = pd.Period(per, freq="Q").end_time.normalize()
        assumed = not rd
        rd = rd or known.get(per, "")
        out.append({"company": "Lufthansa", "figure": fig, "freq": "Q", "period": per, "period_end": str(pe.date()),
                    "reported_value": val, "release_date": rd, "release_dated": bool(rd),
                    "source_url": src, "note": how + ("; release date from the dated results press release, figure read from a later document" if assumed else "")})
    return out, {"lufthansa_fy2023_flights": cum.get(("flights", 2023, "fy")), "lufthansa_fy2023_passengers_k": cum.get(("passengers_k", 2023, "fy"))}


def easyjet():
    """Hand-typed from the PDFs in data/easyjet (their tables come out of the PDF reader in fragments).
    Every typed number is checked here against the digits of the PDF it was read from."""
    links = {r["url"].rsplit("/", 1)[1]: r["url"] for r in csv.DictReader(open(HERE / "easyjet_links.csv", encoding="utf-8"))}
    digits = {}
    out, bad = [], []
    for r in csv.DictReader(open(HERE / "easyjet_reported.csv", encoding="utf-8")):
        f = r["read_from"]
        if f not in digits:
            digits[f] = re.sub(r"\D", "", "".join(pdftext.extract(str(DATA / "easyjet" / f))))
        derived = r["note"].startswith("derived")
        for fig, col in (("seats_k", "seats_thousand"), ("passengers_k", "passengers_thousand")):
            if not derived and r[col] not in digits[f]:
                bad.append((r["period"], fig, r[col], f))
            pe = pd.Period(r["period"], freq=r["freq"]).end_time.normalize()
            out.append({"company": "easyJet", "figure": fig + ("_month" if r["freq"] == "M" else ""), "freq": r["freq"],
                        "period": r["period"], "period_end": str(pe.date()), "reported_value": float(r[col]),
                        "release_date": r["first_release_date"], "release_dated": bool(r["first_release_date"]),
                        "source_url": links.get(f.split("_", 2)[2], ""), "note": r["note"]})
    return out, {"easyjet_typed_numbers_not_found_in_pdf": bad}


def wizz():
    """Monthly seats and booked passengers from Wizz Air's stock-exchange notices (Investegate's copy). Each notice
    prints the month and the same month a year earlier; a month is taken from its own notice (first print, dated)
    where that notice was downloaded, otherwise from the next year's notice as a comparative (undated)."""
    full = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                           "september", "october", "november", "december"])}
    own, comp, unread = {}, {}, []
    for f in sorted(glob.glob(str(DATA / "investegate/wizz_20*.html"))):
        name = pathlib.Path(f).name.split("_")
        year, mon, ann = int(name[1]), full[name[2]], name[3].split(".")[0]
        h = open(f, encoding="utf-8", errors="replace").read()
        t = html.unescape(re.sub(r"<[^>]+>", "|", re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S)))
        t = re.sub(r"[|\s]*\|[|\s]*", " | ", t)
        d = re.search(r"Wizz Air Holdings PLC \| (\d{1,2} \w+ 20\d\d) \|", t)
        cap = re.search(r"Capacity \(seats\)\*? \| ([\d,]+) \| ([\d,]+) \|", t)
        pax = re.search(r"Passengers\*{0,2} \| ([\d,]+) \| ([\d,]+) \|", t)
        if not (d and cap and pax):
            unread.append(pathlib.Path(f).name)
            continue
        rel = str(pd.Timestamp(d.group(1)).date())
        url = "https://www.investegate.co.uk/announcement/rns/wizz-air-holdings--wizz/" + f"{name[2]}-{year}-traffic-and-co2-emission-statistics/{ann}"
        n = lambda x: int(x.replace(",", "")) / 1000.0  # noqa: E731
        own[f"{year}-{mon:02d}"] = (n(cap.group(1)), n(pax.group(1)), rel, url)
        comp[f"{year - 1}-{mon:02d}"] = (n(cap.group(2)), n(pax.group(2)), "", url)
    out, differ = [], 0
    for per in sorted(set(own) | set(comp)):
        seats, paxk, rel, url = own.get(per) or comp[per]
        if per in own and per in comp and (abs(own[per][0] / comp[per][0] - 1) > 0.002 or abs(own[per][1] / comp[per][1] - 1) > 0.002):
            differ += 1
        pe = pd.Period(per, freq="M").end_time.normalize()
        for fig, v in (("seats_k", seats), ("passengers_k", paxk)):
            out.append({"company": "Wizz Air", "figure": fig, "freq": "M", "period": per, "period_end": str(pe.date()),
                        "reported_value": v, "release_date": rel, "release_dated": bool(rel), "source_url": url,
                        "note": "" if rel else "previous-year column of the next year's notice (own notice not downloaded)"})
    return out, {"wizz_notices_read": len(own), "wizz_notices_not_parsed": unread,
                 "wizz_months_restated_by_more_than_0.2pct_a_year_later": differ}


# ------------------------------------------------------------------ signals per period
def quarter_of(m):
    p = pd.Period(m, freq="M")
    return f"{p.year}Q{p.quarter}"


def operator_signal(company):
    om = pd.read_csv(HERE / "flights_operator_monthly.csv")
    om = om[om["entity"].isin(OPERATOR_GROUPS[company])]
    n = len(OPERATOR_GROUPS[company])
    g = om.groupby(["month", "part"])[["flights", "flights_year_ago", "flights_2019"]].agg(lambda s: s.sum() if s.notna().sum() == n else np.nan)
    w = g.unstack("part")
    m = pd.DataFrame({"sig": w[("flights", "full")], "sig_ya": w[("flights_year_ago", "full")],
                      "sig_2019": w[("flights_2019", "full")],
                      "p1": w[("flights", "d10")], "p1_ya": w[("flights_year_ago", "d10")],
                      "p2": w[("flights", "d20")], "p2_ya": w[("flights_year_ago", "d20")]})
    return m


def airport_signal(company):
    am = pd.read_csv(HERE / "flights_airport_monthly.csv")
    am = am[am["icao"].isin(AIRPORT_SETS[company])]
    n = len(AIRPORT_SETS[company])
    g = am.groupby("month")[["flights", "flights_d10", "flights_d20"]].agg(lambda s: s.sum() if len(s) == n else np.nan)
    idx = pd.PeriodIndex(g.index, freq="M")
    g.index = idx
    ya = g.reindex(idx - 12)
    ya.index = idx
    y19 = g.reindex(pd.PeriodIndex([pd.Period(year=2019, month=p.month, freq="M") for p in idx]))
    y19.index = idx
    m = pd.DataFrame({"sig": g["flights"], "sig_ya": ya["flights"], "sig_2019": y19["flights"],
                      "p1": g["flights_d10"], "p1_ya": ya["flights_d10"], "p2": g["flights_d20"], "p2_ya": ya["flights_d20"]})
    m.index = m.index.astype(str)
    return m


def to_quarters(m):
    """Monthly signal table -> quarterly. p1 = first month of the quarter, p2 = first two months. A quarter whose
    later months are not in the file yet is kept with what exists (used only for live forecasts)."""
    m = m.copy()
    m["q"] = [quarter_of(x) for x in m.index]
    m["pos"] = [(pd.Period(x, freq="M").month - 1) % 3 for x in m.index]
    rows = {}
    for q, g in m.groupby("q"):
        g = g.set_index("pos").reindex([0, 1, 2])
        tot = lambda c, k=3: g[c].iloc[:k].sum() if g[c].iloc[:k].notna().all() else np.nan  # noqa: E731
        rows[q] = {"sig": tot("sig"), "sig_ya": tot("sig_ya"), "sig_2019": tot("sig_2019"),
                   "p1": tot("sig", 1), "p1_ya": tot("sig_ya", 1), "p2": tot("sig", 2), "p2_ya": tot("sig_ya", 2)}
    return pd.DataFrame(rows).T


def main():
    rep, meta = [], {}
    for fn in (ryanair, lufthansa, easyjet, wizz):
        r, m = fn()
        rep += r
        meta.update(m)
    rep = pd.DataFrame(rep)
    rep.to_csv(HERE / "reported.csv", index=False, quoting=csv.QUOTE_MINIMAL)
    json.dump(meta, open(HERE / "build_meta.json", "w"), indent=1, default=str)
    panel = []
    for company in ("Ryanair", "Lufthansa", "easyJet", "Wizz Air"):
        sigs = {"operator": operator_signal(company), "airports": airport_signal(company)}
        for (fig, freq), r in rep[rep.company == company].groupby(["figure", "freq"]):
            for sname, m in sigs.items():
                s = m if freq == "M" else to_quarters(m)
                x = r.set_index("period").join(s, how="left")
                x["signal"] = sname
                panel.append(x.reset_index())
    # signal-only rows for periods not yet reported (live forecasts) are added by the analysis from the signal files
    panel = pd.concat(panel)
    panel.to_csv(HERE / "panel.csv", index=False)
    # signal tables by company for live forecasts and the Wizz check
    live = []
    for company in OPERATOR_GROUPS:
        for sname, getter in (("operator", operator_signal), ("airports", airport_signal)):
            if sname == "airports" and company not in AIRPORT_SETS:
                continue
            m = getter(company)
            for freq, s in (("M", m), ("Q", to_quarters(m))):
                s = s.copy()
                s["company"], s["signal"], s["freq"] = company, sname, freq
                live.append(s.reset_index().rename(columns={"index": "period", "month": "period"}))
    pd.concat(live).to_csv(HERE / "signal_by_company.csv", index=False)
    print("reported rows:", rep.groupby(["company", "figure"]).size().to_dict())
    print("checks:", json.dumps(meta, default=str))


if __name__ == "__main__":
    main()

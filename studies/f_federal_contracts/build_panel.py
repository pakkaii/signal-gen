"""Builds panel.csv: the quarterly figure each company reports and its year-on-year growth.

Run:  .venv/Scripts/python -I studies/f_federal_contracts/build_panel.py

  six companies     total revenue from SEC XBRL "companyfacts" (same method as f_store_chains):
                    the figure as first filed in a 10-Q or 10-K; the fourth quarter is the annual
                    figure minus the first three quarters; growth is against the year-ago figure
                    AS SHOWN IN THE SAME FILING; where the two quarters differ in length by five
                    days or more, growth is per day.
  Maximus (MMS)     U.S. Federal Services segment revenue, read from the segment table of every
                    10-Q and 10-K (SEC's Financial_Report.xlsx to March 2025, the rendered R pages
                    after). Same rules: year-ago from the same filing; fourth quarter = annual
                    minus nine months. Maximus total revenue is kept alongside for the segment's share.
  release_date      the first 8-K with item 2.02 filed after the quarter ended and no later than
                    the 10-Q or 10-K; otherwise the 10-Q/10-K date.
"""
import csv
import json
import pathlib
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from html.parser import HTMLParser

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from companies import COMPANIES   # noqa: E402

SEC = HERE / "data" / "sec"
TAGS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
        "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet", "SalesRevenueServicesNet"]
FORMS = ("10-Q", "10-K", "10-KT")
FIRST = "2014-01-01"
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def d(s):
    return date.fromisoformat(s)


# ------------------------------------------------------------------ XBRL total revenue
def load_facts(t):
    j = json.loads((SEC / f"{t}_facts.json").read_text())
    us = j["facts"].get("us-gaap", {})
    out = defaultdict(dict)
    for tag in TAGS:
        for f in us.get(tag, {}).get("units", {}).get("USD", []):
            if f.get("form") not in FORMS or "start" not in f:
                continue
            k = (f["start"], f["end"])
            old = out[k].get(f["accn"])
            if old is None or f["val"] > old[0]:
                out[k][f["accn"]] = (f["val"], f["filed"], f["form"])
    return out, int(j["cik"])


def first_filed(byacc):
    acc = min(byacc, key=lambda a: (byacc[a][1], a))
    return acc, byacc[acc]


def near(facts, acc, start, end, tol=12):
    best = None
    for (s, e), byacc in facts.items():
        if acc in byacc and abs((d(s) - start).days) <= tol and abs((d(e) - end).days) <= tol:
            gap = abs((d(s) - start).days) + abs((d(e) - end).days)
            if best is None or gap < best[0]:
                best = (gap, byacc[acc][0], s, e)
    return best[1:] if best else None


def xbrl_quarters(t):
    facts, cik = load_facts(t)
    dur = {k: (d(k[1]) - d(k[0])).days + 1 for k in facts}
    quarters = {}
    for k in facts:
        if 75 <= dur[k] <= 125:
            acc, (val, filed, form) = first_filed(facts[k])
            old = quarters.get(k[1])
            if old is None or filed < old["filed"]:
                quarters[k[1]] = {"start": k[0], "end": k[1], "days": dur[k], "val": val, "acc": acc, "filed": filed,
                                  "form": form, "how": "quarter as filed"}
    for q in quarters.values():
        pr = near(facts, q["acc"], d(q["start"]) - timedelta(days=364), d(q["end"]) - timedelta(days=364))
        if pr and 75 <= (d(pr[2]) - d(pr[1])).days + 1 <= 125:
            q["prior"], q["prior_days"] = pr[0], (d(pr[2]) - d(pr[1])).days + 1
    quarters = {e: q for e, q in quarters.items() if (d(q["filed"]) - d(e)).days <= 120}
    for k in sorted(facts):
        if not 350 <= dur[k] <= 380:
            continue
        acc, (val, filed, form) = first_filed(facts[k])
        if (d(filed) - d(k[1])).days > 150 or k[1] in quarters:
            continue
        inside = sorted((q for q in quarters.values() if k[0] <= q["start"] and q["end"] < k[1]), key=lambda q: q["end"])
        if len(inside) != 3 or abs((d(inside[0]["start"]) - d(k[0])).days) > 7:
            continue
        q4 = {"start": (d(inside[-1]["end"]) + timedelta(days=1)).isoformat(), "end": k[1], "acc": acc, "filed": filed,
              "form": form, "val": val - sum(q["val"] for q in inside), "how": "annual minus three quarters"}
        q4["days"] = (d(q4["end"]) - d(q4["start"])).days + 1
        pa = near(facts, acc, d(k[0]) - timedelta(days=364), d(k[1]) - timedelta(days=364))
        if pa and all("prior" in q for q in inside):
            q4["prior"] = pa[0] - sum(q["prior"] for q in inside)
            q4["prior_days"] = (d(pa[2]) - d(pa[1])).days + 1 - sum(q["prior_days"] for q in inside)
        quarters[k[1]] = q4
    return quarters, cik


# ------------------------------------------------------------------ Maximus segment tables
class _Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell, self.span = [], None, None, 1

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell, self.span = "", int(dict(attrs).get("colspan") or 1)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row += [re.sub(r"\s+", " ", self.cell).strip() or None] + [None] * (self.span - 1)
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell += data


def num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).replace("$", "").replace(",", "").strip()
    neg = s.startswith("(")
    s = s.strip("()").strip()
    try:
        return -float(s) if neg else float(s)
    except ValueError:
        return None


def sheet_rows(path):
    """Every segment table in one filing, as lists of rows."""
    if path.suffix == ".xlsx":
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True)
        return [[list(r) for r in wb[n].iter_rows(values_only=True)] for n in wb.sheetnames if "egment" in n.lower()]
    p = _Tables()
    p.feed(path.read_text(encoding="utf8", errors="replace"))
    return [p.rows]


def federal_revenue(rows):
    """{(months, period end): U.S. Federal Services revenue in $ millions} from one segment table."""
    head = " ".join(str(c) for r in rows[:3] for c in r if c)
    scale = 1.0 if "Millions" in head else 1e-3            # the tables are in $ thousands
    durs, dates = {}, {}
    for r in rows[:4]:
        last = None
        for i, c in enumerate(r):
            m = re.search(r"(\d+) Months Ended", str(c or ""))
            if m:
                last = int(m.group(1))
            if last and i > 0 and (m or c is None):
                durs.setdefault(i, last)
        found = [(i, re.search(r"([A-Z][a-z]{2})\.? (\d{1,2}), (\d{4})", str(c or ""))) for i, c in enumerate(r)]
        found = [(i, m) for i, m in found if m]
        if found and not dates:
            shift = 1 if found[0][0] == 0 else 0           # rendered pages: the date row has no title cell
            for i, m in found:
                dates[i + shift] = date(int(m.group(3)), MON[m.group(1)], int(m.group(2))).isoformat()
    out = {}
    for k, r in enumerate(rows):
        lab = str(r[0] or "")
        if "U.S. Federal Services" in lab and all(num(c) is None for c in r[1:]):
            for r2 in rows[k + 1:k + 4]:
                if str(r2[0] or "").strip() in ("Revenue", "Revenues"):
                    for i, c in enumerate(r2[1:], start=1):
                        if num(c) is not None and i in dates and i in durs:
                            out[(durs[i], dates[i])] = num(c) * scale
                    break
            break
    return out


path_is_html = False


def mms_segment():
    """Quarterly U.S. Federal Services revenue with the year-ago figure from the same filing."""
    global path_is_html
    by_filing = {}
    for f in sorted((HERE / "data" / "mms_reports").iterdir()):
        rep, form, acc = f.name.split("_")[:3]
        acc = acc.replace(".xlsx", "")
        path_is_html = f.suffix == ".htm"
        for rows in sheet_rows(f):
            got = federal_revenue(rows)
            if got:
                by_filing.setdefault((rep, form, acc), {}).update(got)
    filed = {r["accession"]: r["filing_date"] for r in csv.DictReader(open(SEC / "MMS_filings.csv"))}
    quarters = {}
    keys = sorted(by_filing)
    for (rep, form, acc) in keys:
        v = by_filing[(rep, form, acc)]
        e = d(rep)
        ya = e.replace(year=e.year - 1).isoformat()
        q = None
        if form == "10-Q" and (3, rep) in v:
            q = {"val": v[(3, rep)], "prior": v.get((3, ya)), "how": "segment table, three months"}
        elif form == "10-K" and (12, rep) in v:
            q3 = [k for k in keys if k[1] == "10-Q" and 80 <= (e - d(k[0])).days <= 100]
            if q3 and (9, q3[0][0]) in by_filing[q3[0]]:
                nine = by_filing[q3[0]]
                e3 = d(q3[0][0])
                ya3 = e3.replace(year=e3.year - 1).isoformat()
                prior = v[(12, ya)] - nine[(9, ya3)] if (12, ya) in v and (9, ya3) in nine else None
                q = {"val": v[(12, rep)] - nine[(9, q3[0][0])], "prior": prior, "how": "segment table, annual minus nine months"}
        if q:
            start = (e.replace(day=1) - timedelta(days=62)).replace(day=1)
            q.update(start=start.isoformat(), end=rep, days=(e - start).days + 1, prior_days=(e - start).days + 1,
                     acc=acc, filed=filed[acc], form=form)
            quarters[rep] = q
    return quarters, by_filing


# ------------------------------------------------------------------ assemble
def rows_for(t, quarters, cik, figure, unit=1e6):
    fil = list(csv.DictReader(open(SEC / f"{t}_filings.csv")))
    rel = sorted(f["filing_date"] for f in fil if f["form"] == "8-K" and "2.02" in f["items"])
    rows = []
    for e in sorted(quarters):
        q = quarters[e]
        if e < FIRST or q["val"] <= 0:
            continue
        note = []
        limit = (d(q["filed"]) + timedelta(days=3)).isoformat()
        cand = [r for r in rel if e < r <= limit]
        if cand:
            release = cand[0]
        else:
            release = q["filed"]
            note.append("no item 2.02 8-K found: release date is the 10-Q/10-K date")
        yoy = ""
        if q.get("prior") and q["prior"] > 0:
            if abs(q["days"] - q["prior_days"]) >= 5:
                yoy = (q["val"] / q["days"]) / (q["prior"] / q["prior_days"]) - 1
                note.append(f"{q['days']} days against {q['prior_days']} a year earlier; growth is per day")
            else:
                yoy = q["val"] / q["prior"] - 1
            yoy = round(100 * yoy, 3)
        else:
            note.append("no year-ago figure in the same filing")
        rows.append({"company": t, "name": COMPANIES[t]["name"], "figure": figure, "period_start": q["start"], "period_end": e,
                     "days": q["days"], "revenue_usd_m": round(q["val"] / unit, 3),
                     "year_ago_revenue_usd_m": round(q["prior"] / unit, 3) if q.get("prior") else "",
                     "yoy_growth_pct": yoy, "release_date": release, "filing_date": q["filed"], "how": q["how"],
                     "source": f"https://www.sec.gov/Archives/edgar/data/{cik}/{q['acc'].replace('-', '')}/ ({q['form']})",
                     "note": "; ".join(note)})
    return rows


def main():
    allrows = []
    for t in COMPANIES:
        quarters, cik = xbrl_quarters(t)
        if t == "MMS":
            total = {e: q["val"] / 1e6 for e, q in quarters.items()}
            seg, by_filing = mms_segment()
            rows = rows_for(t, seg, cik, COMPANIES[t]["target"], unit=1.0)
            for r in rows:
                r["company_total_revenue_usd_m"] = round(total[r["period_end"]], 3) if r["period_end"] in total else ""
            print("MMS filings with a U.S. Federal Services line:", len(by_filing), "; first", min(by_filing)[0] if by_filing else None)
        else:
            rows = rows_for(t, quarters, cik, COMPANIES[t]["target"])
            for r in rows:
                r["company_total_revenue_usd_m"] = r["revenue_usd_m"]
        allrows += rows
        g = [r for r in rows if r["yoy_growth_pct"] != ""]
        gaps = sum(1 for a, b in zip(rows, rows[1:]) if not 75 <= (d(b["period_end"]) - d(a["period_end"])).days <= 125)
        lead = sorted((d(r["release_date"]) - d(r["period_end"])).days for r in rows)
        print(f"{t:5s} quarters {len(rows):3d} ({rows[0]['period_end']}..{rows[-1]['period_end']}) with growth {len(g):3d}, gaps {gaps}, "
              f"no 2.02 {sum('2.02' in r['note'] for r in rows)}, days to release median {lead[len(lead) // 2]}, min {lead[0]}, max {lead[-1]}")
    with open(HERE / "panel.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(allrows[0]))
        w.writeheader()
        w.writerows(allrows)
    print(len(allrows), "rows ->", HERE / "panel.csv")


if __name__ == "__main__":
    main()

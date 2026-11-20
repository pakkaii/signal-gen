"""Read PBF's saved earnings releases and write reported.csv.

The figure: "Gross refining margin, excluding special items, per barrel of
throughput" for the current quarter (first column of each table), company
total and each region, plus each region's crude and feedstock throughput
(barrels per day, thousands). Only the first value in each row is the
current quarter; the others are prior year and year to date.
"""
import csv
import html
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
REL = DATA / "releases"

NUM = r"\$?\s*(\(?)\s*(-?[\d,]+\.\d+)\s*\)?"
GRM = r"Gross refining margin, excluding special items, per barrel of throughput[^$]{0,40}" + NUM
TPUT = r"Crude oil and feedstocks throughput \(bpd in thousands\)\s*" + NUM
REGIONS = {"East Coast": "east", "Mid-Continent": "midcon", "Mid-continent": "midcon",
           "Gulf Coast": "gulf", "West Coast": "west"}
MONTHS = {"March": "03-31", "June": "06-30", "September": "09-30", "December": "12-31"}


def text_of(path):
    t = path.read_text(encoding="utf-8", errors="ignore")
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    return re.sub(r"\s+", " ", t)


def num(m):
    v = float(m.group(2).replace(",", ""))
    return -v if m.group(1) == "(" else v


def parse(t):
    m = re.search(r"Three Months Ended (March|June|September|December) 3[01], (\d{4})", t)
    if not m:
        return None
    period = f"{m.group(2)}-{MONTHS[m.group(1)]}"
    out = {"period_end": period}
    # Regional sections
    chunks = re.split(r"Supplemental Operating Information - ", t)
    for c in chunks[1:]:
        head = c[:40]
        key = next((v for k, v in REGIONS.items() if head.startswith(k)), None)
        if not key or key in out.get("_seen", set()):
            continue
        g = re.search(GRM, c[:3000])
        tp = re.search(TPUT, c[:3000])
        if g:
            out[f"grm_{key}"] = num(g)
        if tp:
            out[f"bpd_{key}"] = num(tp)
        out.setdefault("_seen", set()).add(key)
    # Company total: the reconciliation table row
    # "Gross refining margin excluding special items $ <millions> $ <per bbl>"
    rec = re.search(r"Gross refining margin(?:,)? excluding special items\s*(?:\(Note \d+\)\s*)?\$\s*\(?\s*-?[\d,]+\.?\d*\s*\)?\s*"
                    + NUM, t)
    if rec:
        out["grm_total"] = num(rec)
    # Fallback: consolidated operating section (row after total throughput)
    cons = re.search(r"Consolidated gross margin per barrel of throughput.{0,120}?" + GRM, t)
    if cons and "grm_total" not in out:
        out["grm_total"] = float(cons.group(cons.lastindex).replace(",", "")) * (
            -1 if cons.group(cons.lastindex - 1) == "(" else 1)
    out.pop("_seen", None)
    return out


def main():
    index = json.loads((DATA / "release_index.json").read_text())
    best = {}
    for row in index:
        res = parse(text_of(REL / row["file"]))
        if not res or "grm_total" not in res:
            continue
        p = res["period_end"]
        # keep the earliest filing for each quarter (the first release)
        if p not in best or row["filing_date"] < best[p][0]["filing_date"]:
            best[p] = (row, res)
    rows = []
    for p in sorted(best):
        row, res = best[p]
        regional = {k: v for k, v in res.items() if k.startswith(("grm_", "bpd_")) and k != "grm_total"}
        note = "gross refining margin excl. special items, $/bbl, company total; " + \
               "; ".join(f"{k}={v}" for k, v in sorted(regional.items()))
        rows.append({"period_end": p, "reported_value": res["grm_total"],
                     "release_date": row["filing_date"], "source_url": row["url"], "note": note})
        print(p, row["filing_date"], res)
    with open(HERE / "reported.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date",
                                          "source_url", "note"])
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "quarters written")
    # Regional detail as plain columns for analyse.py (same values as in note)
    cols = ["period_end", "release_date", "grm_total"] + [
        f"{a}_{r}" for r in ("east", "midcon", "gulf", "west") for a in ("grm", "bpd")]
    with open(HERE / "regional.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for p in sorted(best):
            row, res = best[p]
            w.writerow({"period_end": p, "release_date": row["filing_date"],
                        **{c: res.get(c, "") for c in cols[2:]}})


if __name__ == "__main__":
    main()

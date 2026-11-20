"""Read CF's saved earnings releases and write reported.csv (urea) and
reported_uan.csv.

The figure: "Average selling price per product ton" in the Urea (Granular
Urea) and UAN segment tables, current quarter = first number in the row.
"""
import csv
import html
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
REL = DATA / "releases"
MONTHS = {"March": "03-31", "June": "06-30", "September": "09-30", "December": "12-31"}
ASP = r"Average selling price per (?:product )?ton\s*\$\s*([\d,]+)"
VOL = r"Sales volume by product tons \(000s\)\s*([\d,]+)"
GM = r"Gross margin per product ton\s*\$\s*(\(?)\s*([\d,]+)"


def text_of(path):
    t = path.read_text(encoding="utf-8", errors="ignore")
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    return re.sub(r"\s+", " ", t)


def period_for(filing_date):
    """Quarter a results release covers: the last quarter ended before it."""
    y, m = int(filing_date[:4]), int(filing_date[5:7])
    if m <= 3:
        return f"{y - 1}-12-31"
    return f"{y}-" + {1: "03-31", 2: "06-30", 3: "09-30"}[(m - 1) // 3]


def parse(t, filing_date):
    period = period_for(filing_date)
    month = {"03": "March", "06": "June", "09": "September", "12": "December"}[period[5:7]]
    # check the release really covers that quarter
    covers = (re.search(rf"(?i)(three months|quarter) ended {month} 3[01],?\s*{period[:4]}", t)
              or re.search(rf"(?i)(fourth|first|second|third) quarter (of )?{period[:4]}", t))
    if not covers:
        return None
    out = {"period_end": period}
    for key, head in [("urea", r"(?:Granular )?Urea Segment"), ("uan", r"UAN Segment")]:
        for h in re.finditer(head, t):
            chunk = t[h.end():h.end() + 2500]
            a = re.search(ASP, chunk)
            v = re.search(VOL, chunk)
            if a:
                out[key] = int(a.group(1).replace(",", ""))
                if v:
                    out[key + "_kt"] = int(v.group(1).replace(",", ""))
                g = re.search(GM, chunk)
                if g:
                    out[key + "_gm"] = int(g.group(2).replace(",", "")) * (-1 if g.group(1) else 1)
                break
    return out


def main():
    index = json.loads((DATA / "release_index.json").read_text())
    best = {}
    for row in index:
        res = parse(text_of(REL / row["file"]), row["filing_date"])
        if not res or "urea" not in res:
            continue
        p = res["period_end"]
        if p not in best or row["filing_date"] < best[p][0]["filing_date"]:
            best[p] = (row, res)
    for name, key in [("reported.csv", "urea"), ("reported_uan.csv", "uan")]:
        rows = []
        for p in sorted(best):
            row, res = best[p]
            if key not in res:
                continue
            rows.append({"period_end": p, "reported_value": res[key],
                         "release_date": row["filing_date"], "source_url": row["url"],
                         "note": f"{key} average selling price, $ per product ton; "
                                 f"sales volume {res.get(key + '_kt', '')} thousand tons"})
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date",
                                              "source_url", "note"])
            w.writeheader()
            w.writerows(rows)
        print(name, len(rows), "quarters")
    cols = ["period_end", "release_date", "urea", "urea_kt", "urea_gm", "uan", "uan_kt", "uan_gm"]
    with open(HERE / "detail.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for p in sorted(best):
            row, res = best[p]
            w.writerow({"period_end": p, "release_date": row["filing_date"],
                        **{c: res.get(c, "") for c in cols[2:]}})
            print(p, row["filing_date"], row["doc"], res)


if __name__ == "__main__":
    main()

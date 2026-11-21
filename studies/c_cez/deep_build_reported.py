"""CEZ deep test: read CEZ's results spreadsheets (data/cez_xlsx, 2018 Q1 to
2026 Q3 plus FY 2017) and write single-quarter figures:

  cez_quarterly.csv   generation by source (TWh, gross, CEZ Group; plus Czechia
                      total) and EBITDA (CZK bn; group, and generation segment)

CEZ reports running totals from January (Q1, H1, 9M, FY), so
Q2 = H1 - Q1, Q3 = 9M - H1, Q4 = FY - 9M, using each file's own "current
period" column (values as first reported). The four quarters of 2017 are
derived the same way from the prior-year comparison columns of the 2018 files
(so they are as restated a year later, not as first reported); FY 2017 itself
comes from its own file. Group EBITDA for 2015 and 2016 comes from
data/ebitda_2015_2016.csv (typed from the 2016 results presentations).

Run: .venv/Scripts/python -I studies/c_cez/deep_build_reported.py   (about a minute)
"""
import csv
import pathlib

import openpyxl
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
XDIR = HERE / "data" / "cez_xlsx"
SRC = {"generated in-house (gross)": "total", "nuclear": "nuclear", "coal and lignite": "coal",
       "coal": "coal", "water": "hydro", "hydro": "hydro", "photovoltaic": "solar", "solar": "solar",
       "wind": "wind", "natural gas": "gas", "biomass": "biomass", "bio gas": "biogas", "biogas": "biogas"}
QEND = {"Q1": "03-31", "H1": "06-30", "9M": "09-30", "FY": "12-31"}
PREV = {"H1": "Q1", "9M": "H1", "FY": "9M"}


def num(c):
    return isinstance(c, (int, float)) and not isinstance(c, bool)


def parse(fn):
    wb = openpyxl.load_workbook(fn, data_only=True, read_only=True)
    cur, pri = {}, {}
    for ws in wb.worksheets:
        t = ws.title.lower()
        rows = [list(r) for r in ws.iter_rows(values_only=True)]
        if "balance" in t:
            for r in rows:
                labs = [(i, str(c).strip().lower()) for i, c in enumerate(r) if isinstance(c, str)]
                hits = [(i, SRC[s]) for i, s in labs if s in SRC]
                if not hits:
                    continue
                i0, key = hits[0]
                if key in cur:
                    continue
                nums = [c for c in r[i0 + 1:(hits[1][0] if len(hits) > 1 else len(r))] if num(c)]
                if len(nums) >= 2:
                    pri[key], cur[key] = nums[0] / 1000, nums[1] / 1000
                if len(hits) > 1 and key == "total":
                    cz = [c for c in r[hits[1][0] + 1:] if num(c)]
                    if cz:
                        cur["total_cz"] = cz[0] / 1000
        elif "segment" in t:
            head, n = None, 0
            for r in rows:
                txt = [str(c).strip() for c in r if isinstance(c, str)]
                if any(x.startswith("Generation") for x in txt) and any("Consol" in x for x in txt):
                    head = r
                if txt and txt[0] == "EBITDA" and head is not None:
                    d = cur if n == 0 else pri
                    n += 1
                    if "ebitda" in d:
                        continue
                    gen = sum(r[i] for i, h in enumerate(head)
                              if isinstance(h, str) and h.strip().startswith("Generation") and num(r[i]))
                    cons = [r[i] for i, h in enumerate(head) if isinstance(h, str) and "Consol" in h and num(r[i])]
                    d["ebitda"], d["ebitda_gen"] = cons[0] / 1000, gen / 1000
    return cur, pri


def main():
    cum, cum_prior = {}, {}
    for fn in sorted(XDIR.glob("*.xlsx")):
        year, kind = fn.stem.split("_")
        cur, pri = parse(fn)
        cum[(int(year), kind)] = cur
        cum_prior[(int(year) - 1, kind)] = pri
    for k in [(2017, "Q1"), (2017, "H1"), (2017, "9M")]:      # 2017 from the 2018 comparatives
        cum[k] = cum_prior[k]
    # 2015 and 2016 group EBITDA: read from the 2016 results presentations (PDF), CZK bn to one decimal
    for r in csv.DictReader(open(HERE / "data" / "ebitda_2015_2016.csv", encoding="utf-8")):
        cum.setdefault((int(r["year"]), r["period"]), {})["ebitda"] = float(r["ebitda_cumulative_czk_bn"])
    rel = {}
    for r in csv.DictReader(open(HERE / "data" / "reported_collected.csv", encoding="utf-8")):
        kind, year = r["period_label"].split()
        rel[(int(year), kind)] = r["release_date"]
    cols = ["total", "total_cz", "nuclear", "coal", "gas", "hydro", "solar", "wind", "biomass", "biogas",
            "ebitda", "ebitda_gen"]
    out = []
    for (year, kind) in sorted(cum, key=lambda k: (k[0], list(QEND).index(k[1]))):
        c = cum[(year, kind)]
        row = {"period_end": f"{year}-{QEND[kind]}", "release_date": rel.get((year, kind), ""),
               "basis": ("prior-year column of the 2018 file" if year == 2017 and kind != "FY" else
                         "EBITDA only, from 2016 presentations" if year < 2017 else "as first reported")}
        p = cum.get((year, PREV[kind])) if kind != "Q1" else {}
        if p is None:
            continue
        for k in cols:
            if k in c and (kind == "Q1" or k in p):
                row[k] = round(c[k] - (p[k] if kind != "Q1" else 0), 4)
            elif k in ("biogas",) and "total" in c:
                row[k] = 0.0
        out.append(row)
    df = pd.DataFrame(out).set_index("period_end")
    df["other"] = (df["total"] - df["nuclear"] - df["coal"]).round(4)
    df["ebitda"] = df["ebitda"].round(3)
    df.to_csv(HERE / "cez_quarterly.csv")
    pd.set_option("display.width", 250)
    print(df.drop(columns=["release_date", "basis"]).round(2).to_string())


if __name__ == "__main__":
    main()

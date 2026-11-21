"""Build Vale's quarterly iron ore sales and production from the 6-K texts in data/6k/.

Sales (thousand tonnes) come from the "Volume sold" table of each quarterly results release.
Two layouts are read:
  layout 1 (2014 to about 2022): "Volume sold ['000 metric tons 3Q19 2Q19 3Q18] Iron ore fines a b c
           [ROM ...] Pellets a b c"; columns are current quarter, previous quarter, year-ago.
  layout 2 (later): "Volume sold ('000 metric tons) Fines a b x% c x% ... Pellets a b x% c";
           columns are current, year-ago, change, previous quarter.
"Fines" exclude run-of-mine (ROM) ore in both layouts and include ore bought from third parties.

Production (thousand tonnes) comes from the production reports (see parse_production()).

The release date of each value is the filing date of the EARLIEST 6-K, filed after the quarter
ended, whose text contains that value written out (for example "75,513"). From 2018 the
production-and-sales report carries the sales figures one to three weeks before the results.

Writes reported.csv (fines + pellets sales, the main figure) and reported_wide.csv (all series,
with the year-ago values printed in the same release, so growth is on one basis).
"""
import csv
import glob
import html
import json
import os
import re
from collections import Counter

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
CIK = "917851"


def text(p):
    t = open(p, "rb").read().decode("utf-8", "ignore")
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    return re.sub(r"\s+", " ", t)


def qlabel(s):
    m = re.match(r"([1-4])Q(\d\d)", s)
    return pd.Period(f"20{m.group(2)}Q{m.group(1)}", freq="Q")


def num(s):
    return int(s.replace(",", ""))


N = r"(\d{1,3},\d{3}|\d{1,3})"
L1 = re.compile(r"Volume sold(?: [‘'`]?\s?0 ?0 ?0 ?met ?ric t ?ons ((?:[1-4]Q\d\d ?){2,3})(?:20\d\d ?){0,2})?"
                r"(?: [^\d]{0,40})? Iron ore fi ?nes ?\S? " + N + " " + N + " " + N, re.I)
P1 = re.compile(r"Pel ?l ?ets ?\S? " + N + " " + N + " " + N)
L2 = re.compile(r"Volume sold \([‘'`]?000 metric tons\) Fines ?\S? " + N + " " + N +
                r" -?[\d.]+ ?% " + N)
R1 = re.compile(r"ROM ?\S? " + N + " " + N + " " + N)
R2 = re.compile(r"ROM ?\S? " + N + " " + N + r" -?[\d.]+ ?% " + N)
P2 = re.compile(r"Pellets ?\S? " + N + " " + N + r" -?[\d.]+ ?% " + N)


def title_quarter(t):
    """The quarter in a report's title ("Vale's production and sales in 3Q19"), else None."""
    m = (re.search(r"(?i)production and sales in ([1-4]Q\d\d)", t[:8000]) or
         re.search(r"(?i)([1-4]Q\d\d) production report|production report.{0,20}?([1-4]Q\d\d)",
                   t[:8000]) or
         re.search(r"(?i)production (?:in|for) ([1-4]Q\d\d)", t[:3000]))
    if m:
        return qlabel(next(g for g in m.groups() if g))
    return None


def doc_quarter(t):
    """The quarter a results release is about: the most common quarter label in it."""
    labs = Counter(re.findall(r"\b([1-4]Q\d\d)\b", t))
    return qlabel(labs.most_common(1)[0][0]) if labs else None


def parse_sales(t):
    """The 'Volume sold' table of a quarterly results release. Total = fines + ROM + pellets;
    when the ROM row is not next to the fines row, the 'Total ROM volume sold' line (Mt, one
    decimal) is used."""
    q = doc_quarter(t)
    if q is None:
        return None
    res = None
    m = L2.search(t)
    if m:
        p = P2.search(t, m.end(), m.end() + 300)
        if p:
            r = R2.search(t, p.end(), p.end() + 200)
            res = dict(q=q, fines=num(m.group(1)), fines_ya=num(m.group(2)),
                       pellets=num(p.group(1)), pellets_ya=num(p.group(2)),
                       rom=num(r.group(1)) if r else None, rom_ya=num(r.group(2)) if r else None,
                       src="results layout 2", fp_pq=num(m.group(3)) + num(p.group(3)),
                       rom_pq=num(r.group(3)) if r else None)
    if res is None:
        for m in L1.finditer(t):
            if m.group(1):
                labs = [qlabel(x) for x in m.group(1).split()]
                if labs[0] != q:
                    continue
            p = P1.search(t, m.end(), m.end() + 300)
            if not p:
                continue
            v = [num(m.group(i)) for i in (2, 3, 4)]
            w = [num(p.group(i)) for i in (1, 2, 3)]
            r = R1.search(t[m.end():p.start()])
            res = dict(q=q, fines=v[0], fines_ya=v[2], pellets=w[0], pellets_ya=w[2],
                       rom=num(r.group(1)) if r else None, rom_ya=num(r.group(3)) if r else None,
                       src="results layout 1", fp_pq=v[1] + w[1],
                       rom_pq=num(r.group(2)) if r else None)
            break
    if res is None:
        return None
    if res["rom"] is None:
        r = re.search(r"Total ROM volume sold ?(?:\(Mt\))? (\d+\.\d) (\d+\.\d) (\d+\.\d)", t)
        if r:
            res["rom"], res["rom_ya"] = round(float(r.group(1)) * 1000), round(float(r.group(3)) * 1000)
            res["rom_pq"] = round(float(r.group(2)) * 1000)
            res["src"] += " (ROM from Mt line)"
        else:
            r = re.search(r"deduction of (\d+\.\d) Mt of ROM sales", t)
            res["rom"], res["rom_ya"] = (round(float(r.group(1)) * 1000) if r else 0), None
            res["src"] += " (ROM from text; year-ago total from the year-earlier release)"
    res["total"] = res["fines"] + res["pellets"] + res["rom"]
    if res.get("fp_pq") is not None and res.get("rom_pq") is not None:
        res["total_pq"] = res["fp_pq"] + res["rom_pq"]
    res["total_ya"] = (res["fines_ya"] + res["pellets_ya"] + res["rom_ya"]
                       if res["rom_ya"] is not None else None)
    return res


LAB = re.compile(r"(?<![/\d])(?:[1-4]Q\d\d|[1-4]H\d\d|\d[MH]\d\d|20\d\d)(?![/\d])")
PS_HEAD = re.compile(r"Sales [Ss]ummary (?:% change )?000. metric tons ((?:\S+ ){2,14}?)(?=Iron ore)")
PS_ROWS = {"ironore": re.compile(r"Iron ore ?(?:\(1\)|1|¹)? (?=\d)"),
           "fines": re.compile(r"(?:Iron ore fines|Fines) ?(?:1|¹)? ?(?=\d)"),
           "pellets": re.compile(r"(?:Iron ore pellets|Pellets) (?=\d)"),
           "rom": re.compile(r"(?:Iron ore ROM|ROM) (?=\d)")}


def unglue(v):
    """A footnote digit glued to a number ("SALES273,290") makes it implausibly large."""
    return int(str(v)[1:]) if v > 150000 else v


def row_numbers(seg):
    toks = re.findall(r"\d{1,3}(?:,\d{3})*(?:\.\d+)?(?: ?%)?", seg)
    return [num(x) for x in toks if not x.endswith("%") and "." not in x]


def parse_sales_summary(t):
    """The 'Sales summary' table of a production-and-sales report (2018 on). Columns are
    mapped by the quarter labels in the table header. 'Iron ore' is fines plus ROM up to 2023
    and fines plus pellets plus ROM from 2024; the total returned is always fines + ROM + pellets."""
    m = PS_HEAD.search(t)
    if not m:
        return None
    labs = [qlabel(x) if "Q" in x else x for x in LAB.findall(m.group(1))]
    if not labs or not isinstance(labs[0], pd.Period) or (labs[0] - 4) not in labs:
        return None
    q = labs[0]                                   # the first column is the current quarter
    body = t[m.end():m.end() + 900]
    out = {}
    for k, rx in PS_ROWS.items():
        r = rx.search(body)
        if not r:
            continue
        nums = row_numbers(body[r.end():r.end() + 120])
        if len(nums) < len(labs):
            continue
        out[k] = dict(zip(labs, nums))
    if "pellets" not in out or not ("ironore" in out or ("fines" in out and "rom" in out)):
        return None
    res = dict(q=q, src="sales summary")
    for when, lab in (("", q), ("_ya", q - 4)):
        io, pe = out.get("ironore", {}).get(lab), out["pellets"][lab]
        fi = out.get("fines", {}).get(lab)
        ro = out.get("rom", {}).get(lab)
        if fi is not None and ro is not None and io is not None and abs(io - (fi + pe + ro)) <= 3:
            tot = io                              # 2024 on: 'Iron ore' already includes pellets
        elif fi is not None and ro is not None:
            tot = fi + pe + ro                    # 2022-2023: fines, pellets, ROM rows
        else:
            tot = io + pe                         # 2018-2022: 'Iron ore' = fines + ROM
        res["total" + when] = tot
        res["pellets" + when] = pe
        res["fines" + when] = fi
        res["rom" + when] = ro
    pq = q - 1
    if pq in labs:
        io, pe = out.get("ironore", {}).get(pq), out["pellets"].get(pq)
        fi, ro = out.get("fines", {}).get(pq), out.get("rom", {}).get(pq)
        if fi is not None and ro is not None and io is not None and abs(io - (fi + pe + ro)) <= 3:
            res["total_pq"] = io
        elif fi is not None and ro is not None:
            res["total_pq"] = fi + pe + ro
        elif io is not None:
            res["total_pq"] = io + pe
    return res


def parse_sales_rows(t):
    """Fallback for production reports whose tables lost their layout (2018-2021): the rows
    'IRON ORE SALES' (fines + ROM) and 'PELLETS SALES', columns current, previous, year-ago."""
    q = title_quarter(t)
    a = re.search(r"I ?RON ORE SALES ?(?:\(\d\)|\d|¹)? ?(?=\d)", t)
    b = re.search(r"(?<!AND )PELLETS SALES ?(?=\d)", t)
    if not (a and b and q):
        return None
    x = [unglue(num(v)) for v in re.findall(r"\d{1,3},\d{3}", t[a.end():a.end() + 60])][:3]
    y = [num(v) for v in re.findall(r"\d{1,3},\d{3}", t[b.end():b.end() + 60])][:3]
    if len(x) < 3 or len(y) < 3:
        return None
    return dict(q=q, src="sales rows", total=x[0] + y[0], total_ya=x[2] + y[2], pellets=y[0],
                pellets_ya=y[2], fines=None, fines_ya=None, rom=None, rom_ya=None,
                total_pq=x[1] + y[1])


PROD_ROW = [re.compile(r"IRON ORE ?(?:\(\d\)|\d|¹)? ?PRODUCTION(?:\(\d\)|¹|\d(?=\D)| \d(?= ))?"),
            re.compile(r"\bIRON ORE (?=\d{1,3},\d{3} \d{1,3},\d{3} \d{1,3},\d{3})"),
            re.compile(r"Production Summary.{0,200}?Iron ore ?(?:\(1\)|1|¹)? ?(?=\d)", re.I),
            # 3Q26 release, where the table came out as labels first, then values by column
            re.compile(r"Production Summary.{0,200}?Iron ore ?\S? Pellets Copper Nickel (?=\d)",
                       re.I)]


def parse_production(t, date):
    """Iron ore production (thousand t) in a production report: the 'IRON ORE PRODUCTION' row,
    or 'IRON ORE' (own production, before third-party purchases) in 2014-2016, or the 'Iron ore'
    row of the 'Production Summary' table. Columns: current, previous quarter, year-ago up to
    2024; current, year-ago, previous quarter from 2025."""
    if not re.search(r"(?i)production and sales in|production in|production report|"
                     r"production summary", t[:8000]):
        return None
    for rx in PROD_ROW:
        m = rx.search(t)
        if m:
            break
    else:
        return None
    nums = [num(x) for x in re.findall(r"\d{1,3},\d{3}", t[m.end():m.end() + 110])][:5]
    # a footnote "1" glued to the first number ("PRODUCTION184,508") makes it implausibly large
    if nums and nums[0] > 150000:
        nums[0] -= 100000
    if len(nums) < 2:
        return None
    hl = LAB.findall(m.group(0)) if m.re.pattern.startswith("Production Summary") else []
    q = qlabel(hl[0]) if hl and "Q" in hl[0] else title_quarter(t)
    if "Pellets Copper Nickel" in m.re.pattern and len(nums) >= 3:
        nums = [nums[0], nums[2], None]           # iron ore now, iron ore year-ago (2025 layout)
    if q is None:
        lab = Counter(re.findall(r"\b([1-4]Q\d\d)\b", t[:6000]))
        if not lab:
            return None
        q = qlabel(lab.most_common(1)[0][0])
    if date >= "2025-01-01":
        cur, ya, pq = nums[0], nums[1], (nums[2] if len(nums) > 2 else None)
    else:
        cur, pq, ya = nums[0], nums[1], (nums[2] if len(nums) > 2 else None)
    # year-to-date column (9M in third-quarter reports), when the table has one
    ytd = nums[3] if len(nums) > 3 and q.quarter > 1 and nums[3] > cur else None
    return dict(q=q, prod=cur, prod_ya=ya, prod_pq=pq, prod_ytd=ytd)


GUIDE = re.compile(r"(?i)(?:iron ore|fines)[^.]{0,120}?(?:guidance|expected|estimated)[^.]{0,120}?"
                   r"(?P<lo>\d{3})\s?(?:-|–|to)\s?(?P<hi>\d{3})\s?(?:Mt|million)")
# the production summary table of the newer reports: "2026 guidance Iron ore¹ 84,255 ... 335-345 Mt"
GUIDE_TABLE = re.compile(r"(?P<yr>20\d\d) guidance Iron ore.{0,160}?(?P<lo>\d{3})\s?[-–]\s?"
                         r"(?P<hi>\d{3}) ?Mt")


BACKFILL = {
    "2017Q2": ("2017-07-27", "0001104659-17-047202", "results release tables scrambled"),
    "2018Q2": ("2018-07-16", "0001104659-18-045155", "production report tables scrambled"),
    "2022Q2": ("2022-07-20", "0001292814-22-003103", "report filed as page images"),
    "2023Q1": ("2023-04-14", "0001292814-23-001557", "report filed as page images (earliest "
               "candidate; another image filing on 2023-04-20)"),
    "2023Q3": ("2023-10-18", "0001292814-23-004223", "report filed as page images"),
    "2024Q4": ("2025-01-28", "0001292814-25-000174", "report filed as page images"),
    "2025Q2": ("2025-07-23", "0001292814-25-002715", "date only: report filed as page images; "
               "values from a later text filing"),
}


# 2023 reports exclude the Midwestern System (sold in 2022) from history; the 1Q22 report gives
# 1Q22 iron ore sales ex-Midwestern (52,347) next to pellets (7,011)
YA_OVERRIDE = {"2023Q1": (52347 + 7011, "; year-ago base ex-Midwestern from the 1Q22 report")}


def main():
    primary = {(d, a): doc for d, a, f, doc in json.load(open(os.path.join(DATA, "6k_list.json")))}
    docs, seen = [], set()
    for date, acc, form, doc in json.load(open(os.path.join(DATA, "6k_kept.json"))):
        tag = "" if primary.get((date, acc)) == doc else "__" + re.sub(r"[^\w.-]", "_", doc)[:-4]
        p = os.path.join(DATA, "6k", f"{date}_{acc}{tag}.htm")
        if os.path.exists(p) and p not in seen:
            seen.add(p)
            docs.append((date, acc, form, doc, text(p)))
    docs.sort()
    rows = {}
    for date, acc, form, doc, t in docs:
        cands = []
        if len(t) < 60000:
            cands += [parse_sales_summary(t), parse_sales_rows(t)]
        if len(t) >= 40000:
            cands.append(parse_sales(t))
        for s in cands:
            if not s:
                continue
            qe = s["q"].end_time.date().isoformat()
            if date <= qe or (pd.Timestamp(date) - pd.Timestamp(qe)).days > 120:
                continue
            url = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"
            r = rows.setdefault(s["q"], dict(q=s["q"]))
            if "first_date" not in r:              # docs are in date order: first one wins
                r.update(first_date=date, first_url=url, src=s["src"], total=s["total"],
                         total_ya=s["total_ya"])
            if s.get("total_pq") is not None and "total_pq" not in r:
                r["total_pq"] = s["total_pq"]
            # fines and pellets on their own (fines exclude ROM): first document that has them
            if s.get("fines") is not None and "fines" not in r:
                r.update(fines=s["fines"], fines_ya=s["fines_ya"], fines_date=date)
            if s.get("pellets") is not None and "pellets" not in r:
                r.update(pellets=s["pellets"], pellets_ya=s["pellets_ya"])
            if s["src"].startswith("results") and "results_date" not in r:
                r.update(results_date=date, results_url=url)
            break

    # production: first production report filed after each quarter end
    prod = {}
    for date, acc, form, doc, t in docs:
        if len(t) > 140000:
            continue
        r = parse_production(t, date)
        if not r:
            continue
        qe = r["q"].end_time.date().isoformat()
        if date <= qe or (pd.Timestamp(date) - pd.Timestamp(qe)).days > 60 or r["q"] in prod:
            continue
        r.update(prod_date=date, prod_url=
                 f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}")
        prod[r["q"]] = r
    P = pd.DataFrame(prod.values()).set_index("q").sort_index()
    # consistency check: the previous-quarter and year-ago columns must match the current value
    # printed in those quarters' own reports within 2% (else the row was misread: drop it)
    # (a quarter fails only if BOTH columns disagree, since the definition changed in 2016)
    P["ok"] = True
    for q in P.index:
        bad = []
        for col, lag in (("prod_pq", 1), ("prod_ya", 4)):
            v = P.at[q, col]
            if (q - lag) in P.index and not pd.isna(v):
                bad.append(abs(v / P.at[q - lag, "prod"] - 1) > 0.02)
        if bad and all(bad):
            P.at[q, "ok"] = False
    print("\nProduction reports (thousand t):")
    print(P.drop(columns=["prod_url"]).to_string())
    print("dropped as inconsistent:", [str(x) for x in P.index[~P.ok]])
    P = P[P.ok]
    # guidance mentions in any document
    g = []
    for date, acc, form, doc, t in docs:
        for rx in (GUIDE, GUIDE_TABLE):
            for m in rx.finditer(t):
                g.append(dict(date=date, low=int(m.group("lo")), high=int(m.group("hi")),
                              year=m.groupdict().get("yr"), text=m.group(0)[-160:],
                              url=f"https://www.sec.gov/Archives/edgar/data/{CIK}/"
                                  f"{acc.replace('-', '')}/{doc}"))
    G = pd.DataFrame(g).drop_duplicates(["date", "low", "high"])
    G.to_csv(os.path.join(HERE, "guidance_mentions.csv"), index=False)
    # Quarters whose own report has no machine-readable sales table: the value is the
    # previous-quarter column of the next quarter's report, the year-ago base is the first print
    # of the year-earlier quarter, and the release date is the filing date of the quarter's own
    # report (EDGAR holds it only as page images, or with its tables scrambled).
    for q, (date, acc, note) in BACKFILL.items():
        q = pd.Period(q, "Q")
        nxt = rows.get(q + 1, {})
        if q in rows and "total" in rows[q] and not note.startswith("date only"):
            continue
        if q in rows and note.startswith("date only"):
            rows[q].update(first_date=date, src=rows[q]["src"] + "; " + note,
                           first_url=f"https://www.sec.gov/Archives/edgar/data/{CIK}/"
                                     f"{acc.replace('-', '')}/")
            continue
        if "total_pq" not in nxt or (q - 4) not in rows:
            print("cannot backfill", q)
            continue
        ya = YA_OVERRIDE.get(str(q), (rows[q - 4]["total"], ""))
        rows[q] = dict(q=q, total=nxt["total_pq"], total_ya=ya[0],
                       first_date=date, src="backfilled: " + note + ya[1],
                       first_url=f"https://www.sec.gov/Archives/edgar/data/{CIK}/"
                                 f"{acc.replace('-', '')}/")
    # a results release without a ROM year-ago value: the year-ago total is the previous-quarter
    # column of the release three quarters earlier
    for q, r in rows.items():
        if r.get("total_ya") is None:
            r["total_ya"] = rows.get(q - 3, {}).get("total_pq")
    w = pd.DataFrame(rows.values()).sort_values("q")
    qe = w.q.dt.end_time.dt.normalize()
    w["days_first"] = (pd.to_datetime(w.first_date) - qe).dt.days
    w["days_results"] = (pd.to_datetime(w.results_date) - qe).dt.days
    # restatement check: year-ago value printed now against the value first printed a year before
    first = w.set_index("q")
    w["total_restated"] = [(r.total_ya - first.loc[r.q - 4, "total"])
                           if (r.q - 4) in first.index else None for r in w.itertuples()]
    w = w.merge(P[["prod", "prod_ya", "prod_ytd", "prod_date", "prod_url"]].reset_index(), on="q",
                how="outer").sort_values("q")
    w.to_csv(os.path.join(HERE, "reported_wide.csv"), index=False)
    w = w.dropna(subset=["total"])
    w = w[w.q >= pd.Period("2014Q1", "Q")]
    with open(os.path.join(HERE, "reported.csv"), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["period_end", "reported_value", "release_date", "source_url", "note"])
        for r in w.itertuples():
            cw.writerow([r.q.end_time.date().isoformat(), int(r.total), r.first_date, r.first_url,
                         f"thousand t of iron ore sold: fines (incl. third-party purchases) + "
                         f"pellets + run-of-mine; year-ago value in the same release "
                         f"{int(r.total_ya)}; read from {r.src}"])
    pd.set_option("display.width", 220)
    print(w[["q", "total", "total_ya", "total_restated", "fines", "fines_ya", "pellets",
             "pellets_ya", "src", "first_date", "days_first", "results_date",
             "days_results"]].to_string(index=False))
    allq = pd.period_range("2015Q1", w.q.max(), freq="Q")
    print("missing quarters:", [str(x) for x in allq if x not in set(w.q)])
    print("guidance mentions:", len(G))

if __name__ == "__main__":
    main()

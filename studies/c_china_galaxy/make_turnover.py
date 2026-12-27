"""Day pages -> data/turnover_days.csv (local) and turnover_quarters.csv (published totals). Rules: frozen_choices.json."""
import csv
import datetime as dt
import json
import re

from get_turnover import DATA, QUARTERS
from net import HERE
from trading_days import open_days, quarter_range, weekdays

F = ["sh_a", "sz_a", "sh_all", "sz_all", "sh_vol", "sz_vol", "sh_cap", "sz_cap"]


def num(s):
    m = re.search(r"-?[\d,]*\.?\d+", s or "")
    return float(m.group(0).replace(",", "")) if m else None


def read(p):
    """returns {field: (own date of that exchange, value)}"""
    rows = json.loads(p.read_text(encoding="utf-8"))["data"]
    head = [re.sub("<.*?>", " ", c[0]) for c in rows[0]["td"]]
    date = {k: dt.datetime.strptime(re.search(r"(\d\d/\d\d/\d{4})", next(h for h in head if n in h)).group(1),
                                    "%d/%m/%Y").date() for k, n in (("sh", "Shanghai"), ("sz", "Shenzhen"))}
    assert rows[1]["td"][2] == ["A Share", "B Share"] and rows[1]["td"][3] == ["A Share", "B Share"], p
    lab = {re.sub(r"\s+", " ", re.sub("<.*?>", " ", r["td"][0][0])).strip(): r["td"] for r in rows[2:]}
    pick = {"a": "Total turnover (Mil. dollars)", "all": "Total market turnover (Mil. dollars)",
            "vol": "Total turnover (Mil. shares)", "cap": "Total market capitalisation (Bil. dollars)"}
    return {f"{e}_{k}": (date[e], num(lab[n][2 if e == "sh" else 3][0])) for e in ("sh", "sz") for k, n in pick.items()}


def main():
    days, extra = {}, []
    for q in QUARTERS:
        expected = set(open_days(q))
        for d in weekdays(*quarter_range(q)):
            p = DATA / "days" / f"{d:%Y%m%d}.json"
            if not p.exists():
                if d in expected:
                    raise SystemExit(f"{d} not fetched")
                continue
            r = {k: v for k, (own, v) in read(p).items() if own == d and v}
            if d not in expected and r:
                extra.append(d)
            if d in expected or r:
                days[d] = r
    order = sorted(days)
    gaps = {(d, f) for d in order for f in F if f not in days[d]}      # open day without its own figure
    qof = {d: q for q in QUARTERS for d in order if quarter_range(q)[0] <= d <= quarter_range(q)[1]}
    count = {(q, f): sum(1 for d, g in gaps if g == f and qof[d] == q) for q in QUARTERS for f in F}
    blank = {k for k, n in count.items() if n > 5}                     # more than 5 in a quarter: left empty
    for i, d in enumerate(order):
        for f in F:
            if (d, f) in gaps:                                         # otherwise: mean of the nearest day each side
                near = [next((days[x][f] for x in seq if (x, f) not in gaps), None)
                        for seq in (order[i - 1::-1] if i else [], order[i + 1:])]
                near = [x for x in near if x]
                days[d][f] = sum(near) / len(near) if near and (qof[d], f) not in blank else None
    with open(DATA / "turnover_days.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["date"] + F)
        for d in order:
            w.writerow([d] + [days[d][f] for f in F])
    with open(HERE / "turnover_quarters.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["quarter", "open_days"] + [f + ("_mean" if f.endswith("cap") else "_sum") for f in F])
        for q in QUARTERS:
            a, b = quarter_range(q)
            ds = [d for d in order if a <= d <= b]
            w.writerow([q, len(ds)] + ["" if (q, f) in blank else
                                  round(sum(days[d][f] for d in ds) / (len(ds) if f.endswith("cap") else 1), 1) for f in F])
    print("open days", len(order), "| filled from neighbours", sorted((str(d), f) for d, f in gaps if (qof[d], f) not in blank)[:40],
          "| left empty", sorted(blank), "| open though listed as shut",
          [str(d) for d in extra])


if __name__ == "__main__":
    main()

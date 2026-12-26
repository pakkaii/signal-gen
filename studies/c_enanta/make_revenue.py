"""Royalty by calendar quarter from data.sec.gov company facts: earliest filing that gives each three-month value; July-September = year less nine months."""
import json, datetime as dt, sys
g = json.load(open(sys.argv[1]))["facts"]["us-gaap"]; D = dt.date.fromisoformat
def table(tag):
    q, y, n = {}, {}, {}
    for x in sorted(g[tag]["units"]["USD"], key=lambda x: x["filed"]):
        if "start" not in x: continue
        d = (D(x["end"]) - D(x["start"])).days; k = (x["start"], x["end"])
        for lo, hi, T in ((80, 100, q), (265, 285, n), (355, 375, y)):
            if lo <= d <= hi: T.setdefault(x["end"], (x["val"] / 1e6, x["filed"], x["form"], x["accn"]))
    return q, n, y
if __name__ == "__main__":
    for t in ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "RoyaltyRevenue", "OtherSalesRevenueNet", "RevenueRecognitionMilestoneMethodRevenueRecognized"):
        q, n, y = table(t); print("==", t)
        for name, T in (("quarter", q), ("nine months", n), ("year", y)):
            print(name); [print("  ", e, *v[:3]) for e, v in sorted(T.items())]
    rel = sorted({d for f, d, i in zip(*(json.load(open(sys.argv[2]))["filings"]["recent"][k] for k in ("form", "filingDate", "items"))) if f == "8-K" and "2.02" in i})
    r1, r2 = table("RevenueFromContractWithCustomerExcludingAssessedTax"), table("Revenues"); fee = {"2015-12-31": 30.576, "2017-12-31": 15.0, "2017-09-30": 65.0, "2022-12-31": 1.0}
    out = []
    for yr in range(2015, 2027):
        for k, e in ((1, "03-31"), (2, "06-30"), (3, "09-30"), (4, "12-31")):
            end = f"{yr}-{e}"
            if not "2015-12-31" <= end <= "2026-09-30": continue
            def get(i): return min((t[i][end] for t in (r2, r1) if end in t[i]), key=lambda v: v[1], default=None)
            if k == 3:
                y = get(2); n = min((t[1][f"{yr}-06-30"] for t in (r2, r1) if f"{yr}-06-30" in t[1]), key=lambda v: v[1]); v, how = y[0] - n[0], "year less nine months"; acc = y[3]
            else: x = get(0); v, how, acc = x[0], "three months", x[3]
            d = next(x for x in rel if x > end); out.append([f"{yr}Q{k}", f"{v - fee.get(end, 0):.3f}", d, how + (f"; {fee[end]} of milestone or licence or contract income taken out" if end in fee else ""), "data.sec.gov company facts; filing " + acc])
    with open("revenue.csv", "w", encoding="utf-8", newline="") as h:
        h.write("quarter,royalty_musd,release_date,how,source\n"); [h.write(",".join(r) + "\n") for r in out]

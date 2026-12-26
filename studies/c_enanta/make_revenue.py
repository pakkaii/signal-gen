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

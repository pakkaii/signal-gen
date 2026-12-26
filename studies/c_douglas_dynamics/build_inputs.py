"""Builds the four input tables: reported.csv, outlook.csv, purchases.csv, snow_quarters.csv. Prints counts only."""
import csv, json, datetime as dt, pathlib, re
import net
H = net.HERE
D = dt.date.fromisoformat

def reported():
    g = json.load(open(net.DATA / "facts.json", encoding="utf-8"))["facts"]["us-gaap"]
    first = {}
    for k in ("SalesRevenueNet", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax"):
        for x in g[k]["units"]["USD"]:
            if "start" not in x: continue
            n = round((D(x["end"]) - D(x["start"])).days / 91.3)
            key = (x["end"], n)
            # several values can share a period in one filing (segments are not in this file); keep the first filed
            if key not in first or x["filed"] < first[key][0]: first[key] = (x["filed"], x["val"], x["accn"], x["form"])
    out = []
    for y in range(2010, 2027):
        for q, e in ((1, "03-31"), (2, "06-30"), (3, "09-30"), (4, "12-31")):
            end = f"{y}-{e}"
            if q == 4:
                a, b = first.get((end, 4)), first.get((f"{y}-09-30", 3))
                if not a or not b: continue
                v, how, f = a[1] - b[1], "year less nine months", a
            elif (end, 1) in first:
                f = first[(end, 1)]; v, how = f[1], "as filed"
            elif q == 1 and (f"{y}-06-30", 2) in first:
                f = first[(f"{y}-06-30", 2)]; v, how = f[1] - first[(f"{y}-06-30", 1)][1], "half year less second quarter"
            else: continue
            out.append([f"{y}Q{q}", end, round(v / 1e6, 3), how, f[3], f[0], f[2]])
        nine = first.get((f"{y}-09-30", 3))
        if nine: out.append([f"{y}9M", f"{y}-09-30", round(nine[1] / 1e6, 3), "as filed", nine[3], nine[0], nine[2]])
    rel = {}
    for r in csv.DictReader(open(H / "release_dates.csv", encoding="utf-8")): rel[r["period"]] = r["release_date"]
    with open(H / "reported.csv", "w", newline="", encoding="utf-8") as fo:
        w = csv.writer(fo); w.writerow("period,period_end,net_sales_usd_m,how,form,first_filed_in_data,accession,company_release_date".split(","))
        for r in out: w.writerow(r + [rel.get(r[0].replace("9M", "Q3"), "")])
    return len(out)

CITY = {"USW00094846": "Chicago", "USW00094847": "Detroit", "USW00014839": "Milwaukee", "USW00014922": "Minneapolis", "USW00014820": "Cleveland",
        "USW00014733": "Buffalo", "USW00014739": "Boston", "USW00014740": "Hartford", "USW00094823": "Pittsburgh", "USW00013739": "Philadelphia",
        "USW00094728": "New York", "USW00014735": "Albany"}

def snow():
    m = {}
    for r in csv.DictReader(open(net.DATA / "snow_gsom.csv", encoding="utf-8")):
        if r["SNOW"].strip(): m[(r["STATION"], r["DATE"])] = float(r["SNOW"])
    n = 0
    with open(H / "snow_months.csv", "w", newline="", encoding="utf-8") as fo:
        w = csv.writer(fo); w.writerow(["city", "station", "month", "snow"])
        for (s, d), v in sorted(m.items()):
            if d[5:] in ("10", "11", "12", "01", "02", "03"): w.writerow([CITY[s], s, d, v]); n += 1
    return n

if __name__ == "__main__":
    print("reported rows", reported(), "snow rows", snow())

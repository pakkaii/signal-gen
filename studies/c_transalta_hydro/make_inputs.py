"""Builds data/reported.csv from the typed reading of the reports (data/reading1.csv), checks it against a second reading of other places
in the reports (data/reading2.csv) and fills the 13 dams' quarters of 2017 with stand-ins, for the rivals' memory only.
Prints agreement, not amounts."""
import csv
A = {r["quarter"]: r for r in csv.DictReader(open("data/reading1.csv", encoding="utf-8"))}
S = {r["quarter"]: r for r in csv.DictReader(open("data/stand2017.csv"))}
raw = {k: float(S[k]["contract2017"]) * float(A["2018" + k]["dams"]) / float(S[k]["contract2018"]) for k in ("Q1", "Q2", "Q3", "Q4")}
f = float(S["year_dams"]["contract2017"]) / sum(raw.values()); print("2017 stand-ins scaled by %.3f to the printed year" % f)
for k, v in raw.items(): A["2017" + k]["dams"] = round(v * f, 1); A["2017" + k]["note"] += " dams: stand-in"
ok = 0
for r in csv.DictReader(open("data/reading2.csv", encoding="utf-8")):
    q = r["quarters"].split(); d = sum(float(A[x]["dams"]) for x in q) - float(r["dams"]); o = sum(float(A[x]["total"]) for x in q) - float(r["dams"]) - float(r["contract_or_other"])
    if d or o: print("differs:", r["what"], "dams %+.0f, total %+.0f" % (d, o))
    else: ok += 1
print("second reading agrees in", ok, "places")
with open("data/reported.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["quarter", "dams", "total", "document", "note"]); [w.writerow([k, r["dams"], r["total"], r["document"], r["note"]]) for k, r in A.items()]

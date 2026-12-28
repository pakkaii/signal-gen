"""data/shares.csv from the World Bank's Global Economic Monitor (mainland China share index, US dollars, monthly), saved by one API call."""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent
r = json.load(open(H / "data" / "web" / "wb_china_shares.json", encoding="utf8"))[1]
with open(H / "data" / "shares.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["year", "month", "index"]); w.writerows(sorted([int(x["date"][:4]), int(x["date"][5:]), x["value"]] for x in r))
print(len(r), "months", min(x["date"] for x in r), "to", max(x["date"] for x in r))

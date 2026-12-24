"""Signal and price table. Reads no Kinross figure. Writes exports.csv (monthly)."""
import csv, glob, json, pandas as pd
x = pd.read_excel("data/CMO-Historical-Data-Monthly.xlsx", sheet_name="Monthly Prices", header=None)
col = [j for j in range(x.shape[1]) if str(x.iloc[4, j]).strip() == "Gold"]
assert len(col) == 1 and str(x.iloc[5, col[0]]).strip() == "($/troy oz)"
price = {str(a): float(b) for a, b in zip(x.iloc[6:, 0], x.iloc[6:, col[0]]) if isinstance(b, (int, float)) and b == b}
rows = {}
for f in sorted(glob.glob("data/7108_*.json")):
    for r in json.load(open(f, encoding="utf-8"))["data"]["list"]:
        if r["noMunMinsgUf"] == "Paracatu - MG" and r["headingCode"] == "7108":
            k = f"{r['year']}M{int(r['monthNumber']):02d}"
            assert k not in rows
            rows[k] = (int(r["metricKG"]), int(r["metricFOB"]))
months = [f"{y}M{m:02d}" for y in range(2015, 2027) for m in range(1, 13) if (y, m) <= (2026, 11)]
assert sorted(rows) == months
with open("exports.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["month", "export_kg_gross", "export_usd_fob", "gold_price_usd_oz"])
    for k in months:
        w.writerow([k, *rows[k], price[k]])
print(len(months), "months written")

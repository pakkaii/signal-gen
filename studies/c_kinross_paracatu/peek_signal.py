"""Look at the signal alone (no Kinross figure is read here): kilos, dollars and the purity they imply at the month's gold price."""
import json, glob, pandas as pd
x = pd.read_excel("data/CMO-Historical-Data-Monthly.xlsx", sheet_name="Monthly Prices", header=None)
c = [j for j in range(x.shape[1]) if str(x.iloc[4, j]).strip() == "Gold"][0]
print(list(x.iloc[4:6, c]))
P = {str(a): float(b) for a, b in zip(x.iloc[6:, 0], x.iloc[6:, c]) if str(b) not in ("nan", "…")}
rows = {}
for f in sorted(glob.glob("data/7108_*.json")):
    for r in json.load(open(f, encoding="utf-8"))["data"]["list"]:
        if r["noMunMinsgUf"] == "Paracatu - MG":
            k = f"{r['year']}M{r['monthNumber']}"
            assert k not in rows
            rows[k] = (int(r["metricKG"]), int(r["metricFOB"]))
print(len(rows))
for y in range(2015, 2027):
    print(y, " ".join(f"{rows[k][0]:5d}/{rows[k][1]/1e6:5.1f}/{rows[k][1]/rows[k][0]*0.0311034768/P[k]:.2f}" for m in range(1, 13) if (k := f"{y}M{m:02d}") in rows))

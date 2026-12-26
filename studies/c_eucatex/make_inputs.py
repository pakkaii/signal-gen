"""make_inputs.py: customs.csv (fibreboard exports, heading 4411, by month: Salto, Botucatu, all Brazil) and dollar.csv from files already on disk.
Checks that every month and town is there. No company figure is read."""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent; S = H.parent
out = {}
for y in range(2015, 2027):
    d = json.load(open(S / f"idea_scout/data/round8_P/7202_4411_{y}.json", encoding="utf-8"))
    for r in d["data"]["list"]:
        if r["headingCode"] != "4411": continue
        assert int(r["year"]) == y
        k = f"{y}-{int(r['monthNumber']):02d}"; t = r["noMunMinsgUf"]; o = out.setdefault(k, dict.fromkeys(("salto_usd", "salto_kg", "botucatu_usd", "botucatu_kg", "brazil_usd", "brazil_kg"), 0))
        for a, b in (("usd", "metricFOB"), ("kg", "metricKG")):
            o["brazil_" + a] += int(r[b])
            if t == "Salto - SP": o["salto_" + a] += int(r[b])
            if t == "Botucatu - SP": o["botucatu_" + a] += int(r[b])
with open(H / "customs.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["month", *next(iter(out.values()))])
    for k in sorted(out): w.writerow([k, *out[k].values()])
print(len(out), "months", min(out), max(out), "| months with a zero town:", [k for k, v in out.items() if not v["salto_kg"] or not v["botucatu_kg"]])
fx = json.load(open(S / "f_brazil_exporters/data/bcb_usd_monthly_3698.json"))
with open(H / "dollar.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["month", "reais_per_dollar"])
    for r in fx:
        m = r["data"][6:] + "-" + r["data"][3:5]
        if m >= "2014-01": w.writerow([m, r["valor"]])

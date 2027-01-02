"""Hydropower output of zone NO2 by month (Statistics Norway, table 14093, CC BY 4.0), from the file the scouts already downloaded; a month withheld by the office takes the middle of its neighbours."""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent; d = json.load(open(H.parent / "idea_scout/notes/round15/files/75_work/ssb_14093.json", encoding="utf-8"))
T = list(d["dimension"]["Tid"]["category"]["index"]); v = d["value"]; n = 0
with open(H / "data/zone.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.writer(g); w.writerow(["month", "mwh"])
    for i, t in enumerate(T):
        if t > "2026M09": break
        x = v[i]
        if x is None: x = (v[i - 1] + v[i + 1]) / 2; n += 1
        w.writerow([t.replace("M", "-"), x])
print("months", i, "filled", n)

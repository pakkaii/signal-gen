"""Rebuilds S and R from the daily DMI files of the Alm. Brand study (read only) and compares them with its index.csv;
checks the claims list against printed yearly figures. Prints no index value."""
import csv, json, sys, datetime as dt, collections, pathlib
H = pathlib.Path(__file__).resolve().parent; A = H.parent / "c_alm_brand"; src = (A / "build_index.py").read_text(encoding="utf-8")
ns = {}; i = src.index("PROV = {"); exec(src[i:src.index("YEARS, PAR")], ns); PROV = ns["PROV"]
j = json.load(open(A / "data/pop.json")); ix = j["dimension"]["geo"]["category"]["index"]; tot = {g: j["value"][str(k)] for g, k in ix.items()}; T = sum(tot.values())
W = {m: tot[g] / T / len(v.split()) for g, v in PROV.items() for m in v.split()}; assert len(W) == 98
S = collections.Counter()
for key, par, lim in (("S", "max_wind_speed_3sec", 24.5), ("R", "max_precip_30m", 10)):
    day = collections.defaultdict(list)
    for y in range(2011, 2027):
        for r in csv.DictReader(open(A / f"data/daily/{par}_{y}.csv", encoding="utf-8")):
            m = r["muni"].lstrip("0")
            if m in W and r["value"]: day[r["date"]].append((m, float(r["value"])))
    for d, v in day.items():
        v = dict(v); S[key, f"{d[:4]}Q{(int(d[5:7]) + 2) // 3}"] += sum(W[m] * max(0, x - lim) for m, x in v.items()) / sum(W[m] for m in v)
old = [r for r in csv.DictReader(open(A / "index.csv")) if "2014Q1" <= r["period"] <= "2026Q3"]
print("quarters", len(old), "largest difference S, R:", *(round(max(abs(S[k, r["period"]] - float(r[k])) for r in old), 5) for k in "SR"), "lowest share of days", min(float(r["days_share"]) for r in old))
cl = {r["period"]: float(r["value"]) for r in csv.DictReader(open(H / "claims.csv", encoding="utf-8"))}
yr = {2014: 2.4, 2015: 3.4, 2016: 2.0, 2017: 1.7, 2018: 2.0, 2019: 1.9, 2020: 1.6, 2021: 1.9, 2022: 1.7, 2023: 3.4, 2024: 2.4, 2025: 1.5}
print("quarters in claims.csv", len(cl)); print("printed year less mean of its quarters:", {y: round(v - sum(cl[f"{y}Q{q}"] for q in (1, 2, 3, 4)) / 4, 2) for y, v in yr.items()})
d = [int(r["days_after_forecast_date"]) for r in csv.DictReader(open(H / "claims.csv", encoding="utf-8")) if r["period"][:4] not in ("2014", "2015", "2020", "2021", "2022", "2023")]
print("days from forecast date to report, counted quarters: n", len(d), "min", min(d), "max", max(d), "median", sorted(d)[len(d) // 2])

"""Three Eurostat requests (data set DS-045409), then data/trade.csv. Prints row counts and gaps only, no value."""
import csv, io, sys
from net import fetch, DATA
U = "https://ec.europa.eu/eurostat/api/comext/dissemination/sdmx/2.1/data/DS-045409/M.{}.{}.{}.{}.QUANTITY_IN_100KG+VALUE_IN_EUROS?format=SDMX-CSV&startPeriod=2012-01&endPeriod=2026-06"
J = {"be_x": ("BE", "WORLD+EXT_EU27_2020+GB", "28258000", "2"), "eu_x": ("EU27_2020", "EXT_EU27_2020+GB", "28258000", "2"), "eu_m": ("EU27_2020", "EXT_EU27_2020+GB", "28258000+81101000", "1")}
N = {("BE", "28258000", "2"): "BE_X", ("EU27_2020", "28258000", "2"): "EU_X_OXIDE", ("EU27_2020", "28258000", "1"): "EU_M_OXIDE", ("EU27_2020", "81101000", "1"): "EU_M_METAL"}
V = {}
for n, a in J.items():
    s, h, b = fetch(U.format(*a), DATA / f"trade/{n}.csv"); print(n, s, len(b))
    if s != 200: print(b[:400]); sys.exit("stopped")
    for r in csv.DictReader(io.StringIO(b.decode("utf-8-sig"))):
        p = {"WORLD": "WORLD", "EXT_EU27_2020": "EXT", "GB": "GB"}[r["partner"]]; k = (N[(r["reporter"], r["product"], r["flow"])] + "_" + p, r["TIME_PERIOD"])
        V.setdefault(k, {})[r["indicators"]] = float(r["OBS_VALUE"])
        up = r["LAST UPDATE"]
print("file of", up)
with open(DATA / "trade.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("series month eur kg".split())
    for (s, m), v in sorted(V.items()): w.writerow([s, m, v.get("VALUE_IN_EUROS", 0), v.get("QUANTITY_IN_100KG", 0) * 100])
al = [f"{y}-{m:02d}" for y in range(2012, 2027) for m in range(1, 13) if (y, m) <= (2026, 6)]
for s in sorted({k[0] for k in V}):
    g = [m for m in al if (s, m) not in V or not V[(s, m)].get("VALUE_IN_EUROS") or not V[(s, m)].get("QUANTITY_IN_100KG")]; print(s, "months", len(al) - len(g), "missing", g[:8], "..." if len(g) > 8 else "")

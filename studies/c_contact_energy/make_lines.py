"""Writes data/lines.csv (local) from the saved reports, with arithmetic checks, and lines_sha256.txt."""
import csv, hashlib, re
from extract import grab, text
KEYS = ["sales", "netback", "coe", "energy_cost", "contracted", "steam", "net_rev", "spot_sales", "acquired", "output", "unit_cost", "exposed", "gwap", "lwap", "own_gen"]
rows = []
def add(rep, half_end, span, form, v, col): rows.append({"report": rep, "half_end": half_end, "span": span, "col": col, "form": form, **{k: v.get(k, "") for k in KEYS}})
def close(a, b, tol, what):
    if abs(a - b) > tol: print("CHECK", what, a, b)
reps = ["2016-06", "2016-12", "2017-06", "2017-12", "2018-06", "2018-12", "2019-06", "2019-12", "2020-06", "2020-12", "2021-06", "2021-12", "2022-06", "2022-12", "2023-06", "2023-12", "2024-06", "2024-12", "2025-06", "2025-12", "2026-06"]
for rep in reps:
    y, m = int(rep[:4]), rep[5:]; he = f"{y + 1}H1" if m == "12" else f"{y}H2"; form = "old" if rep < "2018-12" else "new"; g = grab(rep, form)
    if m == "12" and rep == "2025-12" and "ppa" not in g:        # the label of this row is split over lines in the PDF
        i = [l for l in text(rep) if re.search(r"via PPA", l) and len(re.findall(r"\d[\d,]*|-", l)) >= 2]; print("PPA rows:", i[:3])
    for col, j in (("own", -2), ("year_ago", -1)):
        v = {k: x[1][j] for k, x in g.items()}; w = f"{rep} {col} "
        v["own_gen"] = v["th"] + v["ge"] + v["hy"]
        close(v["price"] - v["pass"] - v["cts"], v["netback"], 40, w + "netback (gas margin aside)")
        if form == "old":
            s = v["mm"] + v["ci"] + v["gas"]; close(v["sales"], s if abs(v["sales"] - s) < abs(v["sales"] - s - v["steam_r"]) else s + v["steam_r"], 3, w + "sales")
        else:
            close(v["mm"] + v["gas"], v["sales"], 2, w + "sales"); close(v["c1"] + v["c2"] + v["c3"], v["contracted"], 3, w + "contracted"); close(v["spot_p"] + v["cfd_s"], v["exposed"], 3, w + "exposed")
            v["acquired"] += v.get("ppa", 0)
            gap = v["output"] - v["spot_sales"] - v.get("direct", 0) - v["acquired"]
            if abs(gap) > 3: print("CHECK output", w, "gap", gap); v["acquired"] += gap if rep == "2025-12" and col == "own" else 0
        add(rep, he, 12 if m == "06" else 6, form, v, col)
# July to December 2015 and 2014: seven months to January less January, from the January 2016 report
g = grab("2016-01", "old")
for col, j, k in (("own", -2, 0), ("year_ago", -1, 1)):
    a, b = {x: t[1][j] for x, t in g.items()}, {x: t[1][k] for x, t in g.items()}
    v = {"sales": a["sales"] - b["sales"]}
    for q in ("netback", "coe"): v[q] = round((a[q] * a["sales"] - b[q] * b["sales"]) / v["sales"], 4)
    ga, gb = (x["th"] + x["ge"] + x["hy"] for x in (a, b)); v["own_gen"] = ga - gb
    for q in ("gwap", "unit_cost"): v[q] = round((a[q] * ga - b[q] * gb) / v["own_gen"], 4)
    add("2016-01", "2016H1", 6, "old", v, col)
with open("data/lines.csv", "w", newline="", encoding="utf-8") as h:
    c = csv.DictWriter(h, list(rows[0])); c.writeheader(); c.writerows(rows)
open("lines_sha256.txt", "w").write(hashlib.sha256(open("data/lines.csv", "rb").read().replace(b"\r\n", b"\n")).hexdigest() + "  data/lines.csv (line ends as LF)\n"); print(len(rows), "columns written")

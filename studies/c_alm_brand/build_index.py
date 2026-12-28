"""Downloads DMI's daily municipality values (one request a year and measure) and Eurostat population, writes index.csv.
Rules in frozen_choices.json. Data: Danish Meteorological Institute, CC BY 4.0; Eurostat."""
import csv, json, sys, datetime as dt, collections, gzip
import numpy as np
import net
D = net.DATA
API = "https://opendataapi.dmi.dk/v2/climateData/collections/municipalityValue/items?parameterId={}&timeResolution=day&datetime={}-12-31T12:00:00Z/{}-12-31T12:00:00Z&limit=300000"
POP = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/demo_r_pjangrp3?format=JSON&lang=EN&sex=T&age=TOTAL&unit=NR&time=2015&" + "&".join(f"geo=DK0{x}" for x in ("11", "12", "13", "14", "21", "22", "31", "32", "41", "42", "50"))
# provinces (NUTS3) and the official numbers of their municipalities
PROV = {"DK011": "101 147 155 185", "DK012": "151 153 157 159 161 163 165 167 169 173 175 183 187", "DK013": "190 201 210 217 219 223 230 240 250 260 270",
        "DK014": "400", "DK021": "253 259 265 269 350", "DK022": "306 316 320 326 329 330 336 340 360 370 376 390", "DK031": "410 420 430 440 450 461 479 480 482 492",
        "DK032": "510 530 540 550 561 563 573 575 580 607 621 630", "DK041": "657 661 665 671 756 760 779 791", "DK042": "615 706 707 710 727 730 740 741 746 751 766",
        "DK050": "773 787 810 813 820 825 840 846 849 851 860"}
YEARS, PAR = range(2011, 2027), {"g": "max_wind_speed_3sec", "r": "max_precip_30m"}


def compact(par, y):
    """date, municipality, value of one year, kept as a small table; the raw answer is not kept"""
    dest = D / "daily" / f"{par}_{y}.csv"
    if not dest.exists():
        s, h, b = net.fetch(API.format(par, y - 1, y))
        if s != 200: sys.exit(f"stopped: {par} {y} answered {s}")
        fs = json.loads(b)["features"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        with open(dest, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["date", "muni", "name", "value", "qc", "calculated"])
            for x in fs:
                p = x["properties"]; w.writerow([p["from"][:10], p["municipalityId"], p["municipalityName"], p["value"], p["qcStatus"], p["calculatedAt"][:10]])
        print(par, y, len(fs), flush=True)
    return list(csv.DictReader(open(dest, encoding="utf-8")))


def weights():
    s, h, b = net.fetch(POP, D / "pop.json")
    if s != 200: print("Eurostat answered", s, ": equal weights"); return {m: 1 / 98 for v in PROV.values() for m in v.split()}
    j = json.loads(b); ix = j["dimension"]["geo"]["category"]["index"]; tot = {g: j["value"][str(i)] for g, i in ix.items()}
    assert set(tot) == set(PROV); T = sum(tot.values())
    return {m: tot[g] / T / len(v.split()) for g, v in PROV.items() for m in v.split()}


if __name__ == "__main__":
    W = weights(); assert len(W) == 98 and abs(sum(W.values()) - 1) < 1e-9
    V = {k: collections.defaultdict(dict) for k in PAR}
    for k, par in PAR.items():
        for y in YEARS:
            for r in compact(par, y):
                if r["muni"].lstrip("0") in W and r["value"] != "": V[k][r["date"]][r["muni"].lstrip("0")] = float(r["value"])
    v98 = {m: np.percentile([V["g"][d][m] for d in V["g"] if d < "2016" and m in V["g"][d]], 98) for m in W}
    fn = {"S": ("g", lambda x, m: max(0, x - 24.5)), "C": ("g", lambda x, m: max(0, x / v98[m] - 1) ** 3), "R": ("r", lambda x, m: max(0, x - 10))}
    with open(net.HERE / "index.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["period", "days_share", "S", "R", "C", "biggest_storm_day"])
        for y in YEARS:
            for q in (1, 2, 3, 4):
                a = dt.date(y, 3 * q - 2, 1); e = dt.date(y + (q == 4), 3 * q % 12 + 1, 1)
                ds = [(a + dt.timedelta(i)).isoformat() for i in range((e - a).days)]
                day = {k: {} for k in fn}; ok = {k: sum(bool(V[k].get(d)) for d in ds) / len(ds) for k in PAR}
                for k, (s, g) in fn.items():
                    for d in ds:
                        z = V[s].get(d)
                        if z: day[k][d] = sum(W[m] * g(x, m) for m, x in z.items()) / sum(W[m] for m in z)
                T = {k: sum(day[k].values()) for k in fn}
                big = max(day["S"], key=day["S"].get) if T["S"] > 0 else ""
                w.writerow([f"{y}Q{q}", round(min(ok.values()), 3), round(T["S"], 4), round(T["R"], 4), round(T["C"] * 1000, 4), big])

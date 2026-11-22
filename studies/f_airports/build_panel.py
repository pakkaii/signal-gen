"""Builds the monthly panel for the airports deep test.

Run:  .venv/Scripts/python -I studies/f_airports/build_panel.py

Reads   data/eurocontrol/airport_traffic_<year>.csv   daily IFR arrivals + departures per airport (the signal)
        data/eurostat/avia_paoa_PAS_CRD.json          monthly passengers per airport (reported history)
        data/fraport/*                                 Frankfurt's own monthly files (reported history, own source)
        data/athens/*.pdf                              Athens' own monthly tables for 2025 and 2026
        release_dates.csv, own_figures_check.csv       hand-collected, one source per row
Writes  flights_daily.csv   operator, date, flights
        panel.csv           operator, month, passengers, source, full-month flights, release date
        airports_map.csv    the airports summed for each operator (names from OurAirports)
        eurostat_check.csv  Eurostat against the operators' own figures
"""
import io
import json
import pathlib
import re
import sys
import zipfile

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(0, str(HERE.parent / "f_korea_exporters"))
import pdftext  # noqa: E402

# operator -> airports (ICAO codes). Aena's Spanish list is built below from the two sources.
OPS = {"athens": ["LGAV"], "fraport": ["EDDF"], "vienna": ["LOWW"], "zurich": ["LSZH"], "copenhagen": ["EKCH"], "adp": ["LFPG", "LFPO"]}
ESTAT_CC = {"LG": "EL", "ED": "DE", "LO": "AT", "LS": "CH", "EK": "DK", "LF": "FR", "LE": "ES", "GC": "ES", "GE": "ES"}
LAG = {"athens": 6, "aena": 12, "fraport": 13, "vienna": 15, "zurich": 10, "copenhagen": 4, "adp": 16}  # typical days after month end
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def eurostat():
    r = json.load(open(DATA / "eurostat" / "avia_paoa_PAS_CRD.json", encoding="utf-8"))
    a, t = r["dimension"]["rep_airp"]["category"]["index"], r["dimension"]["time"]["category"]["index"]
    nt, ia, it = len(t), {v: k for k, v in a.items()}, {v: k for k, v in t.items()}
    p = pd.DataFrame([(ia[int(k) // nt], it[int(k) % nt], v) for k, v in r["value"].items()], columns=["airport", "month", "pax"])
    w = p.pivot(index="month", columns="airport", values="pax")
    return w


def eurocontrol():
    fr = [pd.read_csv(f, usecols=["FLT_DATE", "APT_ICAO", "FLT_TOT_1"]) for f in sorted((DATA / "eurocontrol").glob("airport_traffic_*.csv"))]
    d = pd.concat(fr)
    d["date"] = pd.to_datetime(d.FLT_DATE.str[:10])
    return d.pivot_table(index="date", columns="APT_ICAO", values="FLT_TOT_1", aggfunc="sum")


def fraport_own():
    """Frankfurt passengers and movements by month from Fraport's own yearly files (each has the year and the year before)."""
    out = {}

    def num(v):
        try:
            return float(str(v).replace(",", ""))
        except ValueError:
            return np.nan

    def read(buf, year):
        for sh, s in pd.read_excel(buf, sheet_name=None, header=None).items():
            if "cum" in sh.lower():
                continue
            hdr = next(i for i in range(len(s)) if set(str(x).strip() for x in s.iloc[i].values) & set(MONTHS))
            cols = {str(v).strip(): j for j, v in enumerate(s.iloc[hdr].values)}
            for labels, key in ((("Passengers",), "pax"), (("Movements", "ATMs"), "mov")):
                i = next(i for i in range(len(s)) if str(s.iat[i, 0]).strip().startswith(labels))
                for k in (i, i + 1):
                    y = int(num(s.iat[k, 1]))
                    for mi, m in enumerate(MONTHS):
                        v = num(s.iat[k, cols[m]]) if m in cols else np.nan
                        if pd.notna(v) and (y == year or (y, mi + 1, key) not in out):
                            out[(y, mi + 1, key)] = v

    z = zipfile.ZipFile(DATA / "fraport" / "archive_2017_2025.zip")
    for n in sorted(z.namelist()):
        m = re.search(r"Frankfurt Airport/basic_values_[Dd]ecember_(\d{4})", n)
        if m:
            read(io.BytesIO(z.read(n)), int(m.group(1)))
    read(DATA / "fraport" / "fra_monthly_2026.xlsx", 2026)
    rows = sorted({(y, m) for y, m, _ in out})
    return pd.DataFrame({"pax": [out.get((y, m, "pax")) for y, m in rows], "mov": [out.get((y, m, "mov")) for y, m in rows]},
                        index=[f"{y}-{m:02d}" for y, m in rows])


def athens_own():
    """Athens total passengers by month from the latest monthly PDF (2026 and 2025 columns)."""
    f = sorted((DATA / "athens").glob("passenger-traffic-2026-*.pdf"))[-1]
    cells = [c.strip() for c in " | ".join(pdftext.extract(str(f))).split("|")]
    out = {}
    for i, c in enumerate(cells):
        if c in MONTHS:
            nums = [x for x in cells[i + 1:i + 10]]
            if len(nums) == 9 and re.fullmatch(r"[\d,]+", nums[6]) and re.fullmatch(r"[\d,]+", nums[7]):
                mi = MONTHS.index(c) + 1
                out[f"2026-{mi:02d}"] = float(nums[6].replace(",", ""))
                out[f"2025-{mi:02d}"] = float(nums[7].replace(",", ""))
    return pd.Series(out).sort_index(), f.name


def main():
    es, ec = eurostat(), eurocontrol()
    ecm = ec.resample("ME").sum(min_count=1)
    ecm.index = ecm.index.strftime("%Y-%m")
    ec_days = ec.notna().resample("ME").sum()
    ec_days.index = ec_days.index.strftime("%Y-%m")
    last_ec = ecm.index.max()

    # Aena's Spanish network: airports with passengers in Eurostat every month and flights in Eurocontrol every day, 2016 on
    es_cols = [c for c in es.columns if c.startswith("ES_") and c != "ES_OTH"]
    es_last = es[es_cols].dropna(how="all").index.max()
    span = [m for m in es.index if "2016-01" <= m <= es_last]
    full_month = (ec_days.T / pd.to_datetime(ec_days.index).days_in_month.values).T
    # the spring 2020 shutdown left empty months and days at many airports: inside March 2020 to June 2021 a gap counts as zero
    calm = [m for m in span if not "2020-03" <= m <= "2021-06"]
    calm_ec = [m for m in ecm.index if not "2020-03" <= m <= "2021-06"]
    aena = [c[3:] for c in es_cols if (es.loc[calm, c] > 0).all() and c[3:] in ec.columns
            and (full_month.loc[calm_ec, c[3:]] >= 0.9).all()]
    dropped = [c[3:] for c in es_cols if c[3:] not in aena and es.loc[span, c].notna().any()]
    share = es.loc["2025-01":"2025-12", ["ES_" + a for a in aena]].sum().sum() / es.loc["2025-01":"2025-12", es_cols].sum().sum()
    print(f"Aena: {len(aena)} Spanish airports in both sources for every month; they carry {share:.1%} of Eurostat's Spanish passengers in 2025; dropped: {dropped}")
    ops = {"aena": aena, **OPS}

    oa = pd.read_csv(DATA / "ourairports" / "airports.csv", usecols=["ident", "name", "iso_country", "municipality", "iata_code"]).set_index("ident")
    pd.DataFrame([{"operator": o, "icao": a, "iata": oa.iata_code.get(a), "name": oa.name.get(a), "country": oa.iso_country.get(a),
                   "eurostat_code": f"{ESTAT_CC[a[:2]]}_{a}"} for o, L in ops.items() for a in L]).to_csv(HERE / "airports_map.csv", index=False)

    fra, (ath, ath_file) = fraport_own(), athens_own()
    rel = pd.read_csv(HERE / "release_dates.csv")
    rel = {(r.operator, r.month): pd.Timestamp(r.release_date) for r in rel.itertuples()}
    ecr = pd.read_csv(HERE / "eurocontrol_release_dates.csv", parse_dates=["release_date"])
    ec_pub = {(d - pd.offsets.MonthEnd(1)).strftime("%Y-%m"): d for d in ecr.release_date}   # each release adds the month before

    daily, rows, checks = [], [], []
    for o, L in ops.items():
        fl_d = ec[L].sum(axis=1, min_count=1) if o == "aena" else ec[L].sum(axis=1, min_count=len(L))
        daily.append(pd.DataFrame({"operator": o, "date": fl_d.index, "flights": fl_d.values}).dropna())
        mc = 1 if o == "aena" else len(L)
        fl_m = ecm[L].sum(axis=1, min_count=mc)
        e = es[[f"{ESTAT_CC[a[:2]]}_{a}" for a in L]].sum(axis=1, min_count=mc).dropna()
        e = e[e > 0]
        if o == "fraport":
            pax, src = fra.pax.dropna(), pd.Series("own monthly file", index=fra.index)
            j = pd.concat([pax, e], axis=1, keys=["own", "eurostat"]).dropna()
            checks.append((o, "Fraport's own files, all months", len(j), j))
            jm = pd.concat([fra.mov, fl_m], axis=1, keys=["own", "eurocontrol"]).dropna()
            dm = (jm.eurocontrol / jm.own - 1) * 100
            print(f"Frankfurt flights: Eurocontrol against Fraport's own movements, {len(jm)} months: median {dm.median():+.2f}%, "
                  f"largest gap {dm.abs().max():.2f}%; growth correlation {jm.eurocontrol.pct_change(12).corr(jm.own.pct_change(12)):.4f}")
        else:
            pax, src = e.copy(), pd.Series("Eurostat avia_paoa", index=e.index)
        own_growth = pd.Series(dtype=float)
        if o == "athens":
            j = pd.concat([ath, e], axis=1, keys=["own", "eurostat"]).dropna()
            checks.append((o, f"Athens' own table in {ath_file}", len(j), j))
            # Eurostat's newest months run low (January and February 2026 are 1.9% and 2.5% under Athens' own table, against
            # about 0.7% in 2025), so every month in the own table is taken from it, levelled to Eurostat by the 2025 gap
            f = float((j.eurostat / j.own)[j.index < "2026-01"].median())
            pax = pd.concat([pax[~pax.index.isin(ath.index)], (ath * f).round()]).sort_index()
            src = pd.concat([src[~src.index.isin(ath.index)], pd.Series(f"own monthly table, levelled to Eurostat x{f:.4f}", index=ath.index)]).sort_index()
            own_growth = pd.Series({m: ath[m] / ath[f"{int(m[:4]) - 1}{m[4:]}"] - 1 for m in ath.index if f"{int(m[:4]) - 1}{m[4:]}" in ath.index}) * 100
        ck = pd.read_csv(HERE / "own_figures_check.csv")
        ck = ck[ck.operator == o].set_index("month").own_passengers
        if len(ck):
            j = pd.concat([ck, e], axis=1, keys=["own", "eurostat"]).dropna()
            checks.append((o, "own releases, hand-collected", len(j), j))
        for m in pax.index:
            if m < "2015-01":
                continue
            end = pd.Timestamp(m + "-01") + pd.offsets.MonthEnd(0)
            rd = rel.get((o, m))
            rows.append({"operator": o, "month": m, "period_end": end.date(), "passengers": pax[m], "passengers_source": src[m],
                         "own_growth_pct": own_growth.get(m, np.nan), "flights_full_month": fl_m.get(m, np.nan),
                         "release_date": (rd or end + pd.Timedelta(days=LAG[o])).date(), "release_estimated": rd is None,
                         "eurocontrol_file_public": (ec_pub.get(m) or end + pd.Timedelta(days=16)).date(),
                         "eurocontrol_date_estimated": m not in ec_pub})
    pd.concat(daily).to_csv(HERE / "flights_daily.csv", index=False)
    P = pd.DataFrame(rows)
    P.to_csv(HERE / "panel.csv", index=False)
    print(P.groupby("operator").agg(first=("month", "min"), last=("month", "max"), months=("month", "size"),
                                    verified_release_dates=("release_estimated", lambda s: int((~s).sum()))).to_string())

    out = []
    for o, what, n, j in checks:
        d = (j.eurostat / j.own - 1) * 100
        g = pd.concat([j.own.pct_change(12), j.eurostat.pct_change(12)], axis=1).dropna() * 100 if n > 24 else None
        out.append({"operator": o, "compared_with": what, "months": n, "median_gap_pct": round(d.median(), 2), "largest_gap_pct": round(d.abs().max(), 2),
                    "months_within_1pct": int((d.abs() <= 1).sum()),
                    "growth_gap_median_pts": round(float((g.iloc[:, 1] - g.iloc[:, 0]).abs().median()), 2) if g is not None else np.nan,
                    "growth_gap_largest_pts_outside_2020_23": round(float((g.iloc[:, 1] - g.iloc[:, 0])[~g.index.str[:4].isin(["2020", "2021", "2022", "2023"])].abs().max()), 2) if g is not None else np.nan})
    C = pd.DataFrame(out)
    C.to_csv(HERE / "eurostat_check.csv", index=False)
    print("\nEurostat against the operators' own figures (gap = Eurostat / own - 1):")
    print(C.to_string(index=False))


if __name__ == "__main__":
    main()

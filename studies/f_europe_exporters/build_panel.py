"""Builds panel.csv (one row per company and quarter: the reported figure) and customs_sub.csv (the customs
series by month or week, with the date each reading became public).

Run:  .venv/Scripts/python -I studies/f_europe_exporters/build_panel.py

Publication rules (assumed from what was observed on 22 Nov 2026, not recorded history):
  Eurostat Comext    month M is public on the 16th of month M+2 (September 2026 was stamped 13 Nov 2026)
  Statistics Norway  week W (Monday to Sunday) is public on the Wednesday after it ends (week 46 on 18 Nov 2026)
All customs figures are today's revised values, not first prints.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
NAMES = {"asml": "ASML (net system sales, EUR m)", "mowi": "Mowi (harvest volume, tonnes)", "novo": "Novo Nordisk (US sales, DKK m)",
         "ferrari": "Ferrari (shipments, units)", "remy": "Remy Cointreau (Cognac sales, EUR m)"}
ASML_MAIN = ["TW", "KR", "CN", "US", "JP"]
FERRARI_MIN_VALUE_PER_CAR = 150000      # euros; hybrids cheaper than this per car in a destination-month are not counted


def comext(name, prod, ind="VALUE_IN_EUROS"):
    p = DATA / "comext" / f"{name}_{prod}_{ind}.csv"
    d = pd.read_csv(p, keep_default_na=False)[["partner", "TIME_PERIOD", "OBS_VALUE"]]
    d.columns = ["partner", "month", "v"]
    d["v"] = pd.to_numeric(d.v, errors="coerce").fillna(0.0)
    return d


def monthly(d, partners=None, world=True):
    if partners is not None:
        d = d[d.partner.isin(partners)]
    elif world:
        d = d[d.partner.str.len() == 2]          # every single country (the WORLD row is missing for the newest month)
    return d.groupby("month").v.sum()


def comext_public(month):
    p = pd.Period(month, "M") + 2
    return pd.Timestamp(p.year, p.month, 16)


def sub_rows(company, series, s):
    out = []
    for month, v in s.items():
        per = pd.Period(month, "M")
        out.append({"company": company, "series": series, "sub": month, "quarter_end": per.asfreq("Q").end_time.normalize(), "value": v,
                    "public_date": comext_public(month)})
    return out


def main():
    rows = []
    # ASML: Dutch exports of chip-making machines
    a = comext("asml", "848620")
    rows += sub_rows("asml", "main", monthly(a))
    rows += sub_rows("asml", "dest", monthly(a, ASML_MAIN))
    rows += sub_rows("asml", "top", monthly(a, ["TW", "KR"]))
    # Novo: the insulin and hormone lines are confidential, so only all Danish pharmaceuticals can be seen
    n = comext("novo", "30")
    rows += sub_rows("novo", "main", monthly(n, ["US", "QZ"]))       # the US plus "country confidential"
    rows += sub_rows("novo", "dest", monthly(n, ["US"]))
    rows += sub_rows("novo", "top", monthly(n))
    # Ferrari: new petrol cars over 3,000 cc, plus new hybrids worth at least EUR 150,000 a car in that destination and month
    fu, fv = comext("ferrari", "87032410", "SUPPLEMENTARY_QUANTITY"), comext("ferrari", "87032410")
    hyb = []
    for code in ("87036010", "87034010"):
        u, v = comext("ferrari", code, "SUPPLEMENTARY_QUANTITY"), comext("ferrari", code)
        m = u.merge(v, on=["partner", "month"], suffixes=("_u", "_v"))
        m = m[(m.partner.str.len() == 2) & (m.v_u > 0)]
        hyb.append(m[m.v_v / m.v_u >= FERRARI_MIN_VALUE_PER_CAR])
    hyb = pd.concat(hyb)
    petrol_u = monthly(fu)
    units = petrol_u.add(hyb.groupby("month").v_u.sum(), fill_value=0)
    value = monthly(fv).add(hyb.groupby("month").v_v.sum(), fill_value=0)
    rows += sub_rows("ferrari", "main", units)
    rows += sub_rows("ferrari", "dest", petrol_u)                      # petrol only (no hybrids)
    rows += sub_rows("ferrari", "price", value)                        # value in euros instead of units
    us = monthly(fu, ["US"]).add(hyb[hyb.partner == "US"].groupby("month").v_u.sum(), fill_value=0)
    rows += sub_rows("ferrari", "top", us)
    # Remy Cointreau: French cognac exports (bottles and bulk)
    try:
        rv = pd.concat([comext("remy", c) for c in ("22082012", "22082062")])
        rq = pd.concat([comext("remy", c, "SUPPLEMENTARY_QUANTITY") for c in ("22082012", "22082062")])
        rows += sub_rows("remy", "main", monthly(rv))
        rows += sub_rows("remy", "dest", monthly(rv, ["US", "CN", "SG", "HK"]))
        rows += sub_rows("remy", "price", monthly(rq))                 # litres of pure alcohol instead of value
        rows += sub_rows("remy", "top", monthly(rv, ["US"]))
    except FileNotFoundError:
        pass
    # Mowi: Norwegian weekly salmon exports (fresh and frozen), tonnes
    j = json.loads((DATA / "ssb_03024.json").read_bytes())
    dims = j["id"]
    size = j["size"]
    idx = {d: list(j["dimension"][d]["category"]["index"]) for d in dims}
    arr = np.array([np.nan if x is None else x for x in j["value"]], dtype=float).reshape(size)
    ax = {d: i for i, d in enumerate(dims)}
    arr = np.moveaxis(arr, [ax["VareGrupper2"], ax["ContentsCode"], ax["Tid"]], [0, 1, 2])
    gi, ci = idx["VareGrupper2"], idx["ContentsCode"]
    for k, wk in enumerate(idx["Tid"]):
        y, w = int(wk[:4]), int(wk[5:])
        try:
            thu = pd.Timestamp.fromisocalendar(y, w, 4)
        except ValueError:
            continue
        sun = thu + pd.Timedelta(days=3)
        fresh, frozen = arr[gi.index("01"), ci.index("Vekt"), k], arr[gi.index("02"), ci.index("Vekt"), k]
        price = arr[gi.index("01"), ci.index("Kilopris"), k]
        if np.isnan(fresh) or y < 2010:
            continue
        base = {"company": "mowi", "sub": wk, "quarter_end": thu.to_period("Q").end_time.normalize(), "public_date": sun + pd.Timedelta(days=3)}
        rows.append({**base, "series": "main", "value": fresh + (0 if np.isnan(frozen) else frozen)})
        rows.append({**base, "series": "dest", "value": fresh})          # fresh only
        rows.append({**base, "series": "price", "value": price})         # NOK per kg, fresh (averaged, not summed)
    sub = pd.DataFrame(rows)
    # values in millions, in the company's reporting currency (Danish kroner for Novo, at the ECB's monthly average rate)
    dkk = pd.read_csv(DATA / "ecb_DKK.csv").set_index("TIME_PERIOD").OBS_VALUE
    in_value = (sub.company.isin(["asml", "novo"])) | ((sub.company == "ferrari") & (sub.series == "price")) | ((sub.company == "remy") & (sub.series != "price"))
    sub.loc[in_value, "value"] = sub.loc[in_value, "value"] / 1e6
    is_novo = sub.company == "novo"
    sub.loc[is_novo, "value"] = sub.loc[is_novo, "value"] * sub.loc[is_novo, "sub"].map(dkk).ffill()
    sub = sub[sub.quarter_end >= "2011-01-01"]
    sub.to_csv(HERE / "customs_sub.csv", index=False, date_format="%Y-%m-%d")

    # ---------------------------------------------------------------- the reported figures
    scope = pd.read_csv(HERE / "scope_changes.csv") if (HERE / "scope_changes.csv").exists() else pd.DataFrame(columns=["company", "period_end", "action", "reason"])
    P = []
    for co in NAMES:
        f = HERE / f"{co}_reported.csv"
        if not f.exists():
            print(co, ": no reported file; left out")
            continue
        r = pd.read_csv(f)
        if "reported_value" in r.columns:        # files typed from Quartr pages (Mowi, Remy): same data, newer column names
            r = r.rename(columns={"reported_value": "value"})
            if "yearago_same_filing" not in r.columns:
                r["yearago_same_filing"] = np.nan
        r["company"] = co
        r["yearago_first_print"] = r.value.shift(4).where(pd.to_datetime(r.period_end).diff(4).dt.days.between(360, 370))
        ya = r.yearago_same_filing.fillna(r.yearago_first_print)       # the year-ago figure as restated in the same release
        r["growth"] = (r.value / ya - 1) * 100
        P.append(r)
    P = pd.concat(P)
    P = P.merge(scope[["company", "period_end", "action"]].rename(columns={"action": "scope"}), on=["company", "period_end"], how="left")
    P["scope"] = P.scope.fillna("")
    P[["company", "period_end", "value", "yearago_same_filing", "growth", "release_date", "scope", "source_url", "note"]].to_csv(HERE / "panel.csv", index=False)
    print(P.groupby("company").agg(quarters=("value", "size"), first=("period_end", "min"), last=("period_end", "max"),
                                   median_days_to_release=("release_date", lambda s: (pd.to_datetime(s) - pd.to_datetime(P.loc[s.index, "period_end"])).dt.days.median())).to_string())
    print(sub.groupby(["company", "series"]).agg(n=("value", "size"), first=("sub", "min"), last=("sub", "max")).to_string())


if __name__ == "__main__":
    main()

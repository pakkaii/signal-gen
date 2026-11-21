"""Quarterly signals for the Vale test, built from data/ (imported by analyse.py).

Comex Stat rows are monthly exports by state of origin of the product ("UF do produto"),
customs unit of dispatch (URF, i.e. the port) and NCM code. Groups:
  fines   = NCM 2601.11.00 (iron ore, not agglomerated: fines, lump, pellet feed)
  pellets = NCM 2601.12.xx (agglomerated: pellets, briquettes)
  Vale-dominated route ("vale"):
    Para via Sao Luis (Vale's Northern System, Carajas -> Ponta da Madeira)
    Maranhao via Sao Luis (Vale's Sao Luis pellet plant)
    Espirito Santo via Vitoria (pellets from Vale's Tubarao plants; also Samarco's Ubu, 2013-15, 2021 on)
    Minas Gerais via Vitoria (Vale's Southeastern System -> Tubarao)
  Shared route ("itaguai"): Minas Gerais and Rio de Janeiro via Itaguai (Vale's Guaiba Island and
    CPBS terminals, but also CSN's TECAR and Porto Sudeste)
  National ("brazil"): all states and ports, NCM 2601.11 and 2601.12.
"""
import glob
import json
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")


def comex_monthly():
    rows = []
    for p in sorted(glob.glob(os.path.join(DATA, "comex_2601_*.json"))):
        rows += json.load(open(p, encoding="utf-8"))["data"]["list"]
    d = pd.DataFrame(rows)
    d["mt"] = d.metricKG.astype(float) / 1e9
    d["y"] = d.year.astype(int)
    d["m"] = d.monthNumber.astype(int)
    d = d[d.coNcm.str[:6].isin(["260111", "260112"])].copy()
    d["prod"] = d.coNcm.str[:6].map({"260111": "fines", "260112": "pellets"})
    st = d.state.str
    # state names arrive with a replacement character for accented letters; match on prefixes
    d["st"] = "other"
    d.loc[d.state.str.match(r"^Par.$"), "st"] = "PA"
    d.loc[st.startswith("Maranh"), "st"] = "MA"
    d.loc[st.startswith("Esp") & st.endswith("Santo"), "st"] = "ES"
    d.loc[st.startswith("Minas"), "st"] = "MG"
    d.loc[st.startswith("Rio de Janeiro"), "st"] = "RJ"
    u = d.urf.str.upper()
    d["port"] = "other"
    d.loc[u.str.contains("LUIS|LU.S"), "port"] = "SaoLuis"
    d.loc[u.str.contains("VITORIA"), "port"] = "Vitoria"
    d.loc[u.str.contains("ITAGUAI"), "port"] = "Itaguai"
    d.loc[u.str.contains("CAMPOS|MACAE"), "port"] = "Acu"
    vale = (((d.st.isin(["PA", "MA"])) & (d.port == "SaoLuis")) |
            ((d.st.isin(["ES", "MG"])) & (d.port == "Vitoria")))
    d["route"] = "other"
    d.loc[vale, "route"] = "vale"
    d.loc[d.st.isin(["MG", "RJ"]) & (d.port == "Itaguai"), "route"] = "itaguai"
    return d


def quarterly(d):
    d = d.copy()
    d["q"] = pd.PeriodIndex(pd.to_datetime(dict(year=d.y, month=d.m, day=1)), freq="Q")
    months = d.groupby("q").m.nunique()
    out = {}
    for prod in ["fines", "pellets", "all"]:
        x = d if prod == "all" else d[d["prod"] == prod]
        out[f"brazil_{prod}"] = x.groupby("q").mt.sum()
        for r in ["vale", "itaguai"]:
            out[f"{r}_{prod}"] = x[x.route == r].groupby("q").mt.sum()
        out[f"PA_{prod}"] = x[(x.st == "PA") & (x.port == "SaoLuis")].groupby("q").mt.sum()
    q = pd.DataFrame(out).fillna(0.0)
    q["vale_itaguai_all"] = q.vale_all + q.itaguai_all
    q["vale_itaguai_fines"] = q.vale_fines + q.itaguai_fines
    q = q[months.reindex(q.index) == 3]
    # one-month-earlier window (December-February for Q1, and so on): ore sold CFR is often
    # booked on arrival in Asia, about 40-50 days after it leaves Brazil
    s = d.copy()
    s["q"] = pd.PeriodIndex(pd.to_datetime(dict(year=s.y, month=s.m, day=1))
                            + pd.offsets.MonthBegin(1), freq="Q")
    n = s.groupby("q").m.nunique()
    lag = pd.DataFrame({"vale_all_lag": s[s.route == "vale"].groupby("q").mt.sum(),
                        "brazil_all_lag": s.groupby("q").mt.sum()})
    lag = lag[n.reindex(lag.index) == 3]
    return q.join(lag, how="left")


def portwatch_quarterly():
    out = {}
    for name in ["tubarao", "itaqui", "guaiba", "itaguai"]:
        p = os.path.join(DATA, f"portwatch_{name}.json")
        if not os.path.exists(p):
            continue
        f = pd.DataFrame([x["attributes"] for x in json.load(open(p))])
        f["date"] = pd.to_datetime(f.date, unit="ms")
        f["q"] = f.date.dt.to_period("Q")
        g = f.groupby("q")
        full = g.date.max() >= g.date.max().index.to_timestamp(how="end").normalize()
        out[f"pw_{name}_t"] = g.export_dry_bulk.sum()[full] / 1e6
        out[f"pw_{name}_calls"] = g.portcalls_dry_bulk.sum()[full]
    q = pd.DataFrame(out)
    q["pw_vale_t"] = q.pw_tubarao_t + q.pw_itaqui_t + q.pw_guaiba_t
    q["pw_vale_calls"] = q.pw_tubarao_calls + q.pw_itaqui_calls + q.pw_guaiba_calls
    return q

"""Shared definitions and loaders for the Brazilian-exporters deep test (used by build_panel.py and features.py).

Everything about WHICH customs rows stand for WHICH company is fixed here, before any forecasting.
"""
import glob
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

NAMES = {"suzano": "Suzano (pulp sales volume)", "klabin": "Klabin (pulp export volume)",
         "minerva": "Minerva Foods (Brazil division sales volume)", "csnmineracao": "CSN Mineração (iron ore export volume)",
         "vale": "Vale (iron ore sales volume)", "sigma": "Sigma Lithium (concentrate sales volume)"}
PRODUCT = {"suzano": "pulp", "klabin": "pulp", "minerva": "beef", "csnmineracao": "iron ore", "vale": "iron ore", "sigma": "lithium"}

# Customs definition per company. "city" rows are exports by municipality of the exporting establishment
# (4-digit heading); weights below 1 are ownership shares.
CITY = {
    # Suzano's mills. Três Lagoas also holds the rival Eldorado mill (kept in the main signal, tested apart in the
    # split); Eunápolis is Veracel, half owned by Suzano, which sells half its pulp.
    "suzano": {"headings": ["4703"],
               "own": {"Ribas do Rio Pardo - MS": 1, "Aracruz - ES": 1, "Imperatriz - MA": 1, "Mucuri - BA": 1,
                       "Jacareí - SP": 1, "Limeira - SP": 1, "Suzano - SP": 1},
               "shared": {"Três Lagoas - MS": 1, "Eunápolis - BA": 0.5}},
    # Klabin's only market-pulp mill (Puma, Ortigueira, Paraná)
    "klabin": {"headings": ["4703"], "own": {"Ortigueira - PR": 1}, "shared": {}},
    # Minerva's Brazilian slaughter plants before the October 2024 purchase of Marfrig plants
    "minerva": {"headings": ["0201", "0202"],
                "own": {"Barretos - SP": 1, "José Bonifácio - SP": 1, "Palmeiras de Goiás - GO": 1, "Janaúba - MG": 1,
                        "Mirassol d'Oeste - MT": 1, "Araguaína - TO": 1, "Rolim de Moura - RO": 1}, "shared": {}},
    # CSN Mineração: mine at Congonhas, port terminal (TECAR) at Itaguaí; Itaguaí also holds other exporters
    "csnmineracao": {"headings": ["2601"], "own": {"Congonhas - MG": 1}, "shared": {"Itaguaí - RJ": 1}},
}
# PortWatch ports per company (the second, ship-tracking view) and the cargo column used
PORTS = {"suzano": (["port1012"], "export"),                       # Portocel: a pulp-only terminal (Suzano and Cenibra)
         "klabin": (["port885"], "export_general_cargo"),          # Paranaguá, break-bulk
         "minerva": (["port1160", "port885", "port505"], "export_container"),   # Santos, Paranaguá, Itajaí reefer boxes (port level only)
         "csnmineracao": (["port2045"], "export_dry_bulk"),        # Itaguaí
         "vale": (["port1328", "port506", "port422"], "export_dry_bulk"),       # Tubarão, Itaqui/Ponta da Madeira, Guaíba Island
         "sigma": ([], "")}
PUBLIC_DAY = 8      # Comex Stat months are public by about the 6th of the next month (API stamp 6 Nov 2026 for October); 8th assumed


def _load(prefix):
    rows = []
    for f in sorted(glob.glob(os.path.join(DATA, prefix + "_20*.json"))):
        rows += json.load(open(f, encoding="utf-8"))["data"]["list"]
    d = pd.DataFrame(rows)
    d["kt"] = d.metricKG.astype(float) / 1e6
    d["fob"] = d.metricFOB.astype(float)
    d["month"] = pd.PeriodIndex(pd.to_datetime(dict(year=d.year.astype(int), month=d.monthNumber.astype(int), day=1)), freq="M")
    return d


def customs_monthly():
    """Long table: company, month, and customs tonnes (kt) / US$ for
    main (own + shared municipalities), own, shared, china (main, to China), national (whole product)."""
    out = []
    for co, spec in CITY.items():
        d = pd.concat([_load("city_" + h) for h in spec["headings"]])
        w_own = d.noMunMinsgUf.map(spec["own"]).fillna(0.0)
        w_sh = d.noMunMinsgUf.map(spec["shared"]).fillna(0.0)
        china = (d.country == "China").astype(float)
        g = pd.DataFrame({"month": d.month, "own": d.kt * w_own, "shared": d.kt * w_sh, "main": d.kt * (w_own + w_sh),
                          "china": d.kt * (w_own + w_sh) * china, "national": d.kt, "main_fob": d.fob * (w_own + w_sh),
                          "national_fob": d.fob}).groupby("month").sum()
        g["company"] = co
        out.append(g.reset_index())
    # Vale: routes only Vale uses (state of origin x port), as in studies/c_vale; fines and pellets
    d = _load("state_2601")
    d = d[d.coNcm.str[:6].isin(["260111", "260112"])]
    st, u = d.state.str, d.urf.str.upper()
    north = (st.match(r"^Par.$") | st.startswith("Maranh")) & u.str.contains("LUIS|LU.S")
    south = ((st.startswith("Esp") & st.endswith("Santo")) | st.startswith("Minas")) & u.str.contains("VITORIA|VIT.RIA")
    g = pd.DataFrame({"month": d.month, "own": d.kt * (north | south), "shared": 0.0, "main": d.kt * (north | south),
                      "china": np.nan, "national": d.kt, "main_fob": d.fob * (north | south), "national_fob": d.fob}).groupby("month").sum(min_count=1)
    g["company"] = "vale"
    out.append(g.reset_index())
    # Sigma: spodumene concentrate (code 2530.90.10) from Minas Gerais
    d = _load("state_25309010")
    mg = d.state.str.startswith("Minas")
    g = pd.DataFrame({"month": d.month, "own": d.kt * mg, "shared": 0.0, "main": d.kt * mg, "china": np.nan, "national": d.kt,
                      "main_fob": d.fob * mg, "national_fob": d.fob}).groupby("month").sum(min_count=1)
    g["company"] = "sigma"
    out.append(g.reset_index())
    m = pd.concat(out, ignore_index=True)
    # every company on a full month grid (a missing month is zero exports)
    grid = pd.MultiIndex.from_product([m.company.unique(), pd.period_range(m.month.min(), m.month.max(), freq="M")], names=["company", "month"])
    m = m.set_index(["company", "month"]).reindex(grid).reset_index()
    for c in ("own", "shared", "main", "national", "main_fob", "national_fob"):
        m[c] = m[c].fillna(0.0)
    m.loc[m.company.isin(["vale", "sigma"]), "china"] = np.nan
    m["china"] = m.china.where(m.company.isin(["vale", "sigma"]), m.china.fillna(0.0))
    m["public"] = (m.month.dt.to_timestamp(how="end").dt.normalize() + pd.Timedelta(days=PUBLIC_DAY))
    last = json.load(open(os.path.join(DATA, "comex_updated.json")))["data"]
    m = m[m.month <= pd.Period(f"{last['year']}-{last['monthNumber']}", freq="M")]
    return m


def portwatch_monthly():
    """company, month, pw (PortWatch estimated export tonnes at the company's ports, kt) from January 2019."""
    out = []
    for co, (ports, col) in PORTS.items():
        tot = None
        for pid in ports:
            feats = json.load(open(os.path.join(DATA, f"portwatch_{pid}.json")))
            d = pd.DataFrame([f["attributes"] for f in feats])
            s = d.groupby(pd.PeriodIndex(pd.to_datetime(d.date), freq="M"))[col].sum() / 1e3
            tot = s if tot is None else tot.add(s, fill_value=0)
        if tot is not None:
            out.append(pd.DataFrame({"company": co, "month": tot.index, "pw": tot.values}))
    return pd.concat(out, ignore_index=True)


def fx_monthly():
    """Banco Central do Brasil series 3698: monthly average reais per US dollar (selling rate)."""
    d = pd.DataFrame(json.load(open(os.path.join(DATA, "bcb_usd_monthly_3698.json"))))
    return pd.Series(d.valor.astype(float).values, index=pd.PeriodIndex(pd.to_datetime(d.data, format="%d/%m/%Y"), freq="M"))

"""Build the panel of reported volumes and the matching customs tonnes.

Run:  .venv/Scripts/python -I studies/f_brazil_exporters/build_panel.py
Reads data/ (see get_data.py) and the two earlier solo tests' reported.csv files (Vale, Sigma Lithium).
Writes reported.csv (one row per company and quarter, with a source), scope_changes.csv (fixed before modelling),
customs_monthly.csv and panel.csv.

Reported figures (thousand tonnes unless said):
  suzano        pulp sales volume, from the quarterly earnings release filed with the SEC (6-K exhibit)
  klabin        pulp export volume (short fibre + long fibre/fluff, "ME" rows), company results spreadsheet
  minerva       Brazil division sales volume, company fundamentals spreadsheet
  minerva_rev   consolidated export-market gross revenue, R$ million (second figure named by the idea; not pooled)
  csnmineracao  iron ore sales to the foreign market, company modelling spreadsheet
  vale, sigma   from studies/c_vale/reported.csv and studies/c_sigma_lithium/reported.csv
"""
import csv
import glob
import json
import os
import re
import warnings

import numpy as np
import pandas as pd

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

warnings.filterwarnings("ignore")
HERE, DATA = C.HERE, C.DATA
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def qend(label):
    """'3T26' or '3Q26' -> '2026-09-30'."""
    m = re.match(r"^\s*([1-4])[TQ](\d\d)\s*$", str(label))
    return f"20{m.group(2)}-{QEND[int(m.group(1))]}" if m else None


def sheet_rows(path, sheet):
    d = pd.read_excel(path, sheet, header=None)
    labels = d.apply(lambda r: " | ".join(v.strip() for v in r.values[:3] if isinstance(v, str)), axis=1)
    return d, labels


def series(d, header_row, value_row):
    out = {}
    for j, lab in enumerate(d.iloc[header_row].values):
        q = qend(lab)
        v = d.iloc[value_row, j]
        if q and isinstance(v, (int, float, np.floating)) and not pd.isna(v) and v != 0:
            out[q] = float(v)
    return out


def catalogue_dates(name, cats_exclude=("xls", "excel", "planilha", "guia")):
    """Release date per quarter: the earliest publication date, 10 to 120 days after the quarter end, of a results
    release, results presentation or quarterly statement in the site's file catalogue (some catalogue dates are
    the quarter end itself or a later re-upload; those are ignored)."""
    out, url = {}, {}
    for x in json.load(open(os.path.join(DATA, f"mz_{name}_catalog.json"), encoding="utf-8")):
        if any(w in x["internal_name"] for w in cats_exclude) or not x.get("file_quarter"):
            continue
        q = f"{x['file_year']}-{QEND[int(x['file_quarter'])]}"
        dt = x["file_published_date"][:10]
        gap = (pd.Timestamp(dt) - pd.Timestamp(q)).days
        if gap < 10 or gap > 120:
            continue
        if q not in out or dt < out[q]:
            out[q], url[q] = dt, x["file_url"]
    return out, url


def latest(pattern):
    return sorted(glob.glob(os.path.join(DATA, pattern)))[-1]


def find_row(labels, rx, start=0):
    for i in range(start, len(labels)):
        if re.search(rx, labels.iloc[i], re.I):
            return i
    raise KeyError(rx)


def suzano():
    rows = {}
    for f in sorted(glob.glob(os.path.join(DATA, "sec_suzano", "*.txt"))):
        txt = open(f, encoding="utf-8").read()
        url, t = txt.split(chr(10), 1)
        date = os.path.basename(f)[:10]
        # the first table row "Pulp <quarter> <a> % <b> %" in a results release is pulp sales volume ('000 t);
        # a and b are the previous quarter and the year-ago quarter, in an order that changes between releases
        m = re.search(r"Pulp\s+(\d,\d{3})\s+(\d,\d{3})\s+-?[\d.]+\s*%\s+(\d,\d{3})\s+-?[\d.]+\s*%", t)
        q = (pd.Timestamp(date) - pd.Timedelta(days=20)).to_period("Q") - 1          # the quarter that ended before the filing
        gap = (pd.Timestamp(date) - q.end_time.normalize()).days
        if not m or "sales volume" not in t.lower() or not 15 <= gap <= 75 or not re.search(r"earnings|results for the", t[:8000], re.I):
            continue
        q = q.end_time.strftime("%Y-%m-%d")
        v, a, b = (float(x.replace(",", "")) for x in m.groups())
        if q not in rows:               # the first filing that carries the quarter
            rows[q] = dict(company="suzano", period_end=q, value=v, a=a, b=b, release_date=date, source_url=url,
                           note="pulp sales volume, thousand t; year-ago from the same release; release date = SEC filing date")
    qs = sorted(rows)
    for q in qs:
        r = rows[q]
        prev = (pd.Period(q[:7], freq="Q") - 1).end_time.strftime("%Y-%m-%d")
        ya = (pd.Period(q[:7], freq="Q") - 4).end_time.strftime("%Y-%m-%d")
        a, b = r.pop("a"), r.pop("b")
        if prev in rows and rows[prev]["value"] in (a, b) and a != b:
            r["year_ago"] = b if rows[prev]["value"] == a else a
        elif ya in rows and rows[ya]["value"] in (a, b):
            r["year_ago"] = rows[ya]["value"]
        else:
            r["year_ago"] = b if q == "2019-03-31" else np.nan     # 1Q19 release: previous quarter first, then 1Q18 (pro forma)
    return list(rows.values())


def klabin():
    p = latest("mz_klabin_2026Q3_*.xlsx")
    d, lab = sheet_rows(p, "1. Vendas")
    h = find_row(lab, r"^Volume de Vendas")
    sc = find_row(lab, r"^Fibra Curta", h)
    lg = find_row(lab, r"^Fibra Longa", h)
    me_s, me_l = find_row(lab, r"^ME$", sc), find_row(lab, r"^ME$", lg)
    a, b = series(d, h, me_s), series(d, h, me_l)
    dates, urls = catalogue_dates("klabin")
    return [dict(company="klabin", period_end=q, value=a[q] + b.get(q, 0.0), release_date=dates.get(q), source_url=urls.get(q, ""),
                 note="pulp export volume = short fibre ME + long fibre/fluff ME, thousand t, from 'Planilha de Resultados 3T26' (latest figures, not first prints)")
            for q in sorted(a)]


def minerva():
    p = latest("mz_minerva_2026Q3_*.xlsx")
    d, lab = sheet_rows(p, "Operational Data")
    h = find_row(lab, r"^Brasil \| Brazil")
    vol = series(d, h, find_row(lab, r"^Volume", h))
    d2, lab2 = sheet_rows(p, "P&L")
    rev = series(d2, find_row(lab2, r"^DRE"), find_row(lab2, r"^Mercado Externo"))
    old = latest("mz_minerva_2018Q4_*.xlsx")
    d3, lab3 = sheet_rows(old, "DRE")
    rev_old = series(d3, find_row(lab3, r"^Demonstra"), find_row(lab3, r"^Mercado Externo"))
    rev = {**rev_old, **rev}
    dates, urls = catalogue_dates("minerva")
    out = [dict(company="minerva", period_end=q, value=vol[q], release_date=dates.get(q), source_url=urls.get(q, ""),
                note="Brazil division sales volume, thousand t (home and export sales), from 'Planilha de Fundamentos 3T26' (latest figures)")
           for q in sorted(vol)]
    out += [dict(company="minerva_rev", period_end=q, value=rev[q], release_date=dates.get(q), source_url=urls.get(q, ""),
                 note="consolidated export-market gross revenue, R$ million; 2015-2018 from 'Planilha de Fundamentos 4T18', later from 3T26")
            for q in sorted(rev)]
    return out


def csn():
    p = latest("mz_csnmineracao_*.xlsx")
    d, lab = sheet_rows(p, "Operacional | Operational")
    h = 1
    v = series(d, h, find_row(lab, r"^Mercado Externo"))
    dates, urls = catalogue_dates("csnmineracao")
    return [dict(company="csnmineracao", period_end=q, value=v[q], release_date=dates.get(q), source_url=urls.get(q, ""),
                 note="iron ore sales volume to the foreign market, thousand t, from the company's modelling spreadsheet (latest figures)")
            for q in sorted(v)]


def earlier(folder, name, scale, what):
    out = []
    for r in csv.DictReader(open(os.path.join(HERE, "..", folder, "reported.csv"), encoding="utf-8")):
        ya = re.search(r"year-ago value in the same release (\d+)", r["note"])
        out.append(dict(company=name, period_end=r["period_end"], value=float(r["reported_value"]) * scale,
                        year_ago=float(ya.group(1)) * scale if ya else np.nan, release_date=r["release_date"], source_url=r["source_url"],
                        note=what + " (copied from studies/" + folder + "/reported.csv)"))
    return out


SCOPE = [  # company, first, last, treatment, what, source
    ("minerva", "2024-12-31", "2025-09-30", "exclude",
     "Minerva bought Marfrig's South American beef plants (deal closed 28 Oct 2024; 11 plants in Brazil). Volume and its year-on-year growth jump for four quarters and the pre-deal plant list no longer covers the division",
     "Minerva releases for 4Q24 and 3Q25"),
    ("minerva_rev", "2024-12-31", "2025-09-30", "exclude", "same purchase of Marfrig plants", "Minerva releases"),
    ("minerva_rev", "2017-09-30", "2018-06-30", "exclude",
     "Minerva bought JBS's plants in Argentina, Paraguay and Uruguay (closed August 2017): consolidated export revenue steps up and customs does not see those countries",
     "Minerva release for 3Q17"),
    ("suzano", "2019-03-31", "2019-03-31", "keep",
     "First quarter after the merger with Fibria (January 2019). The year-ago figure in the release is pro forma for both companies; there is no earlier quarter on the same basis, so the ratio forecast starts in 2Q19", "Suzano 1Q19 release"),
    ("suzano", "2024-09-30", "2025-06-30", "keep",
     "Cerrado mill at Ribas do Rio Pardo started in July 2024 and ramped up over about a year. Kept: the mill's municipality is part of the customs signal, so the signal should see it", "Suzano releases"),
    ("sigma", "2023-09-30", "2024-06-30", "keep", "First year of sales; year-on-year growth exists only from 3Q24", "studies/c_sigma_lithium"),
    ("vale", "2019-03-31", "2019-12-31", "keep", "Brumadinho dam collapse (January 2019) cut output; a real fall in volume, not a change of scope", "studies/c_vale"),
]


def main():
    rep = pd.DataFrame(suzano() + klabin() + minerva() + csn()
                       + earlier("c_vale", "vale", 1.0, "iron ore sales (fines, pellets, run-of-mine), thousand t")
                       + earlier("c_sigma_lithium", "sigma", 0.001, "lithium concentrate sold, thousand t"))
    rep = rep.sort_values(["company", "period_end"]).reset_index(drop=True)
    lag4 = rep.groupby("company").value.shift(4)
    same4 = rep.groupby("company").period_end.shift(4).str[:4].astype(float) == rep.period_end.str[:4].astype(float) - 1
    rep["year_ago_source"] = np.where(rep.year_ago.notna(), "same release", "own series four quarters back")
    rep["year_ago"] = rep.year_ago.fillna(lag4.where(same4))
    rep["growth"] = (rep.value / rep.year_ago - 1) * 100
    rep.to_csv(os.path.join(HERE, "reported.csv"), index=False, quoting=csv.QUOTE_NONNUMERIC)
    sc = pd.DataFrame(SCOPE, columns=["company", "first_period", "last_period", "treatment", "what", "source"])
    sc.to_csv(os.path.join(HERE, "scope_changes.csv"), index=False, quoting=csv.QUOTE_NONNUMERIC)

    cm = C.customs_monthly()
    fx = C.fx_monthly()
    cm["fx"] = cm.month.map(fx)
    cm["main_brl_m"] = cm.main_fob * cm.fx / 1e6
    cm["national_brl_m"] = cm.national_fob * cm.fx / 1e6
    cm.to_csv(os.path.join(HERE, "customs_monthly.csv"), index=False)
    cm["q"] = cm.month.dt.asfreq("Q").dt.end_time.dt.strftime("%Y-%m-%d")
    cq = cm.groupby(["company", "q"]).agg(customs=("main", "sum"), national=("national", "sum"), brl=("main_brl_m", "sum"),
                                          n=("main", "size"), public=("public", "max")).reset_index()
    cq = cq[cq.n == 3]
    rep["ckey"] = rep.company.replace({"minerva_rev": "minerva"})
    p = rep.merge(cq.rename(columns={"company": "ckey", "q": "period_end"}), on=["ckey", "period_end"], how="left")
    p["customs"] = np.where(p.company == "minerva_rev", p.brl, p.customs)       # revenue is matched with customs value in reais
    p = p.sort_values(["company", "period_end"]).reset_index(drop=True)
    p["customs_growth"] = (p.customs / p.groupby("company").customs.shift(4) - 1) * 100
    p["ratio"] = p.value / p.customs.where(p.customs > 0)
    p["dlog_ratio"] = np.log(p.ratio) - np.log(p.groupby("company").ratio.shift(1))
    p["days_to_release"] = (pd.to_datetime(p.release_date) - pd.to_datetime(p.period_end)).dt.days
    p["customs_public"] = p.public.dt.strftime("%Y-%m-%d")
    p["scope"] = ""
    for co, a, b, tr, what, src in SCOPE:
        m = (p.company == co) & (p.period_end >= a) & (p.period_end <= b)
        p.loc[m, "scope"] = tr + ": " + what[:60]
    cols = ["company", "period_end", "value", "year_ago", "growth", "release_date", "days_to_release", "customs", "national", "customs_growth",
            "ratio", "dlog_ratio", "customs_public", "scope", "year_ago_source", "source_url", "note"]
    p[cols].round(4).to_csv(os.path.join(HERE, "panel.csv"), index=False, quoting=csv.QUOTE_NONNUMERIC)
    pd.set_option("display.width", 220)
    print(p.groupby("company").agg(first=("period_end", "min"), last=("period_end", "max"), quarters=("value", "size"),
                                   with_growth=("growth", "count"), no_release_date=("release_date", lambda s: int(s.isna().sum())),
                                   days_to_release=("days_to_release", "median"), ratio_median=("ratio", "median")).to_string())


if __name__ == "__main__":
    main()

"""Port of Tauranga: do PortWatch ship tracking or Stats NZ port trade forecast TEU and tonnes?

Reads reported.csv, data/portwatch_tauranga.json, data/statsnz_tauranga_monthly.csv and
data/statsnz_releases/*.html; prints every result and writes comparison.csv and summary.csv.
Run: .venv/Scripts/python -I studies/c_port_of_tauranga/analyse.py

Periods: half years (H1 = Jul-Dec, released in February; H2 = Jan-Jun = full year minus H1,
released with the full-year result in August) and first quarters (Jul-Sep, released at the
October annual meeting). Every figure and signal is year-on-year growth in %.

Signal forecasts (each tried against each figure):
  fit     figure growth = a + b x signal growth, fitted on earlier periods only (expanding,
          at least 4 earlier periods)
  direct  figure growth = signal growth (no fitting; same as keeping last year's ratio)
  H1+Q1   H1 only: half of the company's own Q1 growth plus half the fitted forecast from the
          Oct-Dec signal (Q1 is already public when H1 is released)
Simple forecasts: S1 "same growth as last half", S0 "same as a year ago" (growth 0),
and for H1 also SQ "same growth as the company's Q1 update".
"""
import csv
import glob
import html
import json
import os
import re
from datetime import date, timedelta

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MIN_TRAIN = 4

# ------------------------------------------------------------------ reported figures
rep = pd.read_csv(os.path.join(HERE, "reported.csv"))
rep["metric"] = rep.note.str.extract(r"metric=(\w+)")[0]
rep["span"] = rep.note.str.extract(r"span=(\w+)")[0]
rep["pe"] = pd.to_datetime(rep.period_end)


def val(metric, span):
    r = rep[(rep.metric == metric) & (rep.span == span)]
    return {d: (v, rel) for d, v, rel in zip(r.pe, r.reported_value, r.release_date)}


fy_t, fy_k, h1_t, h1_k, h1_kg = (val("teu", "FY"), val("kt", "FY"), val("teu", "H1"),
                                 val("kt", "H1"), val("kt_growth", "H1"))
q1_tg, q1_kg = val("teu_growth", "Q1"), val("kt_growth", "Q1")

periods = []  # one row per period: span, start, end, release, teu_g, kt_g, q1 (for H1)
for f in range(2014, 2027):
    h1e, h1pe = pd.Timestamp(f"{f-1}-12-31"), pd.Timestamp(f"{f-2}-12-31")
    fye, fype = pd.Timestamp(f"{f}-06-30"), pd.Timestamp(f"{f-1}-06-30")
    q1e = pd.Timestamp(f"{f-1}-09-30")
    if h1e in h1_t and h1pe in h1_t:
        periods.append(dict(span="H1", fy=f, start=pd.Timestamp(f"{f-1}-07-01"), end=h1e,
                            release=h1_t[h1e][1],
                            teu_g=100 * (h1_t[h1e][0] / h1_t[h1pe][0] - 1),
                            kt_g=h1_kg[h1e][0],
                            q1_teu=q1_tg.get(q1e, (np.nan,))[0], q1_kt=q1_kg.get(q1e, (np.nan,))[0]))
    if all(k in d for d, k in ((fy_t, fye), (fy_t, fype), (h1_t, h1e), (h1_t, h1pe))):
        h2t = fy_t[fye][0] - h1_t[h1e][0]
        h2tp = fy_t[fype][0] - h1_t[h1pe][0]
        h2k = fy_k[fye][0] - h1_k[h1e][0]
        h2kp = fy_k[fype][0] - h1_k[h1pe][0]
        periods.append(dict(span="H2", fy=f, start=pd.Timestamp(f"{f}-01-01"), end=fye,
                            release=fy_t[fye][1], teu_g=100 * (h2t / h2tp - 1),
                            kt_g=100 * (h2k / h2kp - 1), q1_teu=np.nan, q1_kt=np.nan))
P = pd.DataFrame(periods).sort_values("end").reset_index(drop=True)
P["release"] = pd.to_datetime(P.release)
Q = pd.DataFrame([dict(span="Q1", fy=d.year + 1, start=pd.Timestamp(f"{d.year}-07-01"), end=d,
                       release=pd.Timestamp(q1_tg[d][1]), teu_g=q1_tg[d][0], kt_g=q1_kg[d][0])
                  for d in sorted(q1_tg)])

# ------------------------------------------------------------------ signals
pw = pd.DataFrame(json.load(open(os.path.join(DATA, "portwatch_tauranga.json"))))
pw["date"] = pd.to_datetime(pw.date)
pw = pw.set_index("date").sort_index()
pw["t_total"] = pw["import"] + pw["export"]
pw["t_cont"] = pw["import_container"] + pw["export_container"]
pw["t_noncont"] = pw["t_total"] - pw["t_cont"]
PW_LAST = pw.index.max()

sn = pd.read_csv(os.path.join(DATA, "statsnz_tauranga_monthly.csv"))
sn["m"] = pd.to_datetime(sn.month.astype(str), format="%Y%m")
sn = sn.set_index("m")
sn["w_total"] = sn.exp_kg + sn.imp_kg
sn["w_exlogs"] = sn.w_total - sn.exp_log_kg
sn["v_total"] = sn.exp_nzd + sn.imp_nzd

SIGNALS = {  # name: (source, column, description)
    "pw_tonnes": ("pw", "t_total", "PortWatch est. import+export tonnes, all ships"),
    "pw_cont_tonnes": ("pw", "t_cont", "PortWatch est. tonnes, container ships"),
    "pw_calls": ("pw", "portcalls", "PortWatch port calls, all ships"),
    "pw_cont_calls": ("pw", "portcalls_container", "PortWatch port calls, container ships"),
    "snz_weight": ("sn", "w_total", "Stats NZ gross weight, exports+imports, Tauranga Seaport"),
    "snz_weight_exlogs": ("sn", "w_exlogs", "Stats NZ gross weight excluding log exports (HS 4403)"),
    "snz_value": ("sn", "v_total", "Stats NZ value (NZD), exports+imports"),
}


def ssum(name, start, end):
    src, col, _ = SIGNALS[name]
    if src == "pw":
        s = pw.loc[start:end, col]
        return s.sum() if len(s) == (end - start).days + 1 else np.nan
    s = sn.loc[start:end, col]
    months = (end.year - start.year) * 12 + end.month - start.month + 1
    return s.sum() if len(s) == months else np.nan


def sgrowth(name, start, end):
    a = ssum(name, start, end)
    b = ssum(name, start - pd.DateOffset(years=1), end - pd.DateOffset(years=1))
    return 100 * (a / b - 1) if (b and not np.isnan(a) and not np.isnan(b)) else np.nan


for nm in SIGNALS:
    P[nm] = [sgrowth(nm, s, e) for s, e in zip(P.start, P.end)]
    P[nm + "_q2"] = [sgrowth(nm, pd.Timestamp(f"{e.year}-10-01"), e) if sp == "H1" else np.nan
                     for sp, e in zip(P.span, P.end)]
    Q[nm] = [sgrowth(nm, s, e) for s, e in zip(Q.start, Q.end)]

P["S1_teu"] = P.teu_g.shift(1)
P["S1_kt"] = P.kt_g.shift(1)
# for Q1, "last half" = H2 of the previous year (released in August)
lastH2 = P[P.span == "H2"].set_index("fy")
Q["S1_teu"] = [lastH2.teu_g.get(f - 1, np.nan) for f in Q.fy]
Q["S1_kt"] = [lastH2.kt_g.get(f - 1, np.nan) for f in Q.fy]


# ------------------------------------------------------------------ forecasts
def fit_forecast(train_x, train_y, x):
    if len(train_x) < MIN_TRAIN or np.isnan(x):
        return np.nan
    b, a = np.polyfit(train_x, train_y, 1)
    return a + b * x


rows = []
for tgt in ("teu", "kt"):
    y = tgt + "_g"
    for nm in SIGNALS:
        for i, r in P.iterrows():
            tr = P[(P.end < r.end) & P[nm].notna() & P[y].notna()]
            f_fit = fit_forecast(tr[nm].values, tr[y].values, r[nm])
            base = dict(figure=tgt, signal=nm, span=r.span, period_end=r.end.date(), release=r.release.date(),
                        actual=r[y], signal_g=r[nm], S1=r["S1_" + tgt], S0=0.0,
                        SQ=r["q1_" + tgt] if r.span == "H1" else np.nan)
            rows.append(dict(base, version="fit", forecast=f_fit))
            rows.append(dict(base, version="direct", forecast=r[nm]))
            if r.span == "H1":
                fq2 = fit_forecast(tr[nm].values, tr[y].values, r[nm + "_q2"])
                rows.append(dict(base, version="H1+Q1", forecast=0.5 * r["q1_" + tgt] + 0.5 * fq2))
        for i, r in Q.iterrows():
            tr = P[(P.release < r.release) & P[nm].notna() & P[y].notna()]
            base = dict(figure=tgt, signal=nm, span="Q1", period_end=r.end.date(), release=r.release.date(),
                        actual=r[y], signal_g=r[nm], S1=r["S1_" + tgt], S0=0.0, SQ=np.nan)
            rows.append(dict(base, version="Q1 fit", forecast=fit_forecast(tr[nm].values, tr[y].values, r[nm])))
            rows.append(dict(base, version="Q1 direct", forecast=r[nm]))
C = pd.DataFrame(rows)
C["period_end"] = pd.to_datetime(C.period_end)
C.round({"actual":3,"forecast":3,"signal_g":3,"S1":3,"SQ":3}).to_csv(os.path.join(HERE, "comparison.csv"), index=False)

CUTS = {
    "all": lambda d: d,
    "without 2020-23": lambda d: d[(d.period_end.dt.year < 2020) | (d.period_end.dt.year > 2023)],
    "2016-19": lambda d: d[d.period_end.dt.year <= 2019],
    "2020-23": lambda d: d[d.period_end.dt.year.between(2020, 2023)],
    "2024-26": lambda d: d[d.period_end.dt.year >= 2024],
    "last 8": lambda d: d.sort_values("period_end").tail(8),
}


def score(d, bench):
    d = d[d.forecast.notna() & d[bench].notna() & d.actual.notna()]
    if not len(d):
        return None
    es, eb = (d.forecast - d.actual).abs(), (d[bench] - d.actual).abs()
    corr = np.corrcoef(d.signal_g, d.actual)[0, 1] if len(d) > 2 else np.nan
    return dict(n=len(d), wins=int((es < eb).sum()), miss_sig=es.mean(), miss_bench=eb.mean(), corr=corr)


summ = []
for (tgt, nm, ver), g in C.groupby(["figure", "signal", "version"]):
    if ver.startswith("Q1"):
        g = g[g.span == "Q1"]
    elif ver == "H1+Q1":
        g = g[g.span == "H1"]
    else:
        g = g[g.span.isin(["H1", "H2"])]
    for cut, fn in CUTS.items():
        for bench in ("S1", "S0") + (("SQ",) if ver == "H1+Q1" else ()):
            s = score(fn(g), bench)
            if s:
                summ.append(dict(figure=tgt, signal=nm, version=ver, cut=cut, bench=bench, **s))
S = pd.DataFrame(summ)
S.round(3).to_csv(os.path.join(HERE, "summary.csv"), index=False)

# ------------------------------------------------------------------ print
pd.set_option("display.width", 220, "display.max_rows", 500, "display.max_columns", 30)
print("=== Reported half-year growth (%), with signal growth (%) ===")
show = ["span", "fy", "end", "release", "teu_g", "kt_g", "q1_teu", "q1_kt"] + list(SIGNALS)
print(P[show].assign(end=P.end.dt.date, release=P.release.dt.date).round(1).to_string(index=False))
print("\n=== First-quarter (Jul-Sep) growth (%) from the October updates ===")
print(Q[["fy", "end", "release", "teu_g", "kt_g"] + list(SIGNALS)].assign(end=Q.end.dt.date, release=Q.release.dt.date).round(1).to_string(index=False))

print("\n=== How well each signal tracks each figure: correlation of year-on-year growth, halves ===")
H = P[P.span.isin(["H1", "H2"])]
for nm, (_, _, desc) in SIGNALS.items():
    m = H[nm].notna()
    ex = m & ((H.end.dt.year < 2020) | (H.end.dt.year > 2023))
    gap_t = (H.loc[m, "teu_g"] - H.loc[m, nm]).abs().mean()
    gap_k = (H.loc[m, "kt_g"] - H.loc[m, nm]).abs().mean()
    print(f"{nm:18s} n={m.sum():2d}  corr TEU {np.corrcoef(H.loc[m, nm], H.loc[m, 'teu_g'])[0, 1]:5.2f}"
          f"  corr tonnes {np.corrcoef(H.loc[m, nm], H.loc[m, 'kt_g'])[0, 1]:5.2f}"
          f"  | ex 2020-23 n={ex.sum():2d} TEU {np.corrcoef(H.loc[ex, nm], H.loc[ex, 'teu_g'])[0, 1]:5.2f}"
          f" tonnes {np.corrcoef(H.loc[ex, nm], H.loc[ex, 'kt_g'])[0, 1]:5.2f}"
          f"  | mean |figure - signal| growth gap: TEU {gap_t:4.1f} pp, tonnes {gap_k:4.1f} pp   ({desc})")
m = Q.snz_weight.notna()
print(f"Q1s: corr Stats NZ weight vs tonnes {np.corrcoef(Q.loc[m, 'snz_weight'], Q.loc[m, 'kt_g'])[0, 1]:.2f} (n={m.sum()}),"
      f" vs TEU {np.corrcoef(Q.loc[m, 'snz_weight'], Q.loc[m, 'teu_g'])[0, 1]:.2f};"
      f" PortWatch tonnes vs tonnes {Q[['pw_tonnes', 'kt_g']].dropna().corr().iloc[0, 1]:.2f}"
      f" (n={Q.pw_tonnes.notna().sum()})")

print("\n=== Level check, full years: signal level / reported level (and its year-on-year change) ===")
lv = []
for f in range(2016, 2027):
    s, e = pd.Timestamp(f"{f-1}-07-01"), pd.Timestamp(f"{f}-06-30")
    kt, teu = fy_k[e][0], fy_t[e][0]
    lv.append(dict(fy=f, reported_Mt=kt / 1e3, snz_Mt=ssum("snz_weight", s, e) / 1e9,
                   pw_Mt=ssum("pw_tonnes", s, e) / 1e6, pw_cont_Mt=ssum("pw_cont_tonnes", s, e) / 1e6,
                   teu_k=teu / 1e3))
LV = pd.DataFrame(lv)
LV["snz/reported"] = LV.snz_Mt / LV.reported_Mt
LV["pw/reported"] = LV.pw_Mt / LV.reported_Mt
LV["pw_cont t per TEU"] = LV.pw_cont_Mt * 1e3 / LV.teu_k
print(LV.round(3).to_string(index=False))
for c in ("snz/reported", "pw/reported", "pw_cont t per TEU"):
    ch = (LV[c].pct_change().abs() * 100).dropna()
    print(f"{c:18s}: average move per year {ch.mean():.1f}% of its level (max {ch.max():.1f}%)")

print("\n=== Hardest test: H1 against the company's own Q1 update, H2 against the better of S1/S0 ===")
for tgt in ("kt", "teu"):
    for nm in ("snz_weight", "pw_tonnes", "pw_calls", "pw_cont_tonnes"):
        for h1ver, h2ver in (("H1+Q1", "fit"), ("H1+Q1", "direct")):
            parts = []
            for cut in ("all", "without 2020-23", "last 8"):
                d1 = C[(C.figure == tgt) & (C.signal == nm) & (C.version == h1ver) & (C.span == "H1")]
                d2 = C[(C.figure == tgt) & (C.signal == nm) & (C.version == h2ver) & (C.span == "H2")]
                d1 = d1[d1.forecast.notna() & d1.SQ.notna()]
                d2 = d2[d2.forecast.notna() & d2.S1.notna()]
                both = CUTS[cut](pd.concat([d1, d2]).sort_values("period_end"))
                both["B"] = np.nan
                chosen = []
                for sp, cands in (("H1", ("SQ", "S1", "S0")), ("H2", ("S1", "S0"))):
                    h = both[both.span == sp]
                    b = min(cands, key=lambda c: (h[c] - h.actual).abs().mean())
                    both.loc[both.span == sp, "B"] = both.loc[both.span == sp, b]
                    chosen.append(f"{sp} vs {b}")
                es, eb = (both.forecast - both.actual).abs(), (both.B - both.actual).abs()
                parts.append(f"{cut}: {int((es < eb).sum())}/{len(both)} {es.mean():.1f}v{eb.mean():.1f} ({', '.join(chosen)})")
            print(f"{tgt:3s} {nm:15s} H1={h1ver}, H2={h2ver:6s} " + " | ".join(parts))

print("\n=== Simple forecasts on their own, halves (average miss, pp) ===")
for tgt in ("teu", "kt"):
    for cut in ("all", "without 2020-23", "2024-26"):
        d = CUTS[cut](C[(C.figure == tgt) & (C.signal == "snz_weight") & (C.version == "direct")
                        & C.span.isin(["H1", "H2"])])
        d = d[d.S1.notna()]
        h1 = d[(d.span == "H1") & d.SQ.notna()]
        print(f"{tgt:4s} {cut:16s} n={len(d):2d} S1 {(d.S1 - d.actual).abs().mean():5.2f}  "
              f"S0 {(d.S0 - d.actual).abs().mean():5.2f}  | H1 with Q1 known n={len(h1)}: "
              f"SQ {(h1.SQ - h1.actual).abs().mean():5.2f}  S1 {(h1.S1 - h1.actual).abs().mean():5.2f}"
              f"  S0 {(h1.S0 - h1.actual).abs().mean():5.2f}")

print("\n=== Signal forecast vs simple forecast: wins of n, average miss signal / simple (pp) ===")
for tgt in ("teu", "kt"):
    for ver in ("fit", "direct", "H1+Q1", "Q1 fit", "Q1 direct"):
        print(f"\n-- figure {tgt}, version {ver}")
        d = S[(S.figure == tgt) & (S.version == ver)]
        for nm in SIGNALS:
            line = []
            for cut in CUTS:
                for bench in ("S1", "S0", "SQ"):
                    x = d[(d.signal == nm) & (d.cut == cut) & (d.bench == bench)]
                    if len(x):
                        x = x.iloc[0]
                        line.append(f"{cut}/{bench} {x.wins}/{x.n} {x.miss_sig:.1f}v{x.miss_bench:.1f}")
            print(f"{nm:18s} " + " | ".join(line))

print("\nVersions tried:", C.groupby(["figure", "signal", "version"]).ngroups,
      "(2 figures x 7 signals x 5 versions = 70; H1+Q1 is a subset of halves, Q1 versions are on first quarters)")

# ------------------------------------------------------------------ lead
print("\n=== Lead ===")
rel = {}
for f in glob.glob(os.path.join(DATA, "statsnz_releases", "*.html")):
    t = html.unescape(open(f, encoding="utf-8", errors="replace").read())
    m = re.search(r'"PageDate":"(\d{4}-\d{2}-\d{2})', t)
    slug = os.path.basename(f)[:-5].replace("overseas-merchandise-trade-", "")
    mon, yr = slug.rsplit("-", 1)
    if m:
        rel[(int(yr), ["january", "february", "march", "april", "may", "june", "july", "august",
                       "september", "october", "november", "december"].index(mon) + 1)] = pd.Timestamp(m.group(1))
lag = {k: (v - (pd.Timestamp(date(k[0], k[1], 1)) + pd.offsets.MonthEnd(0))).days for k, v in rel.items()}
print("Stats NZ release pages read:", len(rel), "; days from month end to publication:",
      f"min {min(lag.values())}, median {int(np.median(list(lag.values())))}, max {max(lag.values())}" if lag else "none")
lt = []
for _, r in pd.concat([P, Q]).sort_values("end").iterrows():
    k = (r.end.year, r.end.month)
    snz = rel.get(k)
    lt.append(dict(span=r.span, period_end=r.end.date(), company_release=r.release.date(),
                   company_days=(r.release - r.end).days,
                   statsnz_published=snz.date() if snz is not None else None,
                   statsnz_lead_days=(r.release - snz).days if snz is not None else None))
L = pd.DataFrame(lt)
print(L.to_string(index=False))
for sp in ("H1", "H2", "Q1"):
    x = L[L.span == sp]
    s = x.statsnz_lead_days.dropna()
    print(f"{sp}: company reports {x.company_days.min()}-{x.company_days.max()} days after period end;"
          f" Stats NZ lead {s.min() if len(s) else 'n/a'} to {s.max() if len(s) else 'n/a'} days (n={len(s)})")
print(f"PortWatch: latest day in the download is {PW_LAST.date()} (download made {date.today()}),"
      f" so a period is complete about {(pd.Timestamp(date.today()) - PW_LAST).days} days after it ends")

print("\n=== Stats NZ weight vs tonnes, by half (fit version; H1 also against the Q1 update) ===")
for sp in ("H1", "H2"):
    d = C[(C.figure == "kt") & (C.signal == "snz_weight") & (C.version == "fit") & (C.span == sp)]
    d = d[d.forecast.notna() & d.S1.notna()]
    for cut in ("all", "without 2020-23"):
        x = CUTS[cut](d)
        es = (x.forecast - x.actual).abs()
        out = [f"{sp} {cut:16s} n={len(x):2d} signal miss {es.mean():.1f}"]
        for b in ("S1", "S0", "SQ"):
            y = x[x[b].notna()]
            if len(y):
                eb = (y[b] - y.actual).abs()
                out.append(f"vs {b}: {int(((y.forecast - y.actual).abs() < eb).sum())}/{len(y)}, simple miss {eb.mean():.1f}")
        print(" | ".join(out))

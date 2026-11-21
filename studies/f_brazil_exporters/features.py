"""Inputs for every company-quarter, as they stood 60, 30, 14, 3 and 1 day(s) before each release.

Run:  .venv/Scripts/python -I studies/f_brazil_exporters/features.py     (after build_panel.py)
Writes features.csv: one row per company, quarter and horizon h (days before the release).

Everything is built from monthly customs data whose publication date (the 8th of the next month, assumed) is on or
before the as-of date. Columns:
  growth        the reported figure's year-on-year growth, % (the thing forecast)
  solo          customs for the quarter x last quarter's ratio of reported volume to customs, as growth (no-fit).
                With only one or two months public, the months in hand are scaled up to a quarter; with none, empty.
  y             this quarter's change in log(reported / customs): what the solo signal misses; models forecast it
  months_public months of the quarter public at the as-of date
  Adjustments to solo that need no fitting, each as a forecast of y (0 = same as solo):
    a_avg4      use the average ratio of the last four quarters instead of the last one
    a_shift     timing: customs window one month earlier (shipments are booked weeks after export)
    a_own       split: only the municipalities the company does not share with a rival
    a_national  the whole product's national exports instead of the company's municipalities (sector level)
    a_growth    reported a year ago x customs' year-on-year growth (no ratio)
    a_peer      the ratio movement of a same-product company that has already reported (peer, h=1 only)
  Inputs for fitted models (all known at the as-of date):
    d_china     change in China's share of the company's customs tonnes (China cargoes are booked later)
    d_own       change in the unshared municipalities' share of the signal
    late        share of the quarter's tonnes exported in its last month, less one third
    carry       the same for the previous quarter (cargo exported late last quarter is booked in this one)
    lag1, gap4  last quarter's y; last quarter's log ratio less the average of the four before (ratios revert)
    pw_gap      IMF PortWatch export tonnes at the company's ports, quarter-on-quarter log change, less the same
                for customs (ships seen leaving but not yet in customs, or the reverse); 2019 on
    peer_y      as a_peer
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

HERE = C.HERE
np.seterr(all="ignore")
HORIZONS = (60, 30, 14, 3, 1)
PEERS = {"suzano": ["klabin"], "klabin": ["suzano"], "csnmineracao": ["vale"], "vale": ["csnmineracao"]}


def main():
    p = pd.read_csv(os.path.join(HERE, "panel.csv"), parse_dates=["period_end", "release_date"])
    p["scope"] = p.scope.fillna("")
    cm = pd.read_csv(os.path.join(HERE, "customs_monthly.csv"), parse_dates=["public"])
    cm["month"] = pd.PeriodIndex(cm.month, freq="M")
    pw = C.portwatch_monthly()
    pw["public"] = pw.month.dt.to_timestamp(how="end").dt.normalize() + pd.Timedelta(days=10)   # weekly updates, a few days behind
    rows = []
    for co, g in p.groupby("company"):
        key = "minerva" if co == "minerva_rev" else co
        m = cm[cm.company == key].set_index("month")
        base = "main_brl_m" if co == "minerva_rev" else "main"
        w = pw[pw.company == key].set_index("month")
        g = g.sort_values("period_end").reset_index(drop=True)
        q = pd.PeriodIndex(g.period_end, freq="Q")
        full = {}                                   # per quarter, with every month in hand
        for i, qi in enumerate(q):
            mons = pd.period_range(qi.asfreq("M", "start"), qi.asfreq("M", "end"), freq="M")
            sh = mons - 1
            ok = all(x in m.index for x in mons)
            d = {"mons": mons, "sh": sh}
            if ok:
                d.update(cust=m.loc[mons, base].sum(), own=m.loc[mons, "own"].sum(), mainkt=m.loc[mons, "main"].sum(),
                         china=m.loc[mons, "china"].sum(min_count=1), national=m.loc[mons, "national"].sum(),
                         usd=m.loc[mons, "main_fob"].sum(), late=m.loc[mons[-1], base] / m.loc[mons, base].sum() - 1 / 3 if m.loc[mons, base].sum() > 0 else np.nan,
                         shift=m.loc[sh, base].sum() if all(x in m.index for x in sh) else np.nan,
                         pw=w.loc[mons, "pw"].sum() if len(w) and all(x in w.index for x in mons) else np.nan)
            full[i] = d
        F = pd.DataFrame({k: [full[i].get(k, np.nan) for i in range(len(g))] for k in ("cust", "own", "mainkt", "china", "national", "usd", "late", "shift", "pw")})
        contiguous = pd.Series([i > 0 and q[i] - 1 == q[i - 1] for i in range(len(g))])
        v = g.value
        prev = lambda s, k=1: s.shift(k).where(pd.Series([i >= k and (q[i] - k) == q[i - k] for i in range(len(g))]))  # noqa: E731
        logr = np.log(v / F.cust.where(F.cust > 0))
        y = logr - prev(logr)
        r_prev = prev(v) / prev(F.cust)
        F_solo = F.cust * r_prev
        avg4 = pd.concat([prev(v / F.cust, k) for k in (1, 2, 3, 4)], axis=1).mean(axis=1, skipna=False)
        A = pd.DataFrame({
            "a_avg4": np.log(avg4 / r_prev),
            "a_shift": np.log((F["shift"] * prev(v) / prev(F["shift"])) / F_solo),
            "a_own": np.log((F.own * prev(v) / prev(F.own)) / (F.mainkt * prev(v) / prev(F.mainkt))) if (F.own != F.mainkt).any() else 0.0,
            "a_national": np.log((F.national * prev(v) / prev(F.national)) / (F.mainkt * prev(v) / prev(F.mainkt))),
            "a_growth": np.log((g.year_ago * F.cust / prev(F.cust, 4)) / F_solo),
            # revenue only: what the unit value and the exchange rate add (tonnes alone; dollars alone)
            "a_tonnes": np.log((F.mainkt * prev(v) / prev(F.mainkt)) / F_solo),
            "a_usd": np.log((F.usd * prev(v) / prev(F.usd)) / F_solo),
        })
        X = pd.DataFrame({
            "d_china": (F.china / F.mainkt) - prev(F.china / F.mainkt),
            "d_own": (F.own / F.mainkt) - prev(F.own / F.mainkt),
            "late": F.late, "carry": prev(F.late),
            "lag1": prev(y), "gap4": prev(logr) - pd.concat([prev(logr, k) for k in (2, 3, 4, 5)], axis=1).mean(axis=1, skipna=False),
            "pw_gap": (np.log(F.pw.where(F.pw > 0)) - np.log(prev(F.pw).where(prev(F.pw) > 0))) - (np.log(F.mainkt) - np.log(prev(F.mainkt))),
        })
        for h in HORIZONS:
            asof = g.release_date - pd.Timedelta(days=h)
            for i in range(len(g)):
                mons = full[i]["mons"]
                pub = [x for x in mons if x in m.index and m.loc[x, "public"] <= asof[i]]
                n = len(pub)
                cust_h = m.loc[pub, base].sum() * 3 / n if n else np.nan
                solo = (cust_h * r_prev[i] / g.year_ago[i] - 1) * 100 if n and pd.notna(r_prev[i]) else np.nan
                allpub = n == 3
                sh_pub = all(x in m.index and m.loc[x, "public"] <= asof[i] for x in full[i]["sh"])
                row = {"company": co, "period_end": g.period_end[i], "h": h, "release_date": g.release_date[i], "asof": asof[i],
                       "growth": g.growth[i], "value": v[i], "year_ago": g.year_ago[i], "scope": g.scope[i], "months_public": n,
                       "customs_public": m.loc[mons[-1], "public"] if mons[-1] in m.index else pd.NaT,
                       "solo": solo, "solo_full": (F_solo[i] / g.year_ago[i] - 1) * 100, "y": y[i], "ratio": np.exp(logr[i]) if pd.notna(logr[i]) else np.nan,
                       "customs_growth": (F.cust[i] / prev(F.cust, 4)[i] - 1) * 100 if i >= 4 else np.nan,
                       "national_growth": (F.national[i] / prev(F.national, 4)[i] - 1) * 100 if i >= 4 else np.nan,
                       "pw_growth": (F.pw[i] / prev(F.pw, 4)[i] - 1) * 100 if i >= 4 and prev(F.pw, 4)[i] > 0 else np.nan}
                for k in A:
                    row[k] = A[k][i] if (allpub or (k == "a_shift" and sh_pub)) and pd.notna(A[k][i]) and np.isfinite(A[k][i]) else np.nan
                # the shifted window is complete a month earlier: when the quarter itself is not, it replaces the scaled-up solo
                row["shift_growth"] = ((F["shift"][i] * prev(v)[i] / prev(F["shift"])[i]) / g.year_ago[i] - 1) * 100 if sh_pub else np.nan
                for k in X:
                    pw_ok = k != "pw_gap" or (len(w) and mons[-1] in w.index and w.loc[mons[-1], "public"] <= asof[i])
                    row[k] = X[k][i] if allpub and pw_ok and np.isfinite(X[k][i]) else np.nan
                rows.append(row)
    f = pd.DataFrame(rows)
    # peers: a same-product company whose release came at least one day before the as-of date
    f["peer_y"] = np.nan
    f["peer_release"] = pd.NaT
    idx = f.set_index(["company", "period_end", "h"])
    for i, r in f.iterrows():
        best = None
        for pc in PEERS.get(r.company, []):
            k = (pc, r.period_end, r.h)
            if k in idx.index:
                pr = idx.loc[k]
                if pd.notna(pr.y) and pr.release_date <= r["asof"] and "exclude" not in pr.scope:
                    best = pr
        if best is not None:
            f.loc[i, "peer_y"] = best.y
            f.loc[i, "peer_release"] = best.release_date
    f["a_peer"] = f.peer_y
    f.round(5).to_csv(os.path.join(HERE, "features.csv"), index=False)
    one = f[f.h == 3]
    print(one.groupby("company").agg(rows=("growth", "size"), growth=("growth", "count"), solo=("solo", "count"), y=("y", "count"),
                                     pw=("pw_gap", "count"), peer=("peer_y", "count"), months3=("months_public", lambda s: int((s == 3).sum()))).to_string())
    print(f.groupby("h").months_public.value_counts().unstack().fillna(0).astype(int).to_string())


if __name__ == "__main__":
    main()

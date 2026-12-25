"""Inputs for the Korean exporters deep test, one row per company, quarter and horizon
(h = days before the company's release: 60, 30, 14, 3). Only data public by that day is used.

Run: .venv/Scripts/python -I studies/f_korea_exporters/features.py   (after build_panel.py)
Writes features.csv.

Publication dates (not recorded by the sources: ASSUMED, and saved in the file). Checked on 25 December 2026: the Bank of Korea's
calendar shows its trade indices came out about the end of the next month until April 2024 and on the 14th to 17th from July 2024.
See ../SOURCE_CHECK_2026-12-25.md for the score on what was really out:
  customs value by product (HS code)   15th of the next month (Korea Customs Service detailed release)
  export price index (Bank of Korea)   15th of the next month
  export volume index (Bank of Korea)  last days of the next month (taken as the 28th)
  won/dollar monthly average, Wikipedia views   1st of the next month
  Micron revenue                       the date its 10-Q/10-K reached the SEC (a little after its release)
  the other chip maker's result        its own release date

Target of every model: dratio = change since last quarter in log(revenue / customs export value in won).
dratio = 0 is the solo signal (customs value this quarter x last quarter's ratio).
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
HORIZONS = [60, 30, 14, 3]
PRICE = {"semis": ["xpx_dram", "xpx_flash"], "noodles": ["xpx_noodles"], "cosmetics": ["xpx_cosmetics"]}
VOL = {"semis": "xvol_semis", "noodles": "xvol_noodles", "cosmetics": "xvol_cosmetics"}
WIKI_CO = {"skhynix": "skhynix", "samsung_mem": "samsung_mem", "samyang": "samyang"}


def month_index(cm):
    return pd.PeriodIndex([f"{m[:4]}-{m[4:]}" for m in cm["month"].astype(str)], freq="M")


def wiki_monthly():
    out = {}
    for f in (DATA / "wiki").glob("*.json"):
        co = f.name.split("__")[0]
        try:
            items = json.loads(f.read_text(encoding="utf-8"))["items"]
        except Exception:
            continue
        s = pd.Series({pd.Period(i["timestamp"][:4] + "-" + i["timestamp"][4:6], "M"): i["views"] for i in items})
        out[co] = out[co].add(s, fill_value=0) if co in out else s
    return out


def qmonths(q):
    """The three months of quarter q (a pandas quarterly Period)."""
    e = q.asfreq("M", "end")
    return [e - 2, e - 1, e]


def avail(months, pub_day, asof, next_month=True):
    """Months whose figure is public by `asof` when month m is published on day `pub_day` of m+1."""
    ok = []
    for m in months:
        pub = (m + 1).start_time + pd.Timedelta(days=pub_day - 1)
        if pub <= asof:
            ok.append(m)
    return ok


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cm = pd.read_csv(HERE / "customs_monthly.csv", dtype={"month": str})
    cm.index = month_index(cm)
    p = pd.read_csv(HERE / "panel.csv", parse_dates=["period_end", "release_date"])
    p["scope"] = p.scope.fillna("")
    mic = pd.read_csv(HERE / "micron_reported.csv", parse_dates=["end", "filed"])
    wiki = wiki_monthly()
    rows = []
    for co, g in p.groupby("company"):
        g = g.sort_values("period_end").reset_index(drop=True)
        prod = g["product"].iloc[0]
        g["q"] = g.period_end.dt.to_period("Q")
        g = g.set_index("q")
        lr = np.log(g.ratio)
        dr = lr - lr.reindex(g.index - 1).values
        krw = cm[f"{prod}_krw_bn"]
        other = p[(p.company != co) & (p["product"] == prod)].copy()
        other["q"] = other.period_end.dt.to_period("Q")
        for q, r in g.iterrows():
            if (q - 1) not in g.index or (q - 4) not in g.index or pd.isna(g.ratio.get(q - 1)) or pd.isna(g.ratio.get(q - 4)):
                continue
            for h in HORIZONS:
                asof = r.release_date - pd.Timedelta(days=h)
                ms = avail(qmonths(q), 15, asof)
                used = ms
                if not ms:                                  # nothing of the quarter is public yet: latest three public months
                    back = [q.asfreq("M", "end") - k for k in range(3, 9)]
                    used = avail(back, 15, asof)[:3]
                a = krw.reindex(used).sum(min_count=len(used)) if used else np.nan
                b = krw.reindex([m - 12 for m in used]).sum(min_count=len(used)) if used else np.nan
                cust_yoy = a / b - 1 if used else np.nan
                solo = ((1 + cust_yoy) * g.ratio[q - 1] / g.ratio[q - 4] - 1) * 100
                # timing variant: the three months ending one month before the quarter does
                sh = [m - 1 for m in qmonths(q)]
                sh_ok = avail(sh, 15, asof)
                if len(sh_ok) == 3:
                    cs = krw.reindex(sh).sum(min_count=3) / krw.reindex([m - 12 for m in sh]).sum(min_count=3) - 1
                else:
                    cs = np.nan
                rec = {"company": co, "product": prod, "period_end": r.period_end, "release_date": r.release_date, "h": h, "asof": asof,
                       "n_months": len(ms), "last_month_public": ((ms[-1] + 1).start_time + pd.Timedelta(days=14)) if ms else pd.NaT,
                       "growth": r.growth, "scope": r.scope, "ratio": r.ratio, "ratio_last": g.ratio[q - 1],
                       "cust_yoy": cust_yoy * 100, "solo": solo, "y": dr.get(q, np.nan),
                       "lag1": dr.get(q - 1, np.nan), "lag4": dr.get(q - 4, np.nan),
                       "last_growth": g.growth.get(q - 1, np.nan),
                       "shift_yoy": cs * 100,
                       "solo_shift": ((1 + cs) * g.ratio[q - 1] / g.ratio[q - 4] - 1) * 100 if pd.notna(cs) else np.nan,
                       "lagmix": np.log((1 + cs) / (1 + cust_yoy)) if pd.notna(cs) and pd.notna(cust_yoy) else np.nan}

                def qq(series, months, pub_day):
                    """log change, months public of this quarter against the three months of last quarter."""
                    ok = avail(months, pub_day, asof)
                    if not ok or series is None:
                        return np.nan
                    cur = series.reindex(ok).mean()
                    prev = series.reindex(qmonths(q - 1)).mean()
                    return float(np.log(cur / prev)) if cur > 0 and prev > 0 else np.nan

                rec["dfx"] = qq(cm["fx"], qmonths(q), 1)
                rec["dchina"] = (cm[f"{prod}_china_share"].reindex(ms).mean() - cm[f"{prod}_china_share"].reindex(qmonths(q - 1)).mean()) if ms else np.nan
                rec["dus"] = (cm[f"{prod}_us_share"].reindex(ms).mean() - cm[f"{prod}_us_share"].reindex(qmonths(q - 1)).mean()) if ms else np.nan
                px = cm[PRICE[prod]].mean(axis=1) if prod in PRICE else None
                rec["dprice"] = qq(px, qmonths(q), 15)
                uv = cm[f"{prod}_index"] / cm[VOL[prod]] if prod in VOL else None
                rec["duv"] = qq(uv, qmonths(q), 28)
                if prod == "semis":
                    msh = cm["memory_usd"] / cm["semis_usd_comtrade"]
                    rec["dmem"] = (msh.reindex(ms).mean() - msh.reindex(qmonths(q - 1)).mean()) if ms else np.nan
                else:
                    rec["dmem"] = np.nan
                rec["dwiki"] = qq(wiki.get(WIKI_CO.get(co)), qmonths(q), 1)
                # peers: Micron's fiscal quarter that ends a month before this one
                rec["micron_gap"] = np.nan
                if prod == "semis":
                    e = r.period_end
                    c = mic[(mic.end >= e - pd.Timedelta(days=45)) & (mic.end <= e - pd.Timedelta(days=15)) & (mic.filed <= asof)]
                    if len(c):
                        c = c.iloc[-1]
                        ya = mic[(mic.end >= c.end - pd.Timedelta(days=380)) & (mic.end <= c.end - pd.Timedelta(days=350))]
                        if len(ya) and pd.notna(cust_yoy):
                            rec["micron_gap"] = float(np.log(c.revenue_usd_m / ya.revenue_usd_m.iloc[-1]) - np.log(1 + cust_yoy))
                            rec["micron_filed"] = c.filed
                # the other chip maker, if it has already reported this quarter
                rec["peer_dr"], rec["peer_release"] = np.nan, pd.NaT
                o = other[other.q == q]
                if len(o) and o.release_date.iloc[0] <= asof:
                    oo = other[other.q == q - 1]
                    if len(oo) and oo.ratio.iloc[0] > 0:
                        rec["peer_dr"] = float(np.log(o.ratio.iloc[0] / oo.ratio.iloc[0]))
                        rec["peer_release"] = o.release_date.iloc[0]
                rows.append(rec)
    f = pd.DataFrame(rows)
    f["has_peer"] = f.peer_dr.notna().astype(int)
    f.to_csv(HERE / "features.csv", index=False)
    print(len(f), "rows;", f[f.h == 3].groupby("company").size().to_dict())
    print(f[f.h == 3].groupby("company")[["n_months", "dchina", "dprice", "duv", "dmem", "dwiki", "micron_gap", "peer_dr", "lagmix"]].count().to_string())
    print("months of the quarter public, by horizon:")
    print(f.groupby(["company", "h"]).n_months.mean().unstack().round(2).to_string())


if __name__ == "__main__":
    main()

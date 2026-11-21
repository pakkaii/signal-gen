"""Build features.csv for the pooled Macau test: every input, per operator and quarter, as it
stood H days before that operator's release (H = 60, 30, 14, 3; plus H = 1 for the peer view).

Only data public by the as-of date is used:
  market GGR      DICJ month m is public on the 1st of month m+1
  VIP/mass split  DICJ quarterly table; no publication dates are archived, so it is ASSUMED
                  public 20 days after quarter end (it appears mid-month)
  Wikipedia       a month's views are complete the day after month end
  DSEC arrivals   DSEC's own last-update date when it falls 10 to 45 days after month end,
                  otherwise month end + 26 days
  rivals          a rival's figure counts once its release date is on or before the as-of date
  own history     the operator's latest quarter released on or before the as-of date

Target of the models: the share movement
    dshare = log(revenue / market GGR) this quarter - the same last quarter.
The solo signal says dshare = 0. Any forecast of dshare converts to growth as
    growth = (1 + solo growth) * exp(dshare forecast) - 1.
"""
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
HORIZONS = [60, 30, 14, 3, 1]
COMPANIES = ["sands", "galaxy", "melco", "wynn", "mgm", "sjm"]
# +1: almost all revenue from Cotai resorts; -1: almost all on the Macau peninsula; 0: one large property on each side
COTAI = {"sands": 1, "galaxy": 1, "melco": 1, "wynn": 0, "mgm": 0, "sjm": -1}
OPENINGS = {"melco": ["2015-12-31"], "sands": ["2016-09-30"], "wynn": ["2016-09-30"], "mgm": ["2018-03-31"],
            "sjm": ["2021-09-30"], "galaxy": ["2023-06-30"]}   # first quarter of each opening (scope_changes.csv)


def qe(d):
    return pd.Timestamp(d) + pd.offsets.QuarterEnd(0)


def prev_q(d, k=1):
    return pd.Timestamp(d) - pd.offsets.QuarterEnd(k)


def load_monthly():
    """Monthly series with a 'public' date each: dict name -> DataFrame(month_end, value, public)."""
    out = {}
    mm = pd.read_csv(os.path.join(HERE, "market_monthly.csv"), parse_dates=["month_end", "public"])
    out["mkt"] = mm.rename(columns={"mop": "value"})[["month_end", "value", "public"]]
    w = pd.DataFrame(json.load(open(os.path.join(DATA, "wiki_views.json"), encoding="utf-8")))
    w["month_end"] = pd.to_datetime(w.month + "01") + pd.offsets.MonthEnd(0)
    w = w[w.month_end <= "2026-10-31"]
    w = w.groupby(["company", "lang", "month_end"]).views.sum().reset_index()
    for (c, lang), g in w.groupby(["company", "lang"]):
        out[f"wiki_{lang}_{c}"] = pd.DataFrame({"month_end": g.month_end.values, "value": g.views.values,
                                                "public": g.month_end.values + np.timedelta64(1, "D")})
    d = pd.DataFrame(json.load(open(os.path.join(DATA, "dsec_monthly.json"))))
    d["month_end"] = pd.to_datetime(dict(year=d.year, month=d.month, day=1)) + pd.offsets.MonthEnd(0)
    upd = pd.to_datetime(d.updated.str[:10], errors="coerce")
    lag = (upd - d.month_end).dt.days
    d["public"] = np.where((lag >= 10) & (lag <= 45), upd, d.month_end + pd.Timedelta(days=26))
    d["public"] = pd.to_datetime(d["public"])
    for s, g in d.groupby("series"):
        out["dsec_" + s] = g[["month_end", "value", "public"]].sort_values("month_end")
    return out


def hk_monthly():
    h = pd.read_csv(os.path.join(DATA, "hk_daily_passenger_traffic.csv"), encoding="utf-8-sig", index_col=False)
    h.columns = [c.strip() for c in h.columns]
    h["date"] = pd.to_datetime(h["Date"], format="%d-%m-%Y")
    h = h[h["Control Point"].isin(["Hong Kong-Zhuhai-Macao Bridge", "Macau Ferry Terminal"])]
    m = h.groupby([h.date + pd.offsets.MonthEnd(0), "Control Point"]).Total.sum().unstack()
    m.columns = ["hk_hzmb", "hk_macau_ferry"] if list(m.columns)[0].startswith("Hong") else ["hk_macau_ferry", "hk_hzmb"]
    return m


def quarter_sum(s, q, asof):
    """(sum of the quarter's months public by asof, tuple of those months 1..3)."""
    months = [q - pd.offsets.MonthEnd(2), q - pd.offsets.MonthEnd(1), q]
    r = s[s.month_end.isin(months) & (s.public <= asof)]
    return r.value.sum() if len(r) else np.nan, tuple(sorted(months.index(m) + 1 for m in r.month_end))


def sum_months(s, q, which):
    months = [q - pd.offsets.MonthEnd(2), q - pd.offsets.MonthEnd(1), q]
    r = s[s.month_end.isin([months[i - 1] for i in which])]
    return r.value.sum() if len(r) == len(which) else np.nan


def build(h, p, mon, game):
    P = p.set_index(["company", "period_end"])
    mq = p.drop_duplicates("period_end").set_index("period_end").mkt_mop
    rows = []
    for (c, q), r in P.iterrows():
        asof = r.release_date - pd.Timedelta(days=h)
        f = {"company": c, "period_end": q, "h": h, "asof": asof}
        # ---- market, nowcast from the months public so far
        ms, which = quarter_sum(mon["mkt"], q, asof)
        q4 = prev_q(q, 4)
        if len(which) == 3:
            mkt = ms
        elif len(which) > 0:
            mkt = mq.get(q4, np.nan) * ms / sum_months(mon["mkt"], q4, which)
        else:
            mkt = mq.get(q4, np.nan) * mq.get(prev_q(q), np.nan) / mq.get(prev_q(q, 5), np.nan)
        f["mkt_months"] = len(which)
        f["mkt_est"] = mkt
        # ---- own latest released quarter (normally q-1)
        base = None
        for k in (1, 2):
            b = (c, prev_q(q, k))
            if b in P.index and P.loc[b, "release_date"] <= asof:
                base = b
                break
        if base is not None:
            ratio = P.loc[base, "value"] / mq[base[1]]
            f["solo"] = (mkt * ratio / r.year_ago - 1) * 100 if r.year_ago > 0 else np.nan
            f["base_quarters_back"] = k
        # ---- own history: last quarter's share movement, a year ago's, opening flags
        def dshare(cc, qq):
            a, b = (cc, qq), (cc, prev_q(qq))
            if a in P.index and b in P.index and "exclude" not in str(P.loc[a, "scope"]):
                return float(np.log(P.loc[a, "value"] / mq[qq]) - np.log(P.loc[b, "value"] / mq[prev_q(qq)]))
            return np.nan
        f["y"] = dshare(c, q)
        f["lag1"] = dshare(c, prev_q(q)) if (c, prev_q(q)) in P.index and P.loc[(c, prev_q(q)), "release_date"] <= asof else np.nan
        f["lag4"] = dshare(c, q4)
        op = [qe(d) for d in OPENINGS[c]]
        f["own_open"] = float(any(o <= q <= o + pd.offsets.QuarterEnd(3) for o in op))
        f["rival_open"] = float(sum(any(qe(d) <= q <= qe(d) + pd.offsets.QuarterEnd(3) for d in ds)
                                    for cc, ds in OPENINGS.items() if cc != c))
        # ---- rivals that have already reported this quarter (shares must add up)
        pool = [cc for cc in COMPANIES if (cc, q) in P.index and (cc, prev_q(q)) in P.index
                and "exclude" not in str(P.loc[(cc, q), "scope"])]
        early = [cc for cc in pool if cc != c and P.loc[(cc, q), "release_date"] <= asof]
        f["n_peers"] = len(early)
        if early and c in pool and len(which) == 3:
            m = mkt / mq[prev_q(q)]
            surplus = sum(P.loc[(cc, q), "value_mop"] - m * P.loc[(cc, prev_q(q)), "value_mop"] for cc in early)
            rest = m * sum(P.loc[(cc, prev_q(q)), "value_mop"] for cc in pool if cc not in early)
            f["peer_adj"] = float(np.log(max(1 - surplus / rest, 0.05)))
            f["peer_mean"] = float(np.nanmean([dshare(cc, q) for cc in early]))
            f["peer_last_release"] = max(P.loc[(cc, q), "release_date"] for cc in early)
        # ---- VIP / mass split of the market (DICJ quarterly table), assumed public 20 days after quarter end
        if q in game.index and prev_q(q) in game.index and q + pd.Timedelta(days=20) <= asof:
            f["vip_gap"] = float(np.log(game.vip[q] / game.games_total[q]) - np.log(game.vip[prev_q(q)] / game.games_total[prev_q(q)]))
            f["vip_public"] = q + pd.Timedelta(days=20)
        # ---- Wikipedia: change in the operator's share of all six operators' page views
        for lang in ("en", "zh"):
            key = f"wiki_{lang}_{c}"
            v, wh = quarter_sum(mon[key], q, asof) if key in mon else (np.nan, ())
            if len(wh) > 0:
                tot = sum(sum_months(mon[f"wiki_{lang}_{cc}"], q, wh) for cc in COMPANIES)
                v0 = sum_months(mon[key], prev_q(q), (1, 2, 3))
                tot0 = sum(sum_months(mon[f"wiki_{lang}_{cc}"], prev_q(q), (1, 2, 3)) for cc in COMPANIES)
                if tot > 0 and tot0 > 0 and v > 0 and v0 > 0:
                    f[f"dwiki_{lang}"] = float(np.log(v / tot) - np.log(v0 / tot0))
                    f["wiki_months"] = len(wh)
        # ---- DSEC arrivals: where visitors enter (Cotai side v peninsula) and how many stay overnight
        tot, wh = quarter_sum(mon["dsec_arr_total"], q, asof)
        f["dsec_months"] = len(wh)
        if len(wh) > 0:
            def share(names, qq, w):
                return sum(sum_months(mon["dsec_" + n], qq, w) for n in names) / sum_months(mon["dsec_arr_total"], qq, w)
            for name, ser in (("cotai", ["arr_hengqin", "arr_taipa_ferry", "arr_airport"]), ("overnight", ["arr_overnight"]),
                              ("mainland", ["arr_mainland"])):
                a, b = share(ser, q, wh), share(ser, prev_q(q), (1, 2, 3))
                if a > 0 and b > 0:
                    f[name + "_tilt"] = float(np.log(a / b))
            f["dsec_public"] = mon["dsec_arr_total"][mon["dsec_arr_total"].month_end.isin(
                [q - pd.offsets.MonthEnd(3 - i) for i in wh])].public.max()
            a4 = sum_months(mon["dsec_arr_total"], q4, wh)
            f["arrivals_growth"] = (tot / a4 - 1) * 100 if a4 > 0 else np.nan
        rows.append(f)
    d = pd.DataFrame(rows)
    for col in ("solo", "peer_adj", "peer_mean", "peer_last_release", "vip_gap", "vip_public", "dwiki_en", "dwiki_zh", "wiki_months",
                "cotai_tilt", "overnight_tilt", "mainland_tilt", "dsec_public", "arrivals_growth"):
        if col not in d:
            d[col] = np.nan
    d["cotai_signed"] = d.cotai_tilt * d.company.map(COTAI)
    d["overnight_signed"] = d.overnight_tilt * d.company.map(COTAI)
    for c in COMPANIES:
        d["vip_" + c] = d.vip_gap * (d.company == c)
    return d


def main():
    p = pd.read_csv(os.path.join(HERE, "panel.csv"), parse_dates=["period_end", "release_date", "mkt_public"])
    p["scope"] = p.scope.fillna("")
    mon = load_monthly()
    game = pd.read_csv(os.path.join(HERE, "market_by_game.csv"), parse_dates=["period_end"]).set_index("period_end")
    parts = [build(h, p, mon, game) for h in HORIZONS]
    d = pd.concat(parts, ignore_index=True)
    d = d.merge(p[["company", "period_end", "growth", "year_ago", "value", "release_date", "mkt_growth", "scope", "report_order",
                   "days_to_release"]], on=["company", "period_end"])
    d = d[d.period_end >= "2015-03-31"]
    d.round(5).to_csv(os.path.join(HERE, "features.csv"), index=False)
    # quarterly sector series for the market-level checks
    hk = hk_monthly()
    hk["period_end"] = hk.index + pd.offsets.QuarterEnd(0)
    hq = hk.groupby("period_end").agg(["sum", "count"])
    hq = pd.DataFrame({c: hq[c]["sum"].where(hq[c]["count"] == 3) for c in ("hk_hzmb", "hk_macau_ferry")})
    sec = p.drop_duplicates("period_end").set_index("period_end")[["mkt_mop"]].join(hq)
    for s in ("arr_total", "arr_mainland", "arr_overnight", "hotel_occupancy"):
        x = mon["dsec_" + s].copy()
        x["period_end"] = x.month_end + pd.offsets.QuarterEnd(0)
        g = x.groupby("period_end").value.agg(["sum", "count"])
        sec[s] = g["sum"].where(g["count"] == 3)
    sec.to_csv(os.path.join(HERE, "sector_quarterly.csv"))
    f3 = d[d.h == 3]
    print("features rows", len(d), "per horizon", len(f3))
    print(f3.groupby("company")[["y", "solo", "lag1", "peer_adj", "vip_gap", "dwiki_en", "dwiki_zh", "cotai_tilt"]].count().to_string())
    print("months of market data public, by horizon:")
    print(d.groupby("h").mkt_months.value_counts().unstack().fillna(0).astype(int).to_string())
    print("rivals already reported (h=1), mean by company:")
    print(d[d.h == 1].groupby("company").n_peers.mean().round(2).to_string())


if __name__ == "__main__":
    main()

"""Samyang Foods and APR: does Korea's export count of the product forecast the company's overseas sales?

Run:  .venv/Scripts/python -I studies/f_korea_exporters/analyse_consumer.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/f_korea_exporters/analyse_consumer.py                (scores the holdout once)

Reads panel_consumer.csv (build_panel.py; company figures read through Quartr, see write_reported_quartr.py),
customs_monthly.csv and data/comtrade*/ . Each company is judged on its own. Nothing is fitted.
The chip makers' test (analyse.py, panel.csv) is not touched.

Figure: year-on-year growth of quarterly overseas sales (%). Fixed before any results:
  simple forecasts   same growth as last quarter / same as a year ago; the harder one per company before the holdout
  solo               exports of the product in the quarter (won) x last quarter's ratio of sales to exports
  avg4               the same with the average ratio of the last four quarters
  drift              last quarter's ratio carried forward one quarter at its average quarterly trend over the last year
  export growth      growth of exports applied to last year's figure (the ratio a year ago)
  destination split  growth of exports to each destination, weighted by the company's own year-ago regional mix
                     (only to Q4 2025: the keyless source has no 2026 destinations)
  solo by script     solo using only months a script can get (Bank of Korea index, taken as public on the 28th)
  months public      customs detail for month m is taken as public on the 15th of m+1 (downloaded by hand)
  holdout            the last eight quarters (Q4 2024 to Q3 2026); named forecaster = solo for both companies,
                     because neither has 12 tested quarters before the holdout
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import deep_helpers as dh  # noqa: E402
from analyse import verdict  # noqa: E402  (the brief's rule, same code as the first test)

pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
NAMES = {"samyang": "Samyang Foods (overseas sales)", "apr": "APR Corp (overseas revenue)"}
HORIZONS = [60, 30, 14, 3]
SUF = "" if dh.SHOW_HOLDOUT else "_no_holdout"
# Samyang's sales by overseas sales company, KRW 100 million, 2024 Q1-Q4 (Q1 2025 deck,
# https://web.quartr.com/m/sources/s76076931720): the year-ago mix for the 2025 quarters.
SAMYANG_MIX = {"2024Q1": {"us": 750, "china": 927, "all": 2890}, "2024Q2": {"us": 976, "china": 942, "all": 3321},
               "2024Q3": {"us": 957, "china": 1153, "all": 3409}, "2024Q4": {"us": 1104, "china": 1089, "all": 3739}}


def qmonths(q):
    e = q.asfreq("M", "end")
    return [e - 2, e - 1, e]


def avail(months, pub_day, asof):
    return [m for m in months if (m + 1).start_time + pd.Timedelta(days=pub_day - 1) <= asof]


def dest_series(cm):
    """Monthly exports in won by destination: {product: DataFrame(us, china(+HK), japan, world)}."""
    out = {}
    for prod in ("noodles", "cosmetics"):
        w = cm[f"{prod}_usd_comtrade"] * cm.fx / 1000.0
        out[prod] = pd.DataFrame({"world": w, "us": w * cm[f"{prod}_us_share"], "china": w * cm[f"{prod}_china_share"]})
    jp = {}
    for f in sorted((HERE / "data" / "comtrade_cos").glob("*.json")):
        for r in json.loads(f.read_text(encoding="utf-8"))["data"]:
            if int(r["partnerCode"]) == 392 and r["cmdCode"] == "3304":
                jp[pd.Period(f.stem[:4] + "-" + f.stem[4:], "M")] = r["primaryValue"] / 1e6
    out["cosmetics"]["japan"] = pd.Series(jp).reindex(cm.index) * cm.fx / 1000.0
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cm = pd.read_csv(HERE / "customs_monthly.csv", dtype={"month": str})
    cm.index = pd.PeriodIndex([f"{m[:4]}-{m[4:]}" for m in cm["month"]], freq="M")
    dest = dest_series(cm)
    p = pd.read_csv(HERE / "panel_consumer.csv", parse_dates=["period_end", "release_date"])
    apr_mix = pd.read_csv(HERE / "apr_reported.csv", parse_dates=["period_end"])
    apr_mix["q"] = apr_mix.period_end.dt.to_period("Q")
    apr_mix = apr_mix.set_index("q")
    rows = []
    for co, g in p.groupby("company"):
        prod = g["product"].iloc[0]
        g = g.sort_values("period_end").assign(q=lambda d: d.period_end.dt.to_period("Q")).set_index("q")
        krw = cm[f"{prod}_krw_bn"]
        for q, r in g.iterrows():
            if pd.isna(r.growth) or pd.isna(g.ratio.get(q - 1)) or pd.isna(g.ratio.get(q - 4)):
                continue
            r1, r4 = g.ratio[q - 1], g.ratio[q - 4]

            def cust(asof, pub_day):
                ms = avail(qmonths(q), pub_day, asof)
                used = ms or avail([q.asfreq("M", "end") - k for k in range(3, 9)], pub_day, asof)[:3]
                cy = krw.reindex(used).sum(min_count=len(used)) / krw.reindex([m - 12 for m in used]).sum(min_count=len(used)) - 1
                return cy, len(ms)

            asof = r.release_date - pd.Timedelta(days=3)
            cy, nm = cust(asof, 15)
            cy_s, nm_s = cust(asof, 28)
            rec = {"company": co, "period_end": r.period_end.strftime("%Y-%m-%d"), "release_date": r.release_date, "actual": r.growth,
                   "last_growth": g.growth.get(q - 1, np.nan), "n_months": nm, "n_months_script": nm_s, "cust_yoy": cy * 100,
                   "ratio": r.ratio, "ratio_last": r1,
                   "solo": ((1 + cy) * r1 / r4 - 1) * 100,
                   "avg4": ((1 + cy) * np.mean([g.ratio[q - k] for k in range(1, 5)]) / r4 - 1) * 100,
                   "drift": ((1 + cy) * r1 * (r1 / g.ratio[q - 5]) ** 0.25 / r4 - 1) * 100 if pd.notna(g.ratio.get(q - 5)) else np.nan,
                   "export growth": cy * 100,
                   "solo by script": ((1 + cy_s) * r1 / r4 - 1) * 100,
                   "lead_hand": (r.release_date - ((q.asfreq("M", "end") + 1).start_time + pd.Timedelta(days=14))).days,
                   "lead_script": (r.release_date - ((q.asfreq("M", "end") + 1).start_time + pd.Timedelta(days=27))).days}
            for h in HORIZONS:
                c_h, n_h = cust(r.release_date - pd.Timedelta(days=h), 15)
                rec[f"solo_h{h}"], rec[f"months_h{h}"] = ((1 + c_h) * r1 / r4 - 1) * 100, n_h
            # destination split: year-ago regional mix x growth of exports to each destination
            ya = q - 4
            if co == "apr" and pd.notna(apr_mix.us.get(ya)):
                m = apr_mix.loc[ya]
                w = {"us": m.us, "japan": m.japan, "china": m.china + m.hongkong}
                w["rest"] = m.reported_value - sum(w.values())
            elif co == "samyang" and str(ya) in SAMYANG_MIX:
                m = SAMYANG_MIX[str(ya)]
                w = {"us": m["us"], "china": m["china"], "rest": m["all"] - m["us"] - m["china"]}
            else:
                w = None
            rec["destination split"] = np.nan
            if w:
                d = dest[prod]
                ms, ly = qmonths(q), [x - 12 for x in qmonths(q)]
                cur, old = d.reindex(ms).sum(min_count=3), d.reindex(ly).sum(min_count=3)
                named = [k for k in w if k != "rest"]
                gr = {k: cur[k] / old[k] for k in named}
                gr["rest"] = (cur["world"] - sum(cur[k] for k in named)) / (old["world"] - sum(old[k] for k in named))
                rec["destination split"] = (sum(w[k] * gr[k] for k in w) / sum(w.values()) - 1) * 100
            rows.append(rec)
    f = pd.DataFrame(rows)
    per = f.period_end
    test_all = sorted(per.unique())
    pre, hold = dh.split_holdout(test_all)
    in_pre, in_hold = per.isin(pre), per.isin(hold)
    shown = (in_pre | in_hold) if dh.SHOW_HOLDOUT else in_pre
    nc = dh.not_covid(per)
    zero = pd.Series(0.0, index=f.index)
    FC = ["solo", "avg4", "drift", "export growth", "destination split", "solo by script"]
    print(f"Tested quarters {test_all[0]} to {test_all[-1]}; holdout {hold[0]} to {hold[-1]}" + ("" if dh.SHOW_HOLDOUT else " (hidden)"))

    # ------------------------------------------------ does customs see the company?
    lim = hold[0] if not dh.SHOW_HOLDOUT else "2999"
    srows = []
    for co, g in p.groupby("company"):
        g = g[g.period_end.dt.strftime("%Y-%m-%d") < lim].sort_values("period_end")
        for label, gg in (("all", g), ("outside 2020-23", g[g.period_end.dt.year >= 2024])):
            if len(gg) < 5:
                continue
            lr = np.log(gg.ratio)
            cy = gg.customs_krw_bn / gg.customs_krw_bn.shift(4) - 1
            ry = gg.value_krw_bn / gg.value_krw_bn.shift(4) - 1
            srows.append({"company": co, "quarters": label, "n": len(gg), "ratio_median": round(gg.ratio.median(), 3),
                          "ratio_first": round(gg.ratio.iloc[0], 3), "ratio_last": round(gg.ratio.iloc[-1], 3),
                          "ratio_move_per_quarter_pct": round(float(lr.diff().abs().median() * 100), 1),
                          "ratio_drift_per_quarter_pct": round(float(lr.diff().mean() * 100), 1),
                          "ratio_change_over_a_year_pct_median": round(float((np.exp(lr.diff(4)) - 1).median() * 100), 1),
                          "company_growth_median_pct": round(float(ry.median() * 100), 1),
                          "exports_growth_median_pct": round(float(cy.median() * 100), 1),
                          "growth_change_per_quarter_pts": round(float((ry * 100).diff().abs().median()), 1),
                          "corr_yoy_growth": round(float(ry.corr(cy)), 2),
                          "corr_qoq_change": round(float(np.log(gg.value_krw_bn).diff().corr(np.log(gg.customs_krw_bn).diff())), 2),
                          "corr_change_in_yoy": round(float(ry.diff().corr(cy.diff())), 2)})
    sees = pd.DataFrame(srows)
    sees.to_csv(HERE / f"consumer_sees_company{SUF}.csv", index=False)
    print("\n=== Does customs see the company? (ratio = overseas sales / Korea's exports of the product, in won) ===")
    print(sees.T.to_string())

    # ------------------------------------------------ per company
    S, V = [], []
    for co in NAMES:
        cm_ = f.company == co
        last = f.last_growth
        base_rows = cm_ & in_pre & last.notna()
        nname, naive, nmiss = dh.harder_naive(f.actual, {"same growth as last quarter": last, "same as a year ago": zero}, base_rows)
        other = zero if nname.startswith("same growth") else last
        print(f"\n--- {NAMES[co]} ---")
        print(f"Tested: {int((cm_ & in_pre).sum())} before the holdout, {int((cm_ & in_hold).sum())} in it. Simple forecasts before the holdout "
              f"(average miss on {int(base_rows.sum())} quarters): {({k: round(v, 1) for k, v in nmiss.items()})} -> harder: {nname}")
        eras = {"before holdout": in_pre, "2023 (inside 2020-23)": shown & ~nc, "outside 2020-23": shown & nc, "all tested": shown}
        if dh.SHOW_HOLDOUT:
            eras["holdout"] = in_hold
        for name in FC:
            for era, em in eras.items():
                s = dh.score(f[name], f.actual, naive, cm_ & em)
                if s:
                    vs = dh.score(f[name], f.actual, f.solo, cm_ & em) or {}
                    S.append({"company": co, "forecaster": name, "era": era, **{k: s[k] for k in ("n", "wins", "avg_miss", "avg_miss_simple", "direction", "big_n", "big_wins")},
                              "n_v_solo": vs.get("n"), "wins_v_solo": vs.get("wins"), "avg_miss_v_solo_rows": vs.get("avg_miss"),
                              "avg_miss_solo_same_rows": vs.get("avg_miss_simple")})
        T = pd.DataFrame([r for r in S if r["company"] == co])
        T["cell"] = T.wins.astype(str) + "/" + T.n.astype(str) + ", " + T.avg_miss.astype(str) + " v " + T.avg_miss_simple.astype(str)
        print(T.pivot(index="forecaster", columns="era", values="cell").reindex(index=FC, columns=list(eras)).to_string())
        print("Against solo on the same quarters (wins, miss v solo's):")
        T["cell2"] = T.wins_v_solo.astype(str) + "/" + T.n_v_solo.astype(str) + ", " + T.avg_miss_v_solo_rows.astype(str) + " v " + T.avg_miss_solo_same_rows.astype(str)
        print(T[T.forecaster != "solo"].pivot(index="forecaster", columns="era", values="cell2").reindex(index=FC[1:], columns=list(eras)).to_string())
        # named forecaster: solo (fewer than 12 tested quarters before the holdout)
        a = dh.score(f.solo, f.actual, naive, cm_ & shown)
        e = dh.score(f.solo, f.actual, naive, cm_ & shown & nc) or {"n": 0, "wins": 0, "avg_miss": np.nan, "avg_miss_simple": np.nan}
        hh = (dh.score(f.solo, f.actual, naive, cm_ & in_hold) if dh.SHOW_HOLDOUT else None) or {"n": 0, "wins": 0, "avg_miss": np.nan, "avg_miss_simple": np.nan, "direction": np.nan, "big_n": 0, "big_wins": 0}
        oth = dh.score(f.solo, f.actual, other, cm_ & shown)
        lead = f[cm_ & shown]
        V.append({"company": co, "name": NAMES[co], "named": "solo", "simple_forecast": nname, "tested": a["n"], "wins": a["wins"], "miss": a["avg_miss"],
                  "miss_simple": a["avg_miss_simple"], "direction": a["direction"], "big_n": a["big_n"], "big_wins": a["big_wins"],
                  "ex_n": e["n"], "ex_wins": e["wins"], "ex_miss": e["avg_miss"], "ex_miss_simple": e["avg_miss_simple"],
                  "hold_n": hh["n"], "hold_wins": hh["wins"], "hold_miss": hh["avg_miss"], "hold_miss_simple": hh["avg_miss_simple"],
                  "hold_direction": hh["direction"], "hold_big_n": hh["big_n"], "hold_big_wins": hh["big_wins"],
                  "wins_v_other_simple": oth["wins"] if oth else np.nan, "miss_other_simple": oth["avg_miss_simple"] if oth else np.nan,
                  "lead_hand_median": lead.lead_hand.median(), "lead_hand_min": lead.lead_hand.min(),
                  "lead_script_median": lead.lead_script.median(), "lead_script_min": lead.lead_script.min(),
                  "months_public_script": round(float(lead.n_months_script.mean()), 2),
                  "verdict_by_rule": verdict(a["n"], a["wins"], a["avg_miss"], a["avg_miss_simple"], e["n"], e["wins"], e["avg_miss"], e["avg_miss_simple"],
                                             hh["n"], hh["wins"], hh["avg_miss"], hh["avg_miss_simple"])})
        print("Timeline, solo (average miss; months of the quarter public):",
              {h: (round(float((f[f"solo_h{h}"] - f.actual)[cm_ & shown].abs().mean()), 1), round(float(f[f"months_h{h}"][cm_ & shown].mean()), 1)) for h in HORIZONS})
        print(f[cm_ & shown][["period_end", "actual", "last_growth", "cust_yoy", "ratio_last", "ratio"] + FC + ["n_months", "n_months_script", "lead_hand", "lead_script"]].round(2).to_string(index=False))
    dh.frozen_choices(target="year-on-year growth of quarterly overseas sales, each company on its own",
                      named_full_lead="solo (exports x last quarter's ratio) for both: fewer than 12 tested quarters before the holdout",
                      holdout=f"{hold[0]} to {hold[-1]}", note="Samyang's holdout quarters from Q2 2025 were already scored once with solo in the first test, for information; "
                      "any other forecaster on those quarters is not counted", versions="6 forecasters x 2 companies, 2 simple forecasts")
    Vd = pd.DataFrame(V)
    print("\n=== Named forecaster (solo) ===")
    print(Vd.drop(columns=["name"]).T.to_string())
    pd.DataFrame(S).to_csv(HERE / f"consumer_summary{SUF}.csv", index=False)
    Vd.to_csv(HERE / f"consumer_verdicts{SUF}.csv", index=False)
    f[shown].round(3).to_csv(HERE / f"consumer_forecasts{SUF}.csv", index=False)


if __name__ == "__main__":
    main()

"""Mowi and Remy Cointreau only: 'does it see the company' check and no-fit forecasters, scored against the simple forecast.

Run:  .venv/Scripts/python -I studies/f_europe_exporters/analyse_mowi_remy.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/f_europe_exporters/analyse_mowi_remy.py                (scores the holdout once)

Reads mowi_reported.csv, remy_reported.csv (company figures typed from Quartr pages) and customs_sub.csv (free signals
with the date each reading became public, built by build_panel.py). ASML, Ferrari and Novo are not touched.

For each quarter, as things stood 3 days before the release:
  est        the signal readings of the quarter already public, averaged and scaled to the whole quarter
  solo       est x (company figure / full-quarter signal) for the latest quarter both were known
  avg4       est x the average of the last four such ratios
  sig growth growth of est on the full signal of the same quarter a year before, applied to last year's company figure
Growth is against the same quarter a year earlier (the year-ago figure printed beside it where that was read).
Simple forecasts: 'same as a year ago' (growth 0) and 'same growth as last quarter'; the harder one before the holdout is used.
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SHOW = "--no-holdout" not in sys.argv
H = 3
NOVA = pd.to_datetime(["2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"])
# frozen before the single holdout run (see the 'frozen choices' block)
NAMED = {"mowi": "avg4", "mowi_norway": "solo", "remy": "avg4"}   # avg4 beat solo on both views by over 5% before the holdout (Mowi total, Remy)
FORECASTERS = {"mowi": {"solo": ("main", "prev"), "avg4": ("main", "avg4"), "sig growth": ("main", "growth")},
               "mowi_norway": {"solo": ("main", "prev"), "avg4": ("main", "avg4"), "sig growth": ("main", "growth")},
               "remy": {"solo": ("main", "prev"), "avg4": ("main", "avg4"), "sig growth": ("main", "growth"),
                        "litres solo": ("price", "prev"), "litres growth": ("price", "growth"),
                        "US+China+HK+Singapore solo": ("dest", "prev")}}


def n_in_quarter(co, qe):
    if co == "remy":
        return 3
    days = pd.date_range(pd.Timestamp(qe.year, qe.month - 2, 1), qe)
    return int((days.day_of_week == 3).sum())          # weeks are assigned to a quarter by their Thursday


def load(co):
    if co.startswith("mowi"):
        r = pd.read_csv(HERE / "mowi_reported.csv", parse_dates=["period_end", "release_date"])
        if co == "mowi_norway":
            r = r.assign(reported_value=r.norway_harvest, yearago_same_filing=np.nan)
    else:
        r = pd.read_csv(HERE / "remy_reported.csv", parse_dates=["period_end", "release_date"])
    r = r.dropna(subset=["reported_value"]).sort_values("period_end").set_index("period_end")
    first = r.reported_value.reindex(r.index - pd.DateOffset(years=1) + pd.offsets.QuarterEnd(0)).values
    r["ya"] = pd.to_numeric(r.yearago_same_filing, errors="coerce").fillna(pd.Series(first, index=r.index))
    r["growth"] = (r.reported_value / r.ya - 1) * 100
    return r


def run(co, S):
    r = load(co)
    s = S[S.company == ("mowi" if co.startswith("mowi") else co)]
    ser = {k: g.sort_values("sub") for k, g in s.groupby("series")}
    full = {k: g.groupby("quarter_end").agg(v=("value", "sum"), n=("value", "size"), done=("public_date", "max")) for k, g in ser.items()}
    rows = []
    for qe, x in r.iterrows():
        asof = x.release_date - pd.Timedelta(days=H)
        out = {"period_end": qe, "release": x.release_date, "actual": x.growth, "value": x.reported_value}
        prev_q = qe - pd.offsets.QuarterEnd(1)
        out["simple_last"] = r.growth.get(prev_q, np.nan) if prev_q in r.index and r.release_date[prev_q] <= asof else np.nan
        out["simple_zero"] = 0.0
        ya_q = qe - pd.DateOffset(years=1) + pd.offsets.QuarterEnd(0)
        nq = n_in_quarter(co, qe)
        for k, g in ser.items():
            if k == "price" and co.startswith("mowi"):
                continue
            pub = g[(g.quarter_end == qe) & (g.public_date <= asof)]
            est = pub.value.mean() * nq if len(pub) else np.nan
            known = [q for q in r.index if q < qe and q in full[k].index and full[k].n[q] >= n_in_quarter(co, q) - 1
                     and max(r.release_date[q], full[k].done[q]) <= asof]
            ratios = [r.reported_value[q] / full[k].v[q] for q in known]
            if k == "main":
                out.update(n_public=len(pub), n_total=nq, signal_complete=full[k].done.get(qe, pd.NaT), last_used=pub.public_date.max() if len(pub) else pd.NaT,
                           full_main=full[k].v.get(qe, np.nan), n_ratios=len(ratios))
            if len(ratios) and pd.notna(est) and pd.notna(x.ya):
                out[f"{k}|prev"] = (est * ratios[-1] / x.ya - 1) * 100
                if len(ratios) >= 4:
                    out[f"{k}|avg4"] = (est * np.mean(ratios[-4:]) / x.ya - 1) * 100
            if pd.notna(est) and ya_q in full[k].index:
                out[f"{k}|growth"] = (est / full[k].v[ya_q] - 1) * 100
        rows.append(out)
    F = pd.DataFrame(rows).set_index("period_end")
    for name, (k, how) in FORECASTERS[co].items():
        F[name] = F.get(f"{k}|{how}")
    return r, F


def score(f, s, a):
    m = f.notna() & s.notna() & a.notna()
    if m.sum() == 0:
        return None
    f, s, a = f[m], s[m], a[m]
    ef, es = (f - a).abs(), (s - a).abs()
    move = (a - s).abs()
    big = move >= move.quantile(2 / 3)
    side = np.sign(f - s) == np.sign(a - s)
    return {"n": int(m.sum()), "wins": int((ef < es).sum()), "miss": round(ef.mean(), 1), "miss_simple": round(es.mean(), 1), "direction_pct": round(side.mean() * 100),
            "big_n": int(big.sum()), "big_wins": int((ef < es)[big].sum()), "big_miss": round(ef[big].mean(), 1), "big_miss_simple": round(es[big].mean(), 1)}


def sees(co, r, F, mask, tag):
    d = F[mask & F.full_main.notna()]
    ratio = d.value / d.full_main
    mv = (ratio / ratio.shift(1) - 1).abs() * 100
    mv4 = (ratio / ratio.shift(4) - 1).abs() * 100
    sg = (d.full_main / d.full_main.shift(4) - 1) * 100
    cg = (d.value / d.value.shift(4) - 1) * 100
    dq_c, dq_s = np.log(d.value).diff(), np.log(d.full_main).diff()
    print(f"  [{tag}] {len(d)} quarters; ratio median {ratio.median():.3f}; first four {ratio.iloc[:4].mean():.3f} -> last four {ratio.iloc[-4:].mean():.3f}; "
          f"min {ratio.min():.3f} max {ratio.max():.3f}; moves per quarter (median) {mv.median():.1f}%; against the same quarter a year before {mv4.median():.1f}%; "
          f"growth correlation year on year {cg.corr(sg):.2f}; change correlation quarter on quarter {dq_c.corr(dq_s):.2f}")
    return {"company": co, "view": tag, "quarters": len(d), "ratio_median": round(ratio.median(), 3), "ratio_first4": round(ratio.iloc[:4].mean(), 3),
            "ratio_last4": round(ratio.iloc[-4:].mean(), 3), "ratio_move_q_pct": round(mv.median(), 1), "ratio_move_yoy_pct": round(mv4.median(), 1),
            "corr_yoy": round(cg.corr(sg), 2), "corr_qoq": round(dq_c.corr(dq_s), 2)}


def main():
    S = pd.read_csv(HERE / "customs_sub.csv", parse_dates=["quarter_end", "public_date"])
    summ, seen, fc = [], [], []
    for co in ("mowi", "mowi_norway", "remy"):
        r, F = run(co, S)
        names = list(FORECASTERS[co])
        tested = F[names[:3]].notna().all(axis=1) & F.actual.notna() & F.simple_last.notna()
        per = F.index[tested]
        hold = per[-8:]
        in_hold = F.index.isin(hold)
        pre = tested & ~in_hold & (F.index < hold[0])
        nc = ~((F.index.year >= 2020) & (F.index.year <= 2023))
        print("\n" + "=" * 110 + f"\n{co}: {len(r)} quarters of company figures {r.index[0].date()} to {r.index[-1].date()}; tested {int(tested.sum())} "
              f"({per[0].date()} to {per[-1].date()}); holdout {hold[0].date()} to {hold[-1].date()}; before the holdout {int(pre.sum())} ({int((pre & nc).sum())} outside 2020-23)")
        print("Does the signal see the company?")
        seen.append(sees(co, r, F, F.index < hold[0], "before holdout"))
        if SHOW:
            seen.append(sees(co, r, F, F.index.notna(), "all"))
        miss = {k: (F[k] - F.actual).abs()[pre].mean() for k in ("simple_zero", "simple_last")}
        harder = min(miss, key=miss.get)
        other = "simple_last" if harder == "simple_zero" else "simple_zero"
        print("Simple forecasts before the holdout, average miss:", {k: round(v, 1) for k, v in miss.items()}, "-> harder:", harder)
        eras = {"before holdout": pre, "before holdout, outside 2020-23": pre & nc, "before holdout, 2020-23": pre & ~nc}
        if SHOW:
            eras.update({"all tested": tested, "outside 2020-23": tested & nc, "holdout": tested & in_hold})
            if co.startswith("mowi"):
                eras.update({"holdout without Nova Sea quarters": tested & in_hold & ~F.index.isin(NOVA), "all tested without Nova Sea quarters": tested & ~F.index.isin(NOVA),
                             "outside 2020-23 without Nova Sea quarters": tested & nc & ~F.index.isin(NOVA)})
        print("Cell: wins v simple / quarters, miss v simple's; direction %; big moves wins/n (miss v simple); | v the other simple forecast wins, its miss")
        for name in names:
            for era, m in eras.items():
                a = score(F[name][m & tested], F[harder][m & tested], F.actual[m & tested])
                if a is None:
                    continue
                o = score(F[name][m & tested], F[other][m & tested], F.actual[m & tested])
                b = score(F[name][m & tested], F["solo"][m & tested], F.actual[m & tested]) if name != "solo" else None
                summ.append({"company": co, "forecaster": name, "named": NAMED[co] == name, "era": era, "simple": harder, **a, "wins_v_other_simple": o["wins"],
                             "miss_other_simple": o["miss_simple"], "wins_v_solo": b["wins"] if b else ""})
                print(f"  {name:28s} {era:42s} {a['wins']:2d}/{a['n']:2d}  {a['miss']:5.1f} v {a['miss_simple']:5.1f}; dir {a['direction_pct']:3d}%; big {a['big_wins']}/{a['big_n']} "
                      f"({a['big_miss']} v {a['big_miss_simple']}) | {o['wins']}/{o['n']}, {o['miss_simple']}")
        rank = pd.DataFrame({n: {"all": (F[n] - F.actual).abs()[pre].mean(), "outside": (F[n] - F.actual).abs()[pre & nc].mean()} for n in names}).T
        rank["avg"] = rank.mean(axis=1)
        print("Ranking before the holdout (average miss on both views):\n" + rank.round(1).sort_values("avg").to_string())
        print(f"FROZEN CHOICES for {co}: target = reported figure growth on a year earlier; signal as of {H} days before the release; named forecaster = {NAMED[co]} "
              f"(no fitting, no settings); simple forecast = {harder}; holdout = {hold[0].date()} to {hold[-1].date()}")
        d = F[tested]
        lead_done = (d.release - d.signal_complete).dt.days
        lead_used = (d.release - d.last_used).dt.days
        print(f"Readings public {H} days before the release: average {d.n_public.mean():.2f} of {d.n_total.mean():.1f}. Days from the last reading used to the release: "
              f"median {lead_used.median():.0f}, min {lead_used.min():.0f}. Days from the whole quarter's signal being public to the release: median {lead_done.median():.0f}, min {lead_done.min():.0f}")
        if co.startswith("mowi"):
            tu = d.index + pd.Timedelta(days=19)
            lt = (tu - d.signal_complete).dt.days
            print(f"Against a trading update assumed 19 days after quarter end (only the 19 Oct 2026 date is known): whole-quarter signal public a median {lt.median():.0f} days before "
                  f"(min {lt.min():.0f}, max {lt.max():.0f}); quarters where it would be complete at least 1 day before: {(lt >= 1).sum()}/{len(lt)}")
        keep = F[tested & (pd.Series(True, index=F.index) if SHOW else F.index < hold[0])]
        fc.append(keep[["release", "value", "actual", "simple_zero", "simple_last", "n_public", "n_total"] + names].assign(company=co).round(2).reset_index())
    pd.DataFrame(summ).to_csv(HERE / ("mowi_remy_summary.csv" if SHOW else "mowi_remy_summary_no_holdout.csv"), index=False)
    pd.DataFrame(seen).to_csv(HERE / "mowi_remy_sees_company.csv", index=False)
    pd.concat(fc).to_csv(HERE / ("mowi_remy_forecasts.csv" if SHOW else "mowi_remy_forecasts_no_holdout.csv"), index=False, date_format="%Y-%m-%d")


if __name__ == "__main__":
    main()

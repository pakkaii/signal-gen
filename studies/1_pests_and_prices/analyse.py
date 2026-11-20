"""Study 1: do pest and disease detections move commodity prices?

Reads studies/1_pests_and_prices/data/ (filled by get_data.py) and prints results.
    .venv/Scripts/python -I studies/1_pests_and_prices/analyse.py

Part A (one-day test): US bird flu in commercial table-egg layer flocks vs US retail egg price.
Part B (extra): first African swine fever findings by country vs the global pork (US hog) price.

Price change convention: for an event in month m, the h-month change runs from the
monthly average price of month m-1 (before the event) to month m-1+h. h = 1, 3, 6.
All changes are log changes, shown as percent.
"""
import pathlib
import zipfile

import numpy as np
import pandas as pd
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
RNG = np.random.default_rng(12345)
HORIZONS = (1, 3, 6)
N_PERM = 20000
BASE_START = pd.Period("2000-01", "M")
COVID = (2020, 2023)  # years dropped in the "without 2020-2023" runs


def pct(x):
    return 100 * (np.exp(x) - 1)


def load_fred(name):
    d = pd.read_csv(DATA / name)
    d.columns = ["date", "value"]
    d["value"] = pd.to_numeric(d["value"], errors="coerce")
    s = d.set_index(pd.PeriodIndex(pd.to_datetime(d["date"]), freq="M"))["value"]
    return np.log(s)


def fwd_change(logp, h):
    """r_h indexed by event month m: log P[m-1+h] - log P[m-1]."""
    r = logp.shift(-(h - 1)) - logp.shift(1)
    return r


def seasonal_means(r, start, end):
    sub = r[(r.index >= start) & (r.index <= end)].dropna()
    return sub.groupby(sub.index.month).mean()


def event_test(logp, events, label, drop_covid=False, last_base_end=None):
    """Compare event-window price changes with all other windows of the same length."""
    events = pd.PeriodIndex(sorted(set(events)), freq="M")
    rows = []
    for h in HORIZONS:
        r = fwd_change(logp, h)
        seas = seasonal_means(r, BASE_START, pd.Period("2019-12", "M"))
        pool = r[(r.index >= BASE_START)].dropna()
        ev = events[events.isin(pool.index)]
        if drop_covid:
            ev = ev[(ev.year < COVID[0]) | (ev.year > COVID[1])]
            pool = pool[(pool.index.year < COVID[0]) | (pool.index.year > COVID[1])]
        base = pool[~pool.index.isin(ev)]
        e = pool.loc[ev]
        if len(e) == 0:
            continue
        # one-sided permutation p-values: random sets of the same size from the non-event windows
        draws = np.array([RNG.choice(base.values, len(e), replace=False).mean() for _ in range(N_PERM)])
        draws_abs = np.array([np.abs(RNG.choice(base.values, len(e), replace=False)).mean() for _ in range(N_PERM)])
        p_up = (draws >= e.mean()).mean()
        p_abs = (draws_abs >= np.abs(e).mean()).mean()
        # Clustering-safe check: slide the whole event calendar by k months (k = 1..N-1, wrapping round).
        # This keeps the events' bunching (bird flu comes in waves), so it is a fairer test than random months.
        full = r[r.index >= BASE_START].copy()
        if drop_covid:
            full[(full.index.year >= COVID[0]) & (full.index.year <= COVID[1])] = np.nan
        arr = full.values
        pos = np.array([full.index.get_loc(m) for m in ev])
        n = len(arr)
        sh_mean, sh_abs = [], []
        for k in range(1, n):
            v = arr[(pos + k) % n]
            v = v[~np.isnan(v)]
            if len(v):
                sh_mean.append(v.mean())
                sh_abs.append(np.abs(v).mean())
        p_shift_up = (np.array(sh_mean) >= e.mean()).mean()
        p_shift_abs = (np.array(sh_abs) >= np.abs(e).mean()).mean()
        e_adj = e - seas.reindex(e.index.month).values
        base_adj = base - seas.reindex(base.index.month).values
        rows.append({
            "set": label, "h": h, "n_events": len(e), "n_other": len(base),
            "event_mean_%": pct(e.mean()), "event_median_%": pct(e.median()),
            "other_mean_%": pct(base.mean()),
            "event_mean_seas_adj_%": pct(e_adj.mean()), "other_mean_seas_adj_%": pct(base_adj.mean()),
            "share_events_up": (e > 0).mean(), "share_other_up": (base > 0).mean(),
            "event_mean_abs_%": 100 * np.abs(e).mean(), "other_mean_abs_%": 100 * np.abs(base).mean(),
            "p_bigger_rise": p_up, "p_bigger_move": p_abs,
            "p_rise_shift": p_shift_up, "p_move_shift": p_shift_abs,
        })
    return pd.DataFrame(rows)


def show(df, cols=None):
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.float_format", "{:.2f}".format):
        print((df[cols] if cols else df).to_string(index=False))


# ----------------------------------------------------------------------------------------------
# Part A: bird flu in layer flocks vs US egg prices
# ----------------------------------------------------------------------------------------------
def load_aphis():
    d = pd.read_csv(DATA / "aphis_hpai_detections_crosstab.csv", sep="\t", encoding="utf-16", header=1, dtype=str)
    num_cols = d.columns[5:]
    birds = d[num_cols].apply(lambda c: pd.to_numeric(c.str.replace(",", ""), errors="coerce")).sum(axis=1)
    out = pd.DataFrame({
        "date": pd.to_datetime(d["Confirmed Diagnosis"], format="%d-%b-%Y"),
        "state": d["State"], "production": d["Production"], "birds": birds,
    })
    return out


def part_a():
    print("=" * 100)
    print("PART A. Bird flu (HPAI) in US commercial table-egg layer flocks vs US retail egg price")
    print("=" * 100)
    logp = load_fred("fred_APU0000708111_eggs.csv")
    print(f"Egg price (FRED APU0000708111): {logp.dropna().index.min()} to {logp.dropna().index.max()}, "
          f"missing months: {[str(p) for p in logp[logp.isna()].index]}")
    a = load_aphis()
    print(f"APHIS detections: {len(a)} flocks, {a.date.min().date()} to {a.date.max().date()}")
    lay = a[a.production == "Commercial Table Egg Layer"].copy()
    lay["m"] = lay.date.dt.to_period("M")
    print(f"Commercial table-egg layer detections: {len(lay)}, birds affected {lay.birds.sum()/1e6:.1f} million")

    last_price = logp.dropna().index.max()
    months = pd.period_range("2021-11", last_price, freq="M")
    monthly = lay.groupby("m").agg(flocks=("birds", "size"), layers_m=("birds", lambda x: x.sum() / 1e6))
    monthly = monthly.reindex(months, fill_value=0)

    # Event set 1: the start of each wave = a month with a layer detection after 3+ months with none
    has = monthly.flocks > 0
    starts = [m for m in months[3:] if has[m] and not has[m - 1] and not has[m - 2] and not has[m - 3]]
    # Event set 2: every month losing 5 million or more layers
    big = list(monthly.index[monthly.layers_m >= 5])
    # Event set 3: every month with any layer detection
    anym = list(monthly.index[has])

    tab = monthly.copy()
    tab["egg_$"] = np.exp(logp.reindex(months)).round(2)
    tab["wave_start"] = tab.index.isin(starts)
    print("\nMonthly layer losses (millions of birds) and egg price, months with any detection or wave start:")
    show(tab[(tab.flocks > 0)].reset_index(names="month"))

    res = pd.concat([
        event_test(logp, starts, "wave starts"),
        event_test(logp, big, ">=5M layers lost"),
        event_test(logp, anym, "any layer detection"),
        event_test(logp, starts, "wave starts, no 2020-23", drop_covid=True),
        event_test(logp, big, ">=5M lost, no 2020-23", drop_covid=True),
        event_test(logp, anym, "any detection, no 2020-23", drop_covid=True),
    ])
    print("\nEvent windows vs all other windows since 2000 (log changes shown as %):")
    show(res, ["set", "h", "n_events", "n_other", "event_mean_%", "event_median_%", "other_mean_%",
               "event_mean_seas_adj_%", "share_events_up", "share_other_up", "p_bigger_rise", "p_rise_shift"])
    print("\nSize of move regardless of direction:")
    show(res, ["set", "h", "event_mean_abs_%", "other_mean_abs_%", "p_bigger_move", "p_move_shift"])

    # Dose-response: do bigger losses go with bigger price rises? 2022-02 onward.
    print("\nDose-response: layers lost in month m (millions) vs egg price change from m-1 to m-1+h")
    rows = []
    for drop in (False, True):
        for h in HORIZONS:
            r = fwd_change(logp, h).reindex(months[3:]).dropna()
            x = monthly.layers_m.reindex(r.index)
            if drop:
                keep = (r.index.year < COVID[0]) | (r.index.year > COVID[1])
                r, x = r[keep], x[keep]
            pr = stats.pearsonr(x, r)
            sp = stats.spearmanr(x, r)
            slope = np.polyfit(x, r, 1)[0]
            rows.append({"period": "2024-26 only" if drop else "2022-26", "h": h, "n_months": len(r),
                         "pearson_r": pr.statistic, "pearson_p": pr.pvalue,
                         "spearman_rho": sp.statistic, "spearman_p": sp.pvalue,
                         "%_per_1M_layers": 100 * slope})
    show(pd.DataFrame(rows))

    # 2014-15 wave: no dated list was available keylessly, so only the price path is shown.
    print("\n2015 price path (2014-15 wave; CRS report R44114: last new case 17 Jun 2015, 38.4M hens lost):")
    p15 = np.exp(logp[pd.Period("2015-01", "M"):pd.Period("2015-12", "M")]).round(3)
    print(" ".join(f"{k}:{v}" for k, v in p15.items()))
    r = fwd_change(logp, 3)
    pool = r[(r.index >= BASE_START)].dropna()
    for m in ("2015-05", "2015-06"):
        v = r[pd.Period(m, "M")]
        print(f"  3-month change starting {m}: {pct(v):.1f}%  (percentile among all windows since 2000: "
              f"{100 * (pool < v).mean():.1f})")
    return res


# ----------------------------------------------------------------------------------------------
# Part B: African swine fever first findings vs global pork price
# ----------------------------------------------------------------------------------------------
def part_b():
    print("\n" + "=" * 100)
    print("PART B. African swine fever first findings by country vs global pork price (FRED PPORKUSDM)")
    print("=" * 100)
    logp = load_fred("fred_PPORKUSDM_pork.csv")
    print(f"Pork price: {logp.dropna().index.min()} to {logp.dropna().index.max()}")
    ev = pd.read_csv(HERE / "asf_events.csv", dtype=str)
    ev["m"] = pd.PeriodIndex(ev.month, freq="M")

    z = zipfile.ZipFile(DATA / "psd_livestock_csv.zip")
    psd = pd.read_csv(z.open("psd_livestock.csv"))
    psd = psd[(psd.Commodity_Description == "Meat, Swine") & (psd.Unit_Description == "(1000 MT CWE)")]
    shares = []
    for _, e in ev.iterrows():
        yr = e.m.year - 1  # last full year before the event
        out = {"month": str(e.m), "country": e.country}
        for attr, key in (("Production", "prod"), ("Exports", "exp"), ("Imports", "imp")):
            w = psd[(psd.Attribute_Description == attr) & (psd.Market_Year == yr)]
            tot = w.Value.sum()
            val = w[w.Country_Name == e.psd_name].Value.sum() if isinstance(e.psd_name, str) else 0.0
            out[f"{key}_share_%"] = 100 * val / tot if tot else np.nan
        shares.append(out)
    shares = pd.DataFrame(shares)
    for h in HORIZONS:
        r = fwd_change(logp, h)
        shares[f"chg_{h}m_%"] = [pct(r.get(pd.Period(m, "M"), np.nan)) for m in shares.month]
    print("\nEvents, PSD share of world pork (year before event; Germany = whole EU in PSD), and price change:")
    show(shares)

    big = ev[ev.country.isin(["China", "Germany"])].m
    small = ev[~ev.country.isin(["China", "Germany"])].m
    res = pd.concat([
        event_test(logp, ev.m, "all first findings"),
        event_test(logp, small, "small countries only"),
        event_test(logp, ev.m, "all, no 2020-23", drop_covid=True),
    ])
    print("\nEvent windows vs all other windows since 2000:")
    show(res, ["set", "h", "n_events", "n_other", "event_mean_%", "event_median_%", "other_mean_%",
               "event_mean_seas_adj_%", "share_events_up", "share_other_up", "p_bigger_rise", "p_rise_shift"])
    print("\nSize of move regardless of direction:")
    show(res, ["set", "h", "event_mean_abs_%", "other_mean_abs_%", "p_bigger_move", "p_move_shift"])
    for h in HORIZONS:
        r = fwd_change(logp, h)
        pool = r[r.index >= BASE_START].dropna()
        for m, c in ((pd.Period("2018-08", "M"), "China"), (pd.Period("2020-09", "M"), "Germany")):
            print(f"  {c} {m} h={h}: change {pct(r[m]):.1f}%, percentile among all windows since 2000 "
                  f"{100 * (pool < r[m]).mean():.0f}")
    return res


if __name__ == "__main__":
    part_a()
    part_b()

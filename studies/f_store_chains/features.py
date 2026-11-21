"""Inputs for the store-and-restaurant-chain deep test, built so that every value uses only
data public at a cut-off date (the day before the company's release, or N days before it).

Run on its own to write features.csv:
  .venv/Scripts/python -I studies/f_store_chains/features.py

Every input is first a LEVEL: a year-on-year change measured over the company's own fiscal
quarter, as far as the quarter was visible at the cut-off. The model input is the CHANGE in
that level from the company's previous quarter, because the target is the change in revenue
growth from the previous quarter.

  wiki     log of median daily Wikipedia views of the brand article(s) over the quarter, minus the
           same a year earlier (x100, so roughly percent). The median ignores one-day news spikes.
  tranco   minus log10 of the web-domain rank, measured against the median panel domain of the same
           month (monthly samples in the quarter), minus the same twelve months earlier.
           Positive = the site climbed the ranking relative to the other chains.
  hire     log of the Indeed sector job-postings index (retail, or food preparation and
           service) over the quarter, minus a year earlier (x100).
  store    All The Places store-finder count at the quarter end against a year earlier (percent).
  census   Census advance retail sales of the matching kind of business: the months of the
           quarter published by the cut-off, against the same months a year earlier (percent).
  gas      US regular gasoline price over the quarter against a year earlier (percent); fuel sellers only.
  lag1     the company's own change in growth last quarter.   lag4: the same a year ago (growth
           that jumped a year ago tends to fall back now: the "base effect").
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from companies import COMPANIES   # noqa: E402

DATA = HERE / "data"
STORE = HERE.parent / "store_counts" / "data"
CENSUS_PUB_DAY = 17          # advance retail sales for a month are out by about the 17th of the next month
HIRE_LAG = 10                # days before an Indeed index day is on GitHub
SECTOR = {"retail": "Retail", "fuel": "Retail", "restaurant": "Food Preparation & Service"}
ALT = ["wiki", "tranco", "hire", "store"]


# ---------------------------------------------------------------- loading
def load_panel():
    p = pd.read_csv(HERE / "panel.csv", keep_default_na=False, na_values=[""])
    p = p.sort_values(["company", "period_end"]).reset_index(drop=True)
    pe = pd.to_datetime(p["period_end"])
    g = p.groupby("company")
    gap = (pe - g["period_end"].shift(1).pipe(pd.to_datetime)).dt.days
    ok1 = gap.between(75, 125)
    p["prev_growth"] = g["yoy_growth_pct"].shift(1).where(ok1)
    p["prev_start"] = g["period_start"].shift(1).where(ok1)
    p["prev_end"] = g["period_end"].shift(1).where(ok1)
    gap4 = (pe - g["period_end"].shift(4).pipe(pd.to_datetime)).dt.days
    p["year_ago_growth"] = g["yoy_growth_pct"].shift(4).where(gap4.between(350, 380))
    p["dy"] = p["yoy_growth_pct"] - p["prev_growth"]
    # quarters where a purchase or an accounting change moved reported revenue: not forecast, not trained on
    sc = pd.read_csv(HERE / "scope_changes.csv")
    p["scope_change"] = False
    for _, r in sc.iterrows():
        p.loc[(p["company"] == r["company"]) & (p["period_end"] >= r["first_period_end"]) & (p["period_end"] <= r["last_period_end"]), "scope_change"] = True
    p["dy_clean"] = p["dy"].where(~p["scope_change"])
    g = p.groupby("company")
    p["lag1"] = g["dy_clean"].shift(1).where(ok1)
    p["lag4"] = g["dy_clean"].shift(4).where(gap4.between(350, 380))
    # calendar bucket: the calendar quarter end nearest the fiscal quarter end (the walk-forward clock)
    qe = pe.dt.to_period("Q").dt.end_time.dt.normalize()
    prev_qe = (pe.dt.to_period("Q") - 1).dt.end_time.dt.normalize()
    p["bucket"] = np.where((pe - prev_qe).dt.days < (qe - pe).dt.days, prev_qe.dt.strftime("%Y-%m-%d"), qe.dt.strftime("%Y-%m-%d"))
    p["type"] = p["company"].map(lambda t: COMPANIES[t][1])
    return p


def load():
    src = {}
    # Wikipedia: daily views per company (titles summed)
    wiki = {}
    for t, row in COMPANIES.items():
        parts = []
        for f in sorted((DATA / "wiki").glob(f"{t}__*.csv")):
            s = pd.read_csv(f, parse_dates=["date"]).set_index("date")["views"]
            parts.append(s)
        if parts:
            df = pd.concat(parts, axis=1, sort=True)
            wiki[t] = df.sum(axis=1, min_count=1).asfreq("D")
    src["wiki"] = wiki
    # Tranco: month -> domain -> -log10(rank)
    rows = [pd.read_csv(f) for f in sorted((DATA / "tranco").glob("*.csv"))]
    if rows:
        tr = pd.concat(rows)
        tr["month"] = pd.to_datetime(tr["list_date"]).dt.to_period("M")
        tr["list_date"] = pd.to_datetime(tr["list_date"])
        v = -np.log10(tr.pivot_table(index="month", columns="domain", values="rank"))
        # The list's make-up changed several times (Quantcast and Alexa dropped, Chrome and Cloudflare data
        # added), which moved every retail site's rank at once (most fell two- to eight-fold between 2020
        # and 2021). Each domain is therefore measured against the median panel domain of the same month.
        main = [row[4] for row in COMPANIES.values() if row[4] in v.columns]
        src["tranco"] = v.sub(v[main].median(axis=1), axis=0)
        src["tranco_dates"] = tr.groupby("month")["list_date"].first()
    else:
        src["tranco"], src["tranco_dates"] = pd.DataFrame(), pd.Series(dtype="datetime64[ns]")
    # Indeed sector index (total postings)
    h = pd.read_csv(DATA / "indeed_job_postings_by_sector_US.csv", parse_dates=["date"])
    h = h[h["variable"] == "total postings"].pivot_table(index="date", columns="display_name", values="indeed_job_postings_index")
    src["hire"] = h[["Retail", "Food Preparation & Service"]].asfreq("D")
    # Census advance retail sales (seasonally adjusted block), month -> value
    cen = {}
    for f in (DATA / "census").glob("adv*.txt"):
        vals = {}
        for line in f.read_text().splitlines():
            if "SEASONAL FACTORS" in line:
                break
            parts = line.split()
            if parts and parts[0].isdigit() and len(parts[0]) == 4:
                for m, v in enumerate(parts[1:13], start=1):
                    vals[pd.Period(f"{parts[0]}-{m:02d}", "M")] = float(v)
        cen[f.name[3:6]] = pd.Series(vals).sort_index()
    src["census"] = cen
    # gasoline
    g = pd.read_excel(DATA / "EMM_EPMR_PTE_NUS_DPGw.xls", sheet_name="Data 1", skiprows=2, engine="xlrd")
    g.columns = ["date", "price"]
    src["gas"] = g.dropna().set_index("date")["price"]
    # store-finder counts, weekly, one column per ticker
    w = pd.read_csv(STORE / "series_weekly.csv", parse_dates=["run_date"]).set_index("run_date")
    src["store"] = pd.DataFrame({t: w[row[2]].sum(axis=1, min_count=len(row[2])) for t, row in COMPANIES.items()
                                 if all(c in w.columns for c in row[2])})
    # the companies' own reported store counts (collected by hand in the store-count study), with release dates
    rep = pd.concat([pd.read_csv(f) for f in sorted(STORE.glob("reported_*.csv"))])
    name2t = {c: t for t, row in COMPANIES.items() for c in row[2]}
    rep["ticker"] = rep["company"].map(name2t)
    rep = rep.dropna(subset=["ticker"])
    rep = rep.groupby(["ticker", "period_end"]).agg(count=("reported_count", "sum"), brands=("reported_count", "size"),
                                                    release_date=("release_date", "max")).reset_index()
    rep = rep[rep["brands"] == rep["ticker"].map(lambda t: len(COMPANIES[t][2]))]
    rep["period_end"], rep["release_date"] = pd.to_datetime(rep["period_end"]), pd.to_datetime(rep["release_date"])
    src["reported"] = {t: g.sort_values("period_end") for t, g in rep.groupby("ticker")}
    return src


# ---------------------------------------------------------------- levels as known at a cut-off
def _window_ratio(s, a, b, lag_days=364, how="median", min_share=0.8, min_days=14):
    if b < a or (b - a).days + 1 < min_days:
        return np.nan
    cur = s.loc[a:b]
    old = s.loc[a - pd.Timedelta(days=lag_days):b - pd.Timedelta(days=lag_days)]
    n = (b - a).days + 1
    if cur.notna().sum() < min_share * n or old.notna().sum() < min_share * n:
        return np.nan
    f = (lambda x: x.median()) if how == "median" else (lambda x: x.mean())
    c, o = f(cur), f(old)
    return 100 * np.log(c / o) if c > 0 and o > 0 else np.nan


def wiki_level(src, t, start, end, cut):
    s = src["wiki"].get(t)
    return np.nan if s is None else _window_ratio(s, start, min(end, cut - pd.Timedelta(days=1)))


def hire_level(src, t, start, end, cut):
    s = src["hire"][SECTOR[COMPANIES[t][1]]]
    return _window_ratio(s, start, min(end, cut - pd.Timedelta(days=HIRE_LAG)), how="mean")


def tranco_level(src, t, start, end, cut):
    tr, dates = src["tranco"], src["tranco_dates"]
    dom = COMPANIES[t][4]
    if dom not in tr.columns:
        return np.nan
    ms = [m for m, dt in dates.items() if start <= dt <= min(end, cut)]
    if not ms:                               # nothing inside the quarter yet: the latest list within 45 days
        ms = [m for m, dt in dates.items() if cut - pd.Timedelta(days=45) <= dt <= min(end, cut)][-1:]
    if not ms:
        return np.nan
    cur = tr[dom].reindex(ms)
    old = tr[dom].reindex([m - 12 for m in ms])
    if cur.isna().any() or old.isna().any():
        return np.nan
    return float(cur.mean() - old.mean())


def census_level(src, t, start, end, cut):
    s = src["census"][COMPANIES[t][5]]
    months = [m for m in pd.period_range(start, end, freq="M") if start <= m.start_time + pd.Timedelta(days=14) <= end]
    pub = lambda m: (m + 1).start_time + pd.Timedelta(days=CENSUS_PUB_DAY - 1)     # noqa: E731
    known = [m for m in months if pub(m) <= cut and m in s.index and not np.isnan(s[m])]
    if not known:                             # no month of the quarter is out yet: the latest published month
        prior = [m for m in s.index if pub(m) <= cut and m < pd.Period(start, "M") + 1 and not np.isnan(s[m])]
        known = prior[-1:]
    if not known or any((m - 12) not in s.index for m in known):
        return np.nan
    return 100 * (s[known].sum() / s[[m - 12 for m in known]].sum() - 1)


def gas_level(src, t, start, end, cut):
    if COMPANIES[t][1] != "fuel":
        return 0.0
    s = src["gas"]
    b = min(end, cut - pd.Timedelta(days=1))
    cur, old = s.loc[start:b], s.loc[start - pd.Timedelta(days=364):b - pd.Timedelta(days=364)]
    return 100 * np.log(cur.mean() / old.mean()) if len(cur) and len(old) else np.nan


def _finder_at(s, day):
    w = s.loc[day - pd.Timedelta(days=28):day]
    return w.iloc[-1] if len(w) else np.nan


def store_level(src, t, start, end, cut):
    """Store-finder count against a year earlier. Scrapers break quietly (the store-count study found
    frozen counts and changes of scope), so the reading is used only when
      - the weekly series has no one-week move of more than 8% in the past year, and
      - the finder kept step with the company's own reported store count: the ratio of finder count
        to reported count at the latest reported quarter public before the cut-off is within 3% of
        the same ratio about a year before the quarter end.
    Only reported counts already public at the cut-off are used."""
    if t not in src["store"].columns or t not in src["reported"]:
        return np.nan
    s = src["store"][t].dropna()
    b = min(end, cut)
    now = s.loc[b - pd.Timedelta(days=28):b]
    then = s.loc[b - pd.Timedelta(days=364 + 28):b - pd.Timedelta(days=364)]
    if not len(now) or not len(then):
        return np.nan
    span = s.loc[then.index[-1]:now.index[-1]]
    if (span.pct_change().abs() > 0.08).any():
        return np.nan
    rep = src["reported"][t]
    rep = rep[rep["release_date"] <= cut]
    target = end - pd.Timedelta(days=364)
    old = rep[(rep["period_end"] - target).abs() <= pd.Timedelta(days=45)]
    new = rep[rep["period_end"] > end - pd.Timedelta(days=200)]
    if not len(old) or not len(new):
        return np.nan
    o, n = old.iloc[int(np.argmin((old["period_end"] - target).abs().values))], new.iloc[-1]
    r_old, r_new = _finder_at(s, o["period_end"]) / o["count"], _finder_at(s, n["period_end"]) / n["count"]
    if not (np.isfinite(r_old) and np.isfinite(r_new)) or abs(r_new / r_old - 1) > 0.03:
        return np.nan
    return 100 * (now.iloc[-1] / then.iloc[-1] - 1)


LEVELS = {"wiki": wiki_level, "tranco": tranco_level, "hire": hire_level, "store": store_level,
          "census": census_level, "gas": gas_level}


def build(p, src, days_before=None):
    """Returns (L, D): levels for each row's quarter and the change from the previous quarter,
    both as known `days_before` days before the release (default: the day before)."""
    rel = pd.to_datetime(p["release_date"])
    cut = rel - pd.Timedelta(days=days_before or 1)
    L = pd.DataFrame(index=p.index, columns=list(LEVELS), dtype=float)
    P = pd.DataFrame(index=p.index, columns=list(LEVELS), dtype=float)
    for i in p.index:
        t = p.at[i, "company"]
        s, e = pd.Timestamp(p.at[i, "period_start"]), pd.Timestamp(p.at[i, "period_end"])
        for k, fn in LEVELS.items():
            L.at[i, k] = fn(src, t, s, e, cut[i])
        if isinstance(p.at[i, "prev_end"], str):
            ps, pe_ = pd.Timestamp(p.at[i, "prev_start"]), pd.Timestamp(p.at[i, "prev_end"])
            for k, fn in LEVELS.items():
                P.at[i, k] = fn(src, t, ps, pe_, cut[i])
    D = L - P
    D["lag1"], D["lag4"] = p["lag1"], p["lag4"]
    return L, D


def public_dates(p, src):
    """When each input for the quarter was complete (for the lead)."""
    pe = pd.to_datetime(p["period_end"])
    out = pd.DataFrame(index=p.index)
    out["public_wiki"] = (pe + pd.Timedelta(days=1)).dt.strftime("%Y-%m-%d")
    out["public_hire"] = (pe + pd.Timedelta(days=HIRE_LAG)).dt.strftime("%Y-%m-%d")
    last_m = [max([m for m in pd.period_range(s, e, freq="M") if pd.Timestamp(s) <= m.start_time + pd.Timedelta(days=14) <= pd.Timestamp(e)])
              for s, e in zip(p["period_start"], p["period_end"])]
    out["public_census"] = [((m + 1).start_time + pd.Timedelta(days=CENSUS_PUB_DAY - 1)).strftime("%Y-%m-%d") for m in last_m]
    td = src["tranco_dates"]
    out["public_tranco"] = [max([d for d in td if d <= e], default=pd.NaT) for e in pe]
    out["public_tranco"] = pd.to_datetime(out["public_tranco"]).dt.strftime("%Y-%m-%d")
    runs = src["store"].index
    out["public_store"] = [max([r for r in runs if r <= e], default=pd.NaT) for e in pe]
    out["public_store"] = pd.to_datetime(out["public_store"]).dt.strftime("%Y-%m-%d")
    return out


if __name__ == "__main__":
    p = load_panel()
    src = load()
    L, D = build(p, src)
    f = pd.concat([p[["company", "period_end", "bucket", "release_date", "yoy_growth_pct", "prev_growth", "year_ago_growth", "dy", "scope_change"]],
                   L.add_prefix("lvl_"), D.add_prefix("chg_"), public_dates(p, src)], axis=1)
    f = f[f["period_end"] >= "2014-01-01"]
    f.round(4).to_csv(HERE / "features.csv", index=False)
    print(f.notna().sum().to_string())

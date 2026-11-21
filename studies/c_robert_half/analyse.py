"""Robert Half contract staffing revenue: do free job signals forecast its year-on-year growth,
and do they beat the company's own guidance?

Reads data/ and reported.csv (run get_data.py, build_reported.py, guidance.py first) and prints
every result used in results.md. Output is also saved to data/analyse_output.txt.

Figures (year-on-year growth, %, from each release's own growth table):
  rep  contract revenue growth as reported
  adj  growth "as adjusted" (same billing days, constant currency)
  us   US contract growth as adjusted (extra)
Signals (each quarter built only from data as published the day before Robert Half's release):
  BLS  temporary help services employment (CES 60-56132-01, FRED TEMPHELPS), quarter average,
       year on year, from the ALFRED version of the day before the release
  I1   Indeed postings index, mean of Accounting, Administrative Assistance, Software Development
  I2   Indeed, Robert Half's practice mix: F&A = Accounting; admin = mean(Administrative
       Assistance, Customer Service); tech = mean(Software Development, IT Infrastructure,
       IT Systems & Solutions, Data & Analytics); weighted by the mix in the last release
  I3   as I2 but "new postings" (on Indeed 7 days or less)
Forecasts:
  chg  change model: growth_q - growth_{q-1} = a + b (signal_q - signal_{q-1}), expanding window
  lvl  levels model: growth_q = a + b signal_q (shown because it is the obvious first try)
  S1   simple: same year-on-year growth as last quarter
  S2   simple: same revenue as a year ago (growth 0)
  G    company guidance midpoint (Talent Solutions adjusted growth; for the reported figure,
       plus the gap between the reported and adjusted total-revenue midpoint)
  FW   company's first-weeks growth for the new quarter (given with the guidance)
  G+chg  guidance plus the change model fitted on guidance misses
"""
import datetime as dt
import glob
import io
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MIN_TRAIN = 8
OUT = io.StringIO()


def p(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.write(s + "\n")


# ---------------------------------------------------------------- reported figure
rep = pd.read_csv(os.path.join(DATA, "reported_detail.csv"), parse_dates=["period_end", "release_date"])
rep = rep.sort_values("period_end").reset_index(drop=True)
rep["q"] = rep.period_end.dt.to_period("Q")
rep = rep.set_index("q")
FIG = {"rep": "g_rep", "adj": "g_adj", "us": "us_adj"}


def months_of(q):
    end = q.end_time.to_period("M")
    return [end - 2, end - 1, end]


# ---------------------------------------------------------------- BLS signal (ALFRED)
def read_alfred(path):
    d = pd.read_csv(path)
    d.columns = ["date", "v"]
    d["date"] = pd.to_datetime(d.date).dt.to_period("M")
    d["v"] = pd.to_numeric(d.v, errors="coerce")
    return d.dropna().set_index("date").v


bls, bls_note = {}, {}
for q, r in rep.iterrows():
    vd = (r.release_date - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    f = os.path.join(DATA, "alfred", f"TEMPHELPS_{vd}.csv")
    if not os.path.exists(f):
        continue
    s = read_alfred(f)
    ms = [m for m in months_of(q) if m in s.index]
    if not ms:
        continue
    bls[q] = 100 * (s[ms].mean() / s[[m - 12 for m in ms]].mean() - 1)
    bls_note[q] = len(ms)
rep["BLS"] = pd.Series(bls)
rep["BLS_months"] = pd.Series(bls_note)

# when was the quarter's third month first published? (first daily vintage that has it)
first_pub = {}
for q in rep.index:
    qe = q.end_time.date()
    parts = sorted(glob.glob(os.path.join(DATA, "alfred_daily", f"TEMPHELPS_q{qe.isoformat()}_part*.csv")),
                   key=lambda x: int(re.search(r"part(\d+)", x).group(1)))
    third = pd.Period(qe, "M").to_timestamp().strftime("%Y-%m-%d")
    for f in parts:
        d = pd.read_csv(f)
        d = d[d.observation_date == third]
        hit = [c for c in d.columns[1:] if len(d) and pd.notna(pd.to_numeric(d[c], errors="coerce").iloc[0])]
        if hit:
            first_pub[q] = pd.Timestamp(dt.datetime.strptime(hit[0].split("_")[1], "%Y%m%d"))
            break
rep["bls_complete"] = pd.Series(first_pub)

# ---------------------------------------------------------------- Indeed signal (git vintages)
# Indeed changed its categories during 2025: "IT Operations & Helpdesk" became "IT Infrastructure,
# Operations & Support", and "IT Systems & Solutions" and "Data & Analytics" were added. Each
# vintage uses whichever of these it has.
TECH = ["Software Development", "IT Operations & Helpdesk", "IT Infrastructure, Operations & Support",
        "IT Systems & Solutions", "Data & Analytics"]
ADMIN = ["Administrative Assistance", "Customer Service"]


def load_indeed(path):
    d = pd.read_csv(path)
    col = "indeed_job_postings_index" if "indeed_job_postings_index" in d.columns else "pct_chng_feb_1"
    if col == "pct_chng_feb_1":
        d["idx"] = 100 + d[col]
    else:
        d["idx"] = d[col]
    d["date"] = pd.to_datetime(d.date)
    return d


def q_yoy(d, q, names, variable):
    x = d[(d.variable == variable) & (d.display_name.isin(names))]
    x = x.pivot_table(index="date", columns="display_name", values="idx")
    cur = x[(x.index >= q.start_time) & (x.index <= q.end_time)]
    prv = x[(x.index >= (q - 4).start_time) & (x.index <= (q - 4).end_time)]
    if len(cur) < 80 or len(prv) < 80:  # need a nearly complete quarter and year-ago quarter
        return None
    g = 100 * (cur.mean() / prv.mean() - 1)
    return g


ind = {k: {} for k in ("I1", "I2", "I3")}
ind_lag = []
for f in sorted(glob.glob(os.path.join(DATA, "indeed_vintages", "*.csv"))):
    m = re.search(r"sector_US_(\d{4}-\d\d-\d\d)_(\d{4}-\d\d-\d\d)_", f)
    rd, cd = pd.Timestamp(m.group(1)), pd.Timestamp(m.group(2))
    q = rep.index[rep.release_date == rd]
    if not len(q):
        continue
    q = q[0]
    d = load_indeed(f)
    ind_lag.append((cd - d.date.max()).days)
    g1 = q_yoy(d, q, ["Accounting", "Administrative Assistance", "Software Development"], "total postings")
    if g1 is not None:
        ind["I1"][q] = g1.mean()
    prev = rep.loc[q - 1] if (q - 1) in rep.index else None  # mix known from the previous release
    w = np.array([prev.mix_fa, prev.mix_admin, prev.mix_tech], dtype=float)
    w = w / w.sum()
    for key, var in (("I2", "total postings"), ("I3", "new postings")):
        g = q_yoy(d, q, ["Accounting"] + ADMIN + TECH, var)
        if g is not None:
            tech = [t for t in TECH if t in g.index]
            ind[key][q] = w[0] * g["Accounting"] + w[1] * g[ADMIN].mean() + w[2] * g[tech].mean()
for k, v in ind.items():
    rep[k] = pd.Series(v)

# ---------------------------------------------------------------- guidance
gd = pd.read_csv(os.path.join(DATA, "guidance.csv"), parse_dates=["call_date", "target_q"])
gd["q"] = gd.target_q.dt.to_period("Q")
gd = gd.set_index("q")
rep = rep.join(gd[["rev_lo", "rev_hi", "total_adj_mid", "ts_lo", "ts_hi", "exit_month", "first_weeks"]], how="left")
rep["G_adj"] = (rep.ts_lo + rep.ts_hi) / 2
# reported basis: add the company's own reported-minus-adjusted gap at the total-revenue midpoint
tot_prior = rep.total.shift(4)  # total revenue of the year-ago quarter, known at the call
rep["G_rep"] = rep.G_adj + (100 * (((rep.rev_lo + rep.rev_hi) / 2 * 1000) / tot_prior - 1) - rep.total_adj_mid)
rep["G_us"] = rep.G_adj
rep["FW"] = rep.first_weeks


# ---------------------------------------------------------------- forecasting
def forecasts(fig, sig):
    """Expanding-window change and levels models for one figure and one signal."""
    y = rep[FIG[fig]]
    x = rep[sig]
    dy, dx = y.diff(), x.diff()
    out = {}
    qs = list(rep.index)
    for i, q in enumerate(qs):
        if pd.isna(x.get(q)) or pd.isna(y.get(q)) or i == 0 or pd.isna(y.iloc[i - 1]):
            continue
        train = [k for k in qs[:i] if pd.notna(dy.get(k)) and pd.notna(dx.get(k))]
        trl = [k for k in qs[:i] if pd.notna(y.get(k)) and pd.notna(x.get(k))]
        r = {"actual": y[q], "S1": y.iloc[i - 1], "S2": 0.0}
        if len(train) >= MIN_TRAIN and pd.notna(dx.get(q)):
            b, a = np.polyfit(dx[train], dy[train], 1)
            r["chg"] = y.iloc[i - 1] + a + b * dx[q]
        if len(trl) >= MIN_TRAIN:
            b, a = np.polyfit(x[trl], y[trl], 1)
            r["lvl"] = a + b * x[q]
        g = rep.get("G_" + fig)
        if g is not None and pd.notna(g.get(q)):
            r["G"] = g[q]
            # guidance plus signal: fit guidance misses on the signal change, earlier quarters only
            gtrain = [k for k in train if pd.notna(g.get(k))]
            if len(gtrain) >= MIN_TRAIN and pd.notna(dx.get(q)):
                b, a = np.polyfit(dx[gtrain], (y - g)[gtrain], 1)
                r["G+chg"] = g[q] + a + b * dx[q]
        if fig == "adj" and pd.notna(rep.FW.get(q)):
            r["FW"] = rep.FW[q]
        out[q] = r
    return pd.DataFrame(out).T


def compare(df, a, b, mask=None):
    if a not in df.columns or b not in df.columns:
        return None
    d = df.dropna(subset=[a, b, "actual"])
    if mask is not None:
        d = d[mask(d.index)]
    if len(d) == 0:
        return None
    ea, eb = (d[a] - d.actual).abs(), (d[b] - d.actual).abs()
    diff = ea - eb
    t = -diff.mean() / (diff.std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 and diff.std() > 0 else np.nan
    return {"n": len(d), "wins": int((ea < eb).sum()), "miss_a": ea.mean(), "miss_b": eb.mean(), "t": t,
            "first": str(d.index[0]), "last": str(d.index[-1])}


ERAS = {
    "all": None,
    "without 2020-23": lambda ix: ~((ix.year >= 2020) & (ix.year <= 2023)),
    "2015-19": lambda ix: ix.year <= 2019,
    "2020-23": lambda ix: (ix.year >= 2020) & (ix.year <= 2023),
    "2024-26": lambda ix: ix.year >= 2024,
    "last 10 (Q2 2024-Q3 2026)": lambda ix: ix >= pd.Period("2024Q2"),
}


def row(label, c):
    if c is None:
        return
    p(f"  {label:<44} n={c['n']:>2} ({c['first']}-{c['last']})  closer {c['wins']:>2}/{c['n']:<2} "
      f"miss {c['miss_a']:5.2f} vs {c['miss_b']:5.2f}  t {c['t']:5.2f}")


def corr_changes(fig, sig, mask=None):
    d = pd.DataFrame({"dy": rep[FIG[fig]].diff(), "dx": rep[sig].diff()}).dropna()
    if mask is not None:
        d = d[mask(d.index)]
    return d.dy.corr(d.dx), len(d)


p("=" * 100)
p("REPORTED FIGURE: contract staffing revenue growth, year on year (%)")
p(rep[["release_date", "cts", "g_rep", "g_adj", "us_adj", "BLS", "BLS_months", "I1", "I2", "I3",
       "G_adj", "G_rep", "FW"]].round(2).to_string())

versions = [("rep", "BLS"), ("adj", "BLS"), ("us", "BLS"),
            ("rep", "I1"), ("adj", "I1"), ("rep", "I2"), ("adj", "I2")]
# I3 ("new postings") is printed above but not tested: the files carry new postings only from
# the 2025 versions, so only 6 quarters exist in real time.
p("\nVersions tried (figure x signal x model): ", len(versions), "x 2 models (chg, lvl) =", 2 * len(versions),
  "plus guidance-plus-signal for", sum(1 for f, s in versions if f != "us"))

summary = []
for fig, sig in versions:
    df = forecasts(fig, sig)
    p("\n" + "=" * 100)
    p(f"FIGURE {fig}  SIGNAL {sig}")
    for era, mask in ERAS.items():
        c, n = corr_changes(fig, sig, mask)
        lines = []
        for model in ("chg", "lvl"):
            for bench in ("S1", "S2"):
                c2 = compare(df, model, bench, mask)
                if c2:
                    lines.append((f"{model} vs {bench}", c2))
        for bench in ("G", "FW"):
            c2 = compare(df, "chg", bench, mask)
            if c2:
                lines.append((f"chg vs {bench}", c2))
        c2 = compare(df, "G+chg", "G", mask)
        if c2:
            lines.append(("G+chg vs G", c2))
        if lines:
            p(f" [{era}]  correlation of quarter-to-quarter changes {c:.2f} (n={n})")
            for lab, c2 in lines:
                row(lab, c2)
                summary.append({"figure": fig, "signal": sig, "era": era, "test": lab, **c2})
    df.to_csv(os.path.join(DATA, f"forecasts_{fig}_{sig}.csv"))

# guidance and first weeks against the simple forecasts (no signal involved)
p("\n" + "=" * 100)
p("COMPANY GUIDANCE AND FIRST WEEKS AGAINST THE SIMPLE FORECASTS")
for fig in ("adj", "rep"):
    df = forecasts(fig, "BLS")
    for era in ("all", "without 2020-23", "last 10 (Q2 2024-Q3 2026)"):
        for a, b in (("G", "S1"), ("G", "S2"), ("FW", "S1"), ("FW", "G")):
            c2 = compare(df, a, b, ERAS[era])
            if c2:
                row(f"{fig} [{era}] {a} vs {b}", c2)
                summary.append({"figure": fig, "signal": "-", "era": era, "test": f"{a} vs {b}", **c2})

pd.DataFrame(summary).to_csv(os.path.join(DATA, "summary.csv"), index=False)

# ---------------------------------------------------------------- lead
p("\n" + "=" * 100)
p("LEAD: when is each signal complete, against Robert Half's release?")
lead = rep[["release_date", "bls_complete", "BLS_months"]].copy()
lead["release_days_after_qe"] = (lead.release_date - pd.Series({q: q.end_time.normalize() for q in lead.index})).dt.days
lead["bls_days_after_qe"] = (lead.bls_complete - pd.Series({q: q.end_time.normalize() for q in lead.index})).dt.days
lead["bls_lead_days"] = (lead.release_date - lead.bls_complete).dt.days
lead = lead[lead.index >= pd.Period("2015Q1")]
p(lead.to_string())
p("release days after quarter end: median", lead.release_days_after_qe.median(),
  "range", lead.release_days_after_qe.min(), lead.release_days_after_qe.max())
p("BLS third month first published, days after quarter end: median", lead.bls_days_after_qe.median(),
  "range", lead.bls_days_after_qe.min(), lead.bls_days_after_qe.max())
p("BLS lead over release, days: median", lead.bls_lead_days.median(), "range", lead.bls_lead_days.min(),
  lead.bls_lead_days.max())
p("quarters where the BLS quarter was incomplete the day before the release:",
  list(map(str, lead.index[lead.BLS_months < 3])))
p("Indeed: weekly GitHub updates; gap between commit date and last data day in the vintages used:",
  "median", int(np.median(ind_lag)), "range", min(ind_lag), max(ind_lag))
gd2 = gd.copy()
gd2["days_before_qe"] = (pd.Series({q: q.end_time.normalize() for q in gd2.index}) - gd2.call_date).dt.days
p("guidance is given", int(gd2.days_before_qe.median()), "days before the target quarter ends (median), i.e.",
  "about", int((gd2.days_before_qe.median() + lead.release_days_after_qe.median())), "days before the figure is reported")

with open(os.path.join(DATA, "analyse_output.txt"), "w", encoding="utf-8") as f:
    f.write(OUT.getvalue())

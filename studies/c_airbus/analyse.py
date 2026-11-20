"""Does Airbus's price-weighted delivery count forecast the commercial aircraft segment's
quarterly revenue?

Reads reported.csv (built by build_reported.py), data/releases_*.csv (deliveries by family and
the prior-year comparatives each release shows) and the 2026 monthly delivery files. Prints the
results. Run from the project folder:
    .venv/Scripts/python -I studies/c_airbus/analyse.py
"""
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

# Fixed relative price per family: Airbus's 2018 average list prices (US$ m), the last list it
# published. A320 Family = mean of A319neo/A320neo/A321neo; A330 = mean of -200/-300/-800/-900;
# A350 = mean of -900/-1000; A220 = mean of -100 (81.0) and -300 (91.5), from a secondary source.
LIST = {"a220": (81.0 + 91.5) / 2, "a320": (101.5 + 110.6 + 129.5) / 3,
        "a330": (238.5 + 264.2 + 259.9 + 296.4) / 4, "a340": np.nan,
        "a350": (317.4 + 366.5) / 2, "a380": 445.6}
WEIGHT = {f: v / LIST["a320"] for f, v in LIST.items()}
FAMS = ["a220", "a320", "a330", "a350", "a380"]

# ---------- releases: cumulative revenue, comparatives, deliveries by family ----------
rel = pd.concat(pd.read_csv(p) for p in sorted(DATA.glob("releases_*.csv")))
rel["year"] = rel.period.str[:4].astype(int)
rel["k"] = rel.period.str[5:].map({"Q1": 1, "H1": 2, "9M": 3, "FY": 4})
rel = rel.set_index(["year", "k"]).sort_index()

# A blank family count means zero only when the stated families already add up to the total.
fam_cols = [f"{f}_cur" for f in FAMS]
for idx, r in rel.iterrows():
    known = r[fam_cols].dropna().sum()
    if abs(known - r.deliv_total_cur) < 0.5:
        rel.loc[idx, fam_cols] = r[fam_cols].fillna(0)
    else:
        rel.loc[idx, fam_cols] = np.nan  # incomplete split: no weighted count for this period


def quarter(y, k, col):
    a = rel.loc[(y, k), col]
    return a if k == 1 else a - rel.loc[(y, k - 1), col]


q = []
for (y, k) in rel.index:
    if k > 1 and (y, k - 1) not in rel.index:
        continue
    d = {"year": y, "k": k,
         "rev": quarter(y, k, "seg_rev_cur"),
         "rev_prior_comp": quarter(y, k, "seg_rev_prior"),  # same quarter a year earlier, same basis
         "release_date": pd.Timestamp(rel.loc[(y, k), "release_date"]),
         "deliv": quarter(y, k, "deliv_total_cur")}
    for f in FAMS:
        d[f] = quarter(y, k, f"{f}_cur")
    q.append(d)
q = pd.DataFrame(q)
q["W"] = sum(q[f] * WEIGHT[f] for f in FAMS)  # NaN when any family count is unknown

# ---------- check the 2026 releases against Airbus's monthly delivery file ----------
FAMILY_OF = lambda m: ("a220" if m.startswith("A220") else "a320" if m[:4] in ("A318", "A319", "A320", "A321")
                       else "a330" if m.startswith("A330") else "a350" if m.startswith("A350")
                       else "a380" if m.startswith("A380") else None)
ws = openpyxl.load_workbook(DATA / "od_2026_09.xlsx", read_only=True, data_only=True)["Deliveries"]
header, recs = None, []
for row in ws.iter_rows(values_only=True):
    if row and "CUSTOMER" in [str(c).strip() if c else "" for c in row]:
        header = [str(c).strip() if c else "" for c in row]
        continue
    if header and row and hasattr(row[header.index("Date of delivery")], "month"):
        dt = row[header.index("Date of delivery")]
        for i, h in enumerate(header):
            fam = FAMILY_OF(h) if h else None
            if fam and isinstance(row[i], (int, float)):
                recs.append((dt.year, (dt.month - 1) // 3 + 1, fam, row[i]))
mon = pd.DataFrame(recs, columns=["year", "k", "fam", "n"]).pivot_table(
    index=["year", "k"], columns="fam", values="n", aggfunc="sum").fillna(0)
print("2026 deliveries by family: monthly file (Airbus O&D) vs results releases")
for (y, k), r in mon.iterrows():
    rr = q[(q.year == y) & (q.k == k)].iloc[0]
    print(f"  {y} Q{k}: file " + ", ".join(f"{f}={int(r.get(f, 0))}" for f in FAMS)
          + " | release " + ", ".join(f"{f}={int(rr[f])}" for f in FAMS))

# ---------- year-on-year growth ----------
q = q.sort_values(["year", "k"]).reset_index(drop=True)
q["g_rev"] = q.rev / q.rev_prior_comp - 1
prevW = q.set_index(["year", "k"]).W
q["g_W"] = [r.W / prevW.get((r.year - 1, r.k), np.nan) - 1 for r in q.itertuples()]
q["g_deliv"] = [r.deliv / q.set_index(["year", "k"]).deliv.get((r.year - 1, r.k), np.nan) - 1
                for r in q.itertuples()]
q["label"] = q.year.astype(str) + "-Q" + q.k.astype(str)
q["g_rev_last"] = q.g_rev.shift(1)  # last quarter's published growth (known before this release)


def run(df, min_train=8, exclude_covid=False):
    df = df.copy()
    if exclude_covid:
        df = df[~df.year.between(2020, 2023)]
    df = df.dropna(subset=["g_W", "g_rev", "g_rev_last"]).reset_index(drop=True)
    out = []
    for i in range(min_train, len(df)):
        tr = df.iloc[:i]
        b, a = np.polyfit(tr.g_W, tr.g_rev, 1)
        r = df.iloc[i]
        f_sig = r.rev_prior_comp * (1 + a + b * r.g_W)
        f_naive = r.rev_prior_comp * (1 + r.g_rev_last)
        # second signal forecast: revenue per weighted delivery over the last 4 known quarters
        hist = q[(q.year * 4 + q.k < r.year * 4 + r.k)].dropna(subset=["W"]).tail(4)
        f_ratio = r.W * hist.rev.sum() / hist.W.sum() if len(hist) == 4 else np.nan
        out.append({"q": r.label, "actual": r.rev, "sig": f_sig, "naive": f_naive, "ratio": f_ratio,
                    "g_W": r.g_W, "g_rev": r.g_rev})
    o = pd.DataFrame(out)
    o["miss_sig"] = (o.sig - o.actual).abs()
    o["miss_naive"] = (o.naive - o.actual).abs()
    o["miss_ratio"] = (o.ratio - o.actual).abs()
    return df, o


def summary(name, df, o):
    n = len(o)
    win = int((o.miss_sig < o.miss_naive).sum())
    winr = int((o.miss_ratio < o.miss_naive).sum())
    c = np.corrcoef(df.g_W, df.g_rev)[0, 1]
    print(f"\n== {name}: tested {n} quarters ({o.q.iloc[0]} to {o.q.iloc[-1]})")
    print(f"  growth model beats simple forecast: {win} of {n} ({win / n:.0%})")
    print(f"  average miss, EUR m: growth model {o.miss_sig.mean():.0f}, simple {o.miss_naive.mean():.0f}")
    print(f"  average miss, % of actual: growth model {(o.miss_sig / o.actual).mean():.1%}, "
          f"simple {(o.miss_naive / o.actual).mean():.1%}")
    print(f"  revenue-per-weighted-delivery model beats simple: {winr} of {n}; "
          f"average miss {o.miss_ratio.mean():.0f}")
    print(f"  correlation of weighted-delivery growth with revenue growth ({len(df)} quarters): {c:.2f}")
    return {"name": name, "n": n, "win": win, "miss_sig": o.miss_sig.mean(), "miss_naive": o.miss_naive.mean(),
            "win_ratio": winr, "miss_ratio": o.miss_ratio.mean(), "corr": c}


print("\nWeights (relative to A320 Family = 1):", {f: round(WEIGHT[f], 2) for f in FAMS})
df_all, o_all = run(q)
s1 = summary("All quarters", df_all, o_all)
df_ex, o_ex = run(q, exclude_covid=True)
s2 = summary("Without 2020 to 2023", df_ex, o_ex)
for mt in (4,):
    for ex in (False, True):
        d_, o_ = run(q, min_train=mt, exclude_covid=ex)
        w_ = int((o_.miss_sig < o_.miss_naive).sum())
        print(f"\nSensitivity, growth model fitted from {mt} quarters, {'without' if ex else 'with'} 2020-23: "
              f"{w_} of {len(o_)} wins, miss {o_.miss_sig.mean():.0f} vs simple {o_.miss_naive.mean():.0f}")

# Revenue-per-weighted-delivery model on its own (needs no fitting, so it can be tested from
# the first quarter with four earlier weighted counts), and a second simple forecast:
# "same as the same quarter last year".
rows = []
for r in q.dropna(subset=["W"]).itertuples():
    hist = q[(q.year * 4 + q.k < r.year * 4 + r.k)].dropna(subset=["W"]).tail(4)
    if len(hist) < 4 or hist.year.iloc[0] * 4 + hist.k.iloc[0] != r.year * 4 + r.k - 4:
        continue
    if pd.isna(r.g_rev_last):
        continue
    rows.append({"q": r.label, "year": r.year, "actual": r.rev,
                 "ratio": r.W * hist.rev.sum() / hist.W.sum(),
                 "naive": r.rev_prior_comp * (1 + r.g_rev_last), "lastyear": r.rev_prior_comp})
ro = pd.DataFrame(rows)
for ex in (False, True):
    o_ = ro[~ro.year.between(2020, 2023)] if ex else ro
    m_r, m_n, m_l = [(o_[c] - o_.actual).abs() for c in ("ratio", "naive", "lastyear")]
    print(f"\nRevenue-per-weighted-delivery model, {'without' if ex else 'with'} 2020-23: {len(o_)} quarters "
          f"({o_.q.iloc[0]} to {o_.q.iloc[-1]})")
    print(f"  beats 'same growth as last quarter': {int((m_r < m_n).sum())} of {len(o_)}; "
          f"miss {m_r.mean():.0f} vs {m_n.mean():.0f} EUR m")
    print(f"  beats 'same as a year ago': {int((m_r < m_l).sum())} of {len(o_)}; miss {m_r.mean():.0f} vs {m_l.mean():.0f}")
# growth model against "same as a year ago" too
for name, o_ in (("with", o_all), ("without", o_ex)):
    ml = (o_.actual / (1 + o_.g_rev) - o_.actual).abs()  # |last-year value - actual|
    print(f"Growth model vs 'same as a year ago', {name} 2020-23: "
          f"{int((o_.miss_sig < ml).sum())} of {len(o_)} wins; miss {o_.miss_sig.mean():.0f} vs {ml.mean():.0f}")
# unweighted count, for comparison
corr_count = np.corrcoef(*q.dropna(subset=["g_deliv", "g_rev"])[["g_deliv", "g_rev"]].T.values)[0, 1]
print(f"\nCorrelation of plain (unweighted) delivery growth with revenue growth: {corr_count:.2f}")

print("\nQuarter by quarter (all quarters), EUR m:")
print(o_all[["q", "actual", "sig", "naive", "ratio", "g_W", "g_rev"]].round(2).to_string(index=False))

# lead: release date minus quarter end; Airbus's quarter-end monthly file is posted 8-9 days after
q["qend"] = pd.to_datetime(q.year.astype(str) + "-" + q.k.map({1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}))
q["days_to_release"] = (q.release_date - q.qend).dt.days
print("\nDays from quarter end to results release: median", int(q.days_to_release.median()),
      "range", int(q.days_to_release.min()), "to", int(q.days_to_release.max()))
print(q.groupby("k").days_to_release.median().rename("median days by quarter").to_string())
print("\n2026 quarter-end delivery files posted (server Last-Modified):")
print(pd.read_csv(DATA / "file_dates.csv")[["file", "last_modified"]].to_string(index=False))
pd.DataFrame([s1, s2]).to_csv(DATA / "summary.csv", index=False)
o_all.to_csv(DATA / "comparison.csv", index=False)

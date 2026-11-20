"""Study 2: do crop conditions at the critical stage predict final corn yield?

Reads data/ (filled by get_data.py) and prints the results.
Usage: .venv/Scripts/python -I studies/2_crop_conditions/analyse.py [--debug]
"""
import glob
import io
import os
import re
import sys
import zipfile
from datetime import date, timedelta

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
DEBUG = "--debug" in sys.argv

YEARS = list(range(2000, 2026))
STATES = {"IA": "Iowa", "IL": "Illinois", "NE": "Nebraska"}
# critical window: weeks ending 5 July to 4 August (Iowa corn silks mostly mid to late July)
WIN_START, WIN_END = (7, 5), (8, 4)
CRISIS = {2020, 2021, 2022, 2023}

NUM = re.compile(r"(?<![\w/])(-|\d[\d,]*\.?\d*)(?![\w/])")


def nums(s):
    out = []
    for t in NUM.findall(s):
        out.append(0.0 if t == "-" else float(t.replace(",", "")))
    return out


def row_key(line):
    """Return 'IA','IL','NE','US' if the line is a data row for that area, else None."""
    m = re.match(r"^\s*([A-Za-z][A-Za-z .]*?)\s*(?:\d/)*[\s.]*:", line)
    if not m:
        return None
    name = m.group(1).strip().rstrip(".").strip()
    for k, v in STATES.items():
        if name in (k, v):
            return k
    if name in ("US", "U.S", "United States") or re.fullmatch(r"\d+ (States|Sts)", name):
        return "US"
    if re.fullmatch(r"\d+ (States|Sts)", name):
        return "US"
    return None


def row_key_any(line):
    m = re.match(r"^\s*(\d+ (?:States|Sts))\b[\s.]*:", line)
    if m:
        return "US"
    return row_key(line)


# ---------------------------------------------------------------- crop condition
def parse_condition(path):
    lines = open(path, encoding="latin-1").read().splitlines()
    start = None
    for i, l in enumerate(lines):
        low = l.lower()
        if "corn" in low and "condition" in low and "soybean" not in low and "selected" in low or \
                re.search(r"corn:\s*crop condition", low):
            start = i
            break
    if start is None:
        return None
    res = {}
    md = re.search(r"Week Ending\s+([A-Z][a-z]+)\s+(\d{1,2}),\s*(\d{4})", " ".join(lines[start:start + 2]))
    if md:
        res["_week_end"] = pd.Timestamp(f"{md.group(1)} {md.group(2)} {md.group(3)}").date()
    for l in lines[start + 1:start + 50]:
        if re.match(r"^\s*(prev|previous)", l, re.I):
            break
        k = row_key_any(l)
        if k and k not in res:
            v = nums(l.split(":", 1)[1])
            if len(v) >= 5:
                res[k] = v[:5]
    return res


def load_conditions():
    rows = []
    for p in sorted(glob.glob(os.path.join(DATA, "crop_progress", "*.txt"))):
        r = parse_condition(p)
        if not r:
            print(f"  [warn] no corn condition table in {os.path.basename(p)}")
            continue
        m = re.search(r"(\d{2})-(\d{2})-(\d{4})", os.path.basename(p))
        if "_week_end" in r:
            week_end = r.pop("_week_end")
        elif m:  # release date is the Monday after the week ending on Sunday
            week_end = date(int(m.group(3)), int(m.group(1)), int(m.group(2))) - timedelta(days=1)
        else:
            print(f"  [warn] no date for {os.path.basename(p)}")
            continue
        for k, v in r.items():
            vp, p_, f, g, ex = v
            rows.append(dict(year=week_end.year, week_end=week_end, area=k, ge=g + ex,
                             index=(1 * vp + 2 * p_ + 3 * f + 4 * g + 5 * ex) / max(sum(v), 1),
                             total=sum(v)))
    df = pd.DataFrame(rows)
    # a revised or corrected report (sorted after the original) replaces the original
    return df.drop_duplicates(["week_end", "area"], keep="last")


# ---------------------------------------------------------------- final yields
SKIP_TITLE = ("silage", "population", "ears", "row width", "percentage", "objective", "value",
              "price", "stocks", "left to be", "irrigated", "planted for all purposes and harvested for grain: 1")


def parse_yields(path):
    lines = open(path, encoding="latin-1").read().splitlines()
    out = {}
    in_corn = False
    want_years = False
    years = None
    for l in lines:
        s = l.rstrip()
        if not s:
            continue
        rk = row_key_any(s)
        st = s.strip()
        is_title = (rk is None and "...." not in st and st[0].isupper() and len(st.split()) >= 3
                    and "----" not in st and not st.endswith(":")
                    and not re.search(r":\s*[\d(-]", st)          # data rows have numbers after ':'
                    and not re.match(r"^[A-Z]{2}(\s+\d/)*\s*:", st)  # two-letter state rows
                    and not re.match(r"^(State\b|States|and |United States[:,])", st))
        if is_title:
            low = s.lower()
            in_corn = ("corn" in low and "grain" in low and ("yield" in low or "production" in low)
                       and not any(x in low for x in SKIP_TITLE))
            want_years, years = False, None
            continue
        if not in_corn:
            continue
        if re.match(r"^\s*(State\s*)?:.*\byield\b", s, re.I):
            want_years, years = True, None
            continue
        if want_years and years is None:
            ys = [int(y) for y in re.findall(r"\b(19\d\d|20\d\d)\b", s)]
            if len(ys) >= 2 and ":" in s:
                uniq = []
                for y in ys:
                    if y in uniq:
                        break
                    uniq.append(y)
                years = uniq
            continue
        if years and rk:
            v = nums(s.split(":", 1)[1])
            if len(v) >= len(years):
                for y, val in zip(years, v[:len(years)]):
                    if 40 <= val <= 260:
                        out.setdefault((rk, y), val)
            if rk == "US":
                in_corn, want_years, years = False, False, None
    return out


def release_order(path):
    n = os.path.basename(path)
    m = re.search(r"(\d{2})-(\d{2})-(\d{4})", n)
    if m:
        return (int(m.group(3)), int(m.group(1)), "revision" in n)
    m = re.search(r"cropan(\d\d)", n)
    return (2000 + int(m.group(1)), 1, False)


def load_yields():
    files = sorted(glob.glob(os.path.join(DATA, "annual_summary", "*.txt")), key=release_order)
    final = {}
    for p in files:  # later releases overwrite earlier ones, so we keep the latest revision
        got = parse_yields(p)
        if DEBUG:
            print(os.path.basename(p), {k: v for k, v in sorted(got.items()) if k[0] in ("IA", "US")})
        final.update(got)
    s = pd.Series(final)
    s.index = pd.MultiIndex.from_tuples(s.index, names=["area", "year"])
    return s.unstack("area").sort_index()


# ---------------------------------------------------------------- drought
def load_drought():
    out = {}
    for k in list(STATES) + ["US"]:
        d = pd.read_csv(os.path.join(DATA, "drought", f"{k}_dsci.csv"))
        if k == "US":
            d = d[d["Name"] == "CONUS"]
        d["dt"] = pd.to_datetime(d["MapDate"].astype(str), format="%Y%m%d")
        out[k] = d[["dt", "DSCI"]]
    return out


def in_window(dt):
    md = (dt.month, dt.day)
    return WIN_START <= md <= WIN_END


# ---------------------------------------------------------------- psd
def load_psd_us_corn():
    p = os.path.join(DATA, "psd", "psd_grains_pulses_csv.zip")
    with zipfile.ZipFile(p) as z:
        name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        d = pd.read_csv(io.BytesIO(z.read(name)))
    d = d[(d["Commodity_Description"] == "Corn") & (d["Country_Name"] == "United States")
          & (d["Attribute_Description"] == "Yield")]
    s = d.set_index("Market_Year")["Value"].astype(float)  # tonnes per hectare
    return s * 15.9298  # t/ha -> bushels/acre for corn (56 lb bushel)


# ---------------------------------------------------------------- trend and fit
def deviations(yields):
    """Yield as % above/below trend. Two trends:
    trail10: linear trend fitted to the 10 previous years (what was knowable at the time)
    full:    one straight line fitted to 2000-2025 (in-sample)."""
    yrs = np.array(yields.index)
    vals = yields.values
    trail, full = {}, {}
    for t in YEARS:
        prev = [(y, v) for y, v in zip(yrs, vals) if t - 10 <= y < t and not np.isnan(v)]
        if len(prev) >= 8 and t in yields.index and not np.isnan(yields[t]):
            b = np.polyfit([p[0] for p in prev], [p[1] for p in prev], 1)
            tr = np.polyval(b, t)
            trail[t] = 100 * (yields[t] - tr) / tr
    sub = yields.loc[[y for y in YEARS if y in yields.index]].dropna()
    b = np.polyfit(sub.index, sub.values, 1)
    for t, v in sub.items():
        tr = np.polyval(b, t)
        full[t] = 100 * (v - tr) / tr
    return pd.Series(trail), pd.Series(full)


def fit(x, y, drop=()):
    d = pd.concat([x, y], axis=1, keys=["x", "y"]).dropna()
    d = d[~d.index.isin(drop)]
    if len(d) < 6:
        return dict(n=len(d), r2=np.nan, slope=np.nan, p=np.nan, rho=np.nan)
    lr = stats.linregress(d["x"], d["y"])
    rho = stats.spearmanr(d["x"], d["y"]).statistic
    return dict(n=len(d), r2=lr.rvalue ** 2, slope=lr.slope, p=lr.pvalue, rho=rho)


def fmt(r):
    return (f"n={r['n']:>2}  R2={r['r2']:.2f}  slope={r['slope']:+.3f}  p={r['p']:.4f}  "
            f"rank-corr={r['rho']:+.2f}")


def main():
    pd.set_option("display.width", 160)
    cond = load_conditions()
    yields = load_yields()
    drought = load_drought()

    # yearly condition in the window
    cw = cond[cond["week_end"].map(in_window)]
    ge = cw.groupby(["year", "area"])["ge"].mean().unstack()
    nweeks = cw.groupby(["year", "area"])["ge"].size().unstack()
    # single late-July report: last week ending on or before 31 July
    lj = cond[cond["week_end"].map(lambda d: (d.month == 7))].sort_values("week_end")
    ge_lj = lj.groupby(["year", "area"])["ge"].last().unstack()

    dsci = {}
    for k, d in drought.items():
        w = d[d["dt"].map(in_window)]
        dsci[k] = w.groupby(w["dt"].dt.year)["DSCI"].mean()
    dsci = pd.DataFrame(dsci)

    print("=== Data coverage ===")
    print("crop progress reports parsed:", cond["week_end"].nunique(),
          "| years with window data (IA):", ge["IA"].notna().sum(),
          "| weeks per year in window (IA) min/max:", int(nweeks["IA"].min()), int(nweeks["IA"].max()))
    print("final yields, years available (IA):", int(yields["IA"].first_valid_index()), "-",
          int(yields["IA"].last_valid_index()), "| missing 1995-2025:",
          [y for y in range(1995, 2026) if y not in yields.index or np.isnan(yields.loc[y, "IA"])])

    # cross-check US yield against PSD
    try:
        psd = load_psd_us_corn()
        chk = pd.concat([yields["US"], psd], axis=1, keys=["NASS", "PSD"]).loc[2000:2025].dropna()
        print("US yield NASS vs PSD (bu/acre), max abs gap 2000-2025:",
              round((chk["NASS"] - chk["PSD"]).abs().max(), 1), "over", len(chk), "years")
    except Exception as e:  # noqa: BLE001
        print("PSD cross-check failed:", e)

    results = {}
    for area in ["IA", "IL", "NE", "US"]:
        trail, full = deviations(yields[area])
        tab = pd.DataFrame({"yield": yields[area].reindex(YEARS), "dev_trail10_%": trail.reindex(YEARS),
                            "dev_full_%": full.reindex(YEARS), "GE_window": ge[area].reindex(YEARS),
                            "GE_lateJuly": ge_lj[area].reindex(YEARS), "DSCI_window": dsci[area].reindex(YEARS)})
        results[area] = tab

    ia = results["IA"]
    print("\n=== Iowa corn, by year ===")
    print(ia.round(1).to_string())

    # worst years for the 'disaster years' test
    worst = list(ia["dev_trail10_%"].nsmallest(3).index)
    print("\nThree worst Iowa years vs 10-year trend:", worst)

    print("\n=== Fits: yield deviation (%) on condition or drought ===")
    print("GE = share of crop rated good or excellent, average of weeks ending 5 Jul-4 Aug")
    print("DSCI = drought severity and coverage index (0-500), same weeks")
    for area in ["IA", "IL", "NE", "US"]:
        t = results[area]
        w3 = list(t["dev_trail10_%"].nsmallest(3).index)
        print(f"\n--- {area} (three worst years: {w3}) ---")
        for xname in ["GE_window", "GE_lateJuly", "DSCI_window"]:
            for yname in ["dev_trail10_%", "dev_full_%"]:
                a = fit(t[xname], t[yname])
                b = fit(t[xname], t[yname], drop=CRISIS)
                c = fit(t[xname], t[yname], drop=w3)
                d = fit(t[xname], t[yname], drop=[2012])
                print(f"{xname:12s} -> {yname:14s} all: {fmt(a)}")
                print(f"{'':12s}    {'':14s} no 2020-23: {fmt(b)}")
                print(f"{'':12s}    {'':14s} no 2012: {fmt(d)}")
                print(f"{'':12s}    {'':14s} no 3 worst: {fmt(c)}")

    # how often does a below-average condition year give a below-trend yield?
    print("\n=== Simple hit rate (Iowa, trailing trend) ===")
    t = ia.dropna(subset=["GE_window", "dev_trail10_%"])
    med = t["GE_window"].median()
    low = t[t["GE_window"] < med]
    high = t[t["GE_window"] >= med]
    print(f"median GE {med:.1f}. Years below median GE: {len(low)}, of which below trend: "
          f"{(low['dev_trail10_%'] < 0).sum()}; mean dev {low['dev_trail10_%'].mean():+.1f}%")
    print(f"Years at/above median GE: {len(high)}, of which below trend: "
          f"{(high['dev_trail10_%'] < 0).sum()}; mean dev {high['dev_trail10_%'].mean():+.1f}%")
    # out-of-sample check: fit on years before t only, predict t (uses trailing trend, so
    # everything in the forecast was knowable in early August of year t)
    print("\n=== Out-of-sample forecast of yield vs trailing trend (expanding window, first 8 years "
          "used only for fitting) ===")
    for area in ["IA", "IL", "NE", "US"]:
        t = results[area].dropna(subset=["GE_window", "dev_trail10_%"])
        errs, errs0, yrs = [], [], []
        for yr in t.index:
            tr = t[t.index < yr]
            if len(tr) < 8:
                continue
            lr = stats.linregress(tr["GE_window"], tr["dev_trail10_%"])
            pred = lr.intercept + lr.slope * t.loc[yr, "GE_window"]
            errs.append(t.loc[yr, "dev_trail10_%"] - pred)
            errs0.append(t.loc[yr, "dev_trail10_%"])  # naive: yield = trend
            yrs.append(yr)
        errs, errs0, yrs = np.array(errs), np.array(errs0), np.array(yrs)
        keep = ~np.isin(yrs, list(CRISIS))
        keep12 = yrs != 2012
        print(f"{area}: {len(errs)} years {yrs.min()}-{yrs.max()}  mean abs error with GE "
              f"{np.abs(errs).mean():.1f} vs trend alone {np.abs(errs0).mean():.1f} pct-pts | "
              f"no 2020-23: {np.abs(errs[keep]).mean():.1f} vs {np.abs(errs0[keep]).mean():.1f} | "
              f"no 2012: {np.abs(errs[keep12]).mean():.1f} vs {np.abs(errs0[keep12]).mean():.1f}")


if __name__ == "__main__":
    main()

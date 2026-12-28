"""review.py: the reviewer's own rebuild (28 December 2026), written from frozen_choices.json, not from score.py.
Part 1: weather index for every quarter and the counted forecasts. Prints to out_review.txt when redirected."""
import csv, json, pathlib, datetime as dt
import pandas as pd, numpy as np
H = pathlib.Path(__file__).resolve().parent
N3 = {"DK011": [101, 147, 155, 185], "DK012": [151, 153, 157, 159, 161, 163, 165, 167, 169, 173, 175, 183, 187],
      "DK013": [190, 201, 210, 217, 219, 223, 230, 240, 250, 260, 270], "DK014": [400], "DK021": [253, 259, 265, 269, 350],
      "DK022": [306, 316, 320, 326, 329, 330, 336, 340, 360, 370, 376, 390], "DK031": [410, 420, 430, 440, 450, 461, 479, 480, 482, 492],
      "DK032": [510, 530, 540, 550, 561, 563, 573, 575, 580, 607, 621, 630], "DK041": [657, 661, 665, 671, 756, 760, 779, 791],
      "DK042": [615, 706, 707, 710, 727, 730, 740, 741, 746, 751, 766], "DK050": [773, 787, 810, 813, 820, 825, 840, 846, 849, 851, 860]}


def weights():
    j = json.load(open(H / "data/pop.json", encoding="utf-8"))
    pop = {g: j["value"][str(i)] for g, i in j["dimension"]["geo"]["category"]["index"].items()}
    return pd.Series({m: pop[g] / len(ms) / sum(pop.values()) for g, ms in N3.items() for m in ms})


def daily(par, limit, w, shift=0):
    d = pd.concat([pd.read_csv(f) for f in sorted((H / "data/daily").glob(par + "_*.csv"))])
    t = d.pivot(index="date", columns="muni", values="value"); t.index = pd.to_datetime(t.index) + pd.Timedelta(days=shift)
    w = w.reindex(t.columns); assert w.notna().all()
    return (t.sub(limit).clip(lower=0).mul(w, axis=1)).sum(axis=1) / t.notna().mul(w, axis=1).sum(axis=1)


def index(gust=24.5, rain=10, shift=0, w=None):
    w = weights() if w is None else w
    g, r = daily("max_wind_speed_3sec", gust, w), daily("max_precip_30m", rain, w, shift)
    q = lambda s: s.groupby(s.index.year.astype(str) + "Q" + s.index.quarter.astype(str)).sum()
    return pd.DataFrame({"S": q(g), "R": q(r)}).dropna()


def fit(y, X):
    """constant plus slopes; a negative slope goes to zero and the other is fitted again"""
    use = list(X.columns)
    while use:
        b = np.linalg.lstsq(np.column_stack([np.ones(len(y)), X[use]]), y, rcond=None)[0]
        if (b[1:] >= 0).all(): return b[0], pd.Series(dict(zip(use, b[1:]))).reindex(X.columns).fillna(0)
        use.pop(int(b[1:].argmin()))
    return y.mean(), pd.Series(0., index=X.columns)


def forecasts(y, ix, plain=False):
    out = {}
    for i in range(8, len(y)):
        p = y.index[i]; Y = y.iloc[:i]; X = ix.loc[Y.index]; a, b = fit(Y.values, X)
        out[p] = max(0, a + b @ ix.loc[p] if plain else Y[-8:].mean() + b @ (ix.loc[p] - X[-8:].mean()))
    return pd.Series(out)


claims = pd.read_csv(H / "claims.csv")
y = claims.set_index("period")["value"].astype(float)
counted = [p for p in y.index[8:] if not "2020" <= p[:4] <= "2023"]


def same_all(y):
    return pd.Series({p: y.iloc[:i][y.index[:i].str[-1] == p[-1]].mean() for i, p in enumerate(y.index) if i >= 8})


def grade(ours, rival, y=y, ps=None, own=False):
    ps = [p for p in (ps or counted) if not own or y[p] >= 1]
    d = y[ps] if own else 1
    a, b = (ours[ps] - y[ps]).abs() / d, (rival[ps] - y[ps]).abs() / d
    w = a < b - 1e-12; n = len(ps); k = 100 if own else 1
    v = "too few" if n < 12 else "worth building" if w.mean() >= .7 and w[-8:].sum() >= 5 and a.mean() < b.mean() else "caution" if a.mean() <= .9 * b.mean() and w.mean() >= .5 else "skip"
    return dict(n=n, won=int(w.sum()), last8=int(w[-8:].sum()), ours=a.mean() * k, rival=b.mean() * k, o8=a[-8:].mean() * k, r8=b[-8:].mean() * k, v=v)


def show(t, g):
    print(f"{t}: won {g['won']} of {g['n']}, last 8: {g['last8']}, miss {g['ours']:.3f} against {g['rival']:.3f} ({100 - 100 * g['ours'] / g['rival']:.1f}% smaller), last 8 {g['o8']:.3f} against {g['r8']:.3f} -> {g['v']}")


def part1():
    ix = index(); old = pd.read_csv(H / "index.csv").set_index("period")
    c = [p for p in ix.index if p in old.index]
    print("1. REBUILD")
    print(f"weather index, {len(c)} quarters: biggest difference from index.csv: storm {(ix.S - old.S).abs().max():.5f}, rain {(ix.R - old.R).abs().max():.5f}")
    for p in ("2018Q1", "2019Q1", "2024Q3", "2025Q3", "2026Q2"): print("  ", p, "storm", round(ix.S[p], 4), old.S[p], "rain", round(ix.R[p], 4), old.R[p])
    o, s = forecasts(y, ix), same_all(y)
    print("quarter, ours, same quarter of all earlier years:", "; ".join(f"{p} {o[p]:.2f} {s[p]:.2f}" for p in counted))
    show("points", grade(o, s)); show("% of own figure", grade(o, s, own=True))
    r = claims[claims.release_date != "unverified"].copy()
    end = r.period.map(lambda p: dt.date(int(p[:4]) + (p[5] == "4"), int(p[5]) * 3 % 12 + 1, 3))
    lead = [(dt.date.fromisoformat(a) - b).days for a, b in zip(r.release_date, end)]
    print(f"days from forecast date to the claims print, {len(lead)} dated quarters: {min(lead)} to {max(lead)}; so each figure was out before the next quarter's forecast date (89 days or more later)")
    return ix, o, s


def fdate(p):
    return dt.date(int(p[:4]) + (p[5] == "4"), int(p[5]) * 3 % 12 + 1, 3).isoformat()


def more_rivals(y):
    """the list committed in review.md (7a2c1c1) before scoring; only figures printed before the forecast date"""
    nm = pd.read_csv(H / "normals.csv").sort_values("print_date"); out = {}
    def normal(p):
        r = nm[nm.print_date < fdate(p)].iloc[-1]
        yr = (r.low + r.high) / 2
        return yr, (r["q" + p[5]] if pd.notna(r["q" + p[5]]) else yr)
    for i in range(8, len(y)):
        p = y.index[i]; v = y.iloc[:i]; s = v[v.index.str[-1] == p[-1]]; top = v.idxmax(); vn, sn = v.drop(top), s.drop(top, errors="ignore")
        f = {}
        for k in (2, 3, 5): f[f"same quarter, last {k} years"] = s[-k:].mean(); f[f"same quarter, last {k} years, no top"] = sn[-k:].mean()
        f["same quarter, all years"] = s.mean(); f["same quarter, all years, no top"] = sn.mean(); f["same quarter, middle value"] = s.median()
        f["all quarters"] = v.mean(); f["all quarters, no top"] = vn.mean(); f["all quarters, middle value"] = v.median()
        for k in (4, 5, 8, 10, 12, 16): f[f"last {k}"] = v[-k:].mean()
        for a in (.1, .2, .3): f[f"smoothed {a}"] = v.ewm(alpha=a, adjust=False).mean().iloc[-1]
        m = lambda a, b: (a + b) / 2
        A = f["same quarter, all years"]
        for k in ("all quarters", "last 4", "last 8", "last 12"): f["half same quarter all years, half " + k] = m(A, f[k])
        f["half same quarter all years, half a year ago"] = m(A, s.iloc[-1]); f["half same quarter all years, half last quarter"] = m(A, v.iloc[-1])
        f["half same quarter 5 years, half all quarters"] = m(f["same quarter, last 5 years"], v.mean())
        f["last 8 x season"] = f["last 8"] * A / v.mean(); f["last 4 x season"] = f["last 4"] * A / v.mean()
        win = p[5] in "14"; f["winter or summer half, all years"] = v[[(q[5] in "14") == win for q in v.index]].mean()
        yr, no = normal(p); f["half normal, half same quarter all years"] = m(no, A); f["half normal, half all quarters"] = m(no, v.mean())
        sofar = [y[q] for q in v.index if q[:4] == p[:4]]; g = max(0, (4 * yr - sum(sofar)) / (4 - len(sofar)))
        f["yearly guidance left over"] = g; f["half guidance left over, half same quarter all years"] = m(g, A)
        past = [normal(q)[1] for q in v.index if fdate(q) > nm.print_date.iloc[0]]; pv = [y[q] for q in v.index if fdate(q) > nm.print_date.iloc[0]]
        f["normal corrected for past error"] = no * (np.mean(pv) / np.mean(past) if past else v.mean() / no)
        out[p] = f
    return pd.DataFrame(out).T


def part2(o):
    print("\n2. MORE SIMPLE FORECASTS (list committed before scoring)"); R = more_rivals(y); g = {}
    for own in (False, True):
        t = {k: grade(o, R[k], own=own) for k in R}
        print("miss as % of own figure" if own else "miss in points")
        for k, x in sorted(t.items(), key=lambda z: z[1]["rival"]): print(f"   {k}: {x['rival']:.3f}; ours won {x['won']} of {x['n']}, last 8 {x['last8']} -> {x['v']}")
        h = min(t, key=lambda k: t[k]["rival"]); show("   hardest = " + h, t[h]); g[own] = h
    return R, g


def part3(ix, o, R):
    print("\n3. FRAGILITY (nothing here can raise the word)")
    s = R["same quarter, all years"]; h = R.columns
    best = lambda ps, own=False: min(h, key=lambda k: grade(o, R[k], ps=ps, own=own)["rival"])
    from collections import Counter
    v = {}
    for p in counted:
        ps = [q for q in counted if q != p]; b = best(ps); v[p] = (grade(o, R[b], ps=ps)["v"], b)
    print("one quarter removed, hardest of the whole list picked again:", Counter(v.values()))
    for t, ps in (("2018-2019", counted[:8]), ("2024-2026", counted[8:])): show(f"{t} against same quarter of all years", grade(o, s, ps=ps)); b = best(ps); show(f"{t} against {b} (picked again)", grade(o, R[b], ps=ps))
    show("plain fitted line", grade(forecasts(y, ix, True), s))
    for t, i in (("rain day moved to its true date (label is one day early)", index(shift=1)), ("equal weights", index(w=weights() * 0 + 1 / 98)),
                 ("gust limit 22", index(gust=22)), ("gust limit 27", index(gust=27)), ("rain limit 8", index(rain=8)), ("rain limit 12", index(rain=12)), ("rain limit 15", index(rain=15))):
        show(t, grade(forecasts(y, i), s))
    y2, o2, s2 = y.copy(), {}, {}      # restated January 2023 to March 2024 used as the past once in print
    y2.update(pd.Series({"2023Q1": 2.4, "2023Q2": .6, "2023Q3": 5.0, "2023Q4": 8.6, "2024Q1": 4.7}))
    late = [p for p in y.index[8:] if p >= "2025Q2"]; a, b = forecasts(y2, ix), same_all(y2)
    show("restated past used from the forecast of July 2025 on", grade(pd.Series({p: (a if p in late else o)[p] for p in o.index}), pd.Series({p: (b if p in late else s)[p] for p in s.index})))


def part4(o, s):
    print("\n4. WHEN THE WEATHER VALUES WERE LAST CALCULATED (rows that carry the index: gust over 24.5, rain over 10)")
    w = weights()
    for par, lim in (("max_wind_speed_3sec", 24.5), ("max_precip_30m", 10)):
        d = pd.concat([pd.read_csv(f) for f in sorted((H / "data/daily").glob(par + "_*.csv"))]); d = d[d.value > lim]
        d["x"] = (d.value - lim) * d.muni.map(w); t = pd.to_datetime(d.date); d["p"] = t.dt.year.astype(str) + "Q" + t.dt.quarter.astype(str)
        d["ok"] = d.calculated <= d.p.map(fdate); z = d.groupby("p").apply(lambda g: g.x[g.ok].sum() / g.x.sum(), include_groups=False)
        print("  ", par, "share of the index standing as calculated by the forecast date:", ", ".join(f"{p} {z[p]:.0%}" for p in counted if p in z.index))


    ps = [p for p in counted if "2024" <= p[:4] <= "2025"]; g = grade(o, s, ps=ps)
    print(f"2024 and 2025 only, where nearly all of the index stands as calculated by the forecast date: won {g['won']} of {g['n']}, miss {g['ours']:.3f} against {g['rival']:.3f} (same quarter, all years)")
    a8 = pd.Series({p: y.iloc[:i][-8:].mean() for i, p in enumerate(y.index) if i >= 8}); print("right side of the average of the last 8:", int((np.sign((o - a8)[counted]) == np.sign((y - a8)[counted])).sum()), "of", len(counted))
    print("quarters with a second reading in claims.csv:", int(claims.second_reading.notna().sum()), "of", len(claims))
    print("derived quarters from the yearly percentages alone: 2016Q4", round(4 * 2.2 - y["2016Q1":"2016Q3"].sum(), 1), "| 2017Q4", round(4 * 1.5 - y["2017Q1":"2017Q3"].sum(), 1),
          "| 2018Q4", round(4 * 1.2 - y["2018Q1":"2018Q3"].sum(), 1), "| nine months of 2017 and 2018:", round(y["2017Q1":"2017Q3"].mean(), 2), round(y["2018Q1":"2018Q3"].mean(), 2), "(printed 1.6 and 1.4)")


def part5(ix):
    print("\n5. LIVE FORMULA, October to December 2026 (no forecast printed)")
    a, b = fit(y.values, ix.loc[y.index]); l8 = y.index[-8:]
    print(f"average of {l8[0]} to {l8[-1]} {y[l8].mean():.3f}; slopes storm {b.S:.4f}, rain {b.R:.4f}; averages of those 8: storm {ix.S[l8].mean():.4f}, rain {ix.R[l8].mean():.4f}; plain line: constant {a:.3f}, same slopes")


if __name__ == "__main__":
    ix, o, s = part1(); R, g = part2(o); part3(ix, o, R); part4(o, s); part5(ix)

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


if __name__ == "__main__":
    part1()

"""Test free signals (and ADP's own disclosures) as forecasts of ADP's US pays per control growth.

Reads reported.csv, data/guidance.csv, data/alfred/*.csv (series as they stood the day
before each ADP release), data/dts/*.json and data/alfred_daily/*.csv. Prints the results.

Every forecast for quarter t uses only data published before ADP's release for t.
Forecasts (versions, all counted in the output):
  naive_lastq   same growth as last quarter
  naive_yago    same growth as the same quarter a year ago
  guide_mid     midpoint of ADP's fiscal-year outlook given in the previous release
  guide_implied the rest-of-year growth implied by that outlook and the quarters already reported
  For each signal X (BLS private payrolls, ADP NER total, NER small establishments, DTS withheld tax):
  X_level   expanding fit  ppc = a + b * growth(X)
  X_change  expanding fit  ppc change = b * change in growth(X)  (added to last quarter's ppc)
  X_gap     ppc = growth(X) + last quarter's (ppc - growth(X))  (b fixed at 1)
"""
import csv
import datetime as dt
import glob
import json
import math
import os
from collections import defaultdict

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MIN_FIT = 8  # quarters needed before a fitted forecast is made


def qend(y, m):
    return (dt.date(y + (m // 12), m % 12 + 1, 1) - dt.timedelta(days=1))


def shift_q(d, k):
    """Quarter end k quarters after quarter end d."""
    m = d.year * 12 + d.month - 1 + 3 * k
    return qend(m // 12, m % 12 + 1)


def load_reported():
    rep = {}
    for r in csv.DictReader(open(os.path.join(HERE, "reported.csv"), encoding="utf-8")):
        rep[dt.date.fromisoformat(r["period_end"])] = (float(r["reported_value"]), r["release_date"])
    return rep


def load_vintage(sid, vd):
    p = os.path.join(DATA, "alfred", f"{sid}_{vd}.csv")
    if not os.path.exists(p):
        return None
    out = {}
    for r in csv.reader(open(p)):
        if r[0] == "observation_date" or len(r) < 2 or r[1] in ("", "."):
            continue
        out[dt.date.fromisoformat(r[0])] = float(r[1])
    return out


def q_growth(monthly, q):
    """Year-on-year growth (%) of the quarter-average level, quarter ending q."""
    def avg(qq):
        ms = [dt.date(qq.year, qq.month - k, 1) for k in (2, 1, 0)]
        if not all(m in monthly for m in ms):
            return None
        return sum(monthly[m] for m in ms) / 3
    a, b = avg(q), avg(shift_q(q, -4))
    if a is None or b is None:
        return None
    return 100 * (a / b - 1)


def dts_quarter_sums():
    """Sum of daily withheld individual income and employment tax deposits, by quarter."""
    daily = defaultdict(float)
    cats = defaultdict(int)
    # Table IV "Withheld Income and Employment Taxes" to 13 Feb 2023, then Table II
    # "Taxes - Withheld Individual/FICA" from 14 Feb 2023 (the DTS redesign); one row per day.
    for pat, catg, amt in (("dts4_*.json", "tax_deposit_type", "tax_deposit_today_amt"),
                           ("dts_*.json", "transaction_catg", "transaction_today_amt")):
        for p in sorted(glob.glob(os.path.join(DATA, "dts", pat))):
            for r in json.load(open(p)):
                if r[amt] in (None, "", "null"):
                    continue
                cats[r[catg]] += 1
                daily[r["record_date"]] += float(r[amt])
    q = defaultdict(float)
    days = defaultdict(int)
    for d, v in daily.items():
        dd = dt.date.fromisoformat(d)
        qe = qend(dd.year, ((dd.month - 1) // 3 + 1) * 3)
        q[qe] += v
        days[qe] += 1
    return q, days, cats, daily


def fit_ols(xs, ys, intercept=True):
    x, y = np.array(xs), np.array(ys)
    if intercept:
        b, a = np.polyfit(x, y, 1)
        return a, b
    return 0.0, float((x * y).sum() / (x * x).sum())


def rnd(x, dec):
    f = 10 ** dec
    return math.floor(x * f + 0.5) / f


def main():
    rep = load_reported()
    qs = sorted(rep)
    tested = [q for q in qs if q >= dt.date(2014, 9, 30)]
    guide = list(csv.DictReader(open(os.path.join(DATA, "guidance.csv"), encoding="utf-8")))

    # ---------- signals as known the day before each release ----------
    sig = {}  # name -> {t: {q: growth}} history known at t
    dtsq, dtsdays, dtscats, dtsdaily = dts_quarter_sums()
    for t in tested:
        vd = (dt.date.fromisoformat(rep[t][1]) - dt.timedelta(days=1)).isoformat()
        hist_q = [q for q in qs if q <= t] + [shift_q(qs[0], -k) for k in range(1, 5)]
        bls = load_vintage("USPRIV", vd)
        ner = load_vintage("NPPTTL" if vd < "2022-06-01" else "ADPMNUSNERSA", vd)
        s1, s2 = load_vintage("ADPMES1T19ENERSA", vd), load_vintage("ADPMES20T49ENERSA", vd)
        small = {m: s1[m] + s2[m] for m in s1 if m in s2} if s1 and s2 else None
        for name, mon in (("BLS", bls), ("NER", ner), ("NERsmall", small)):
            if mon:
                sig.setdefault(name, {})[t] = {q: g for q in hist_q if (g := q_growth(mon, q)) is not None}
        # DTS: complete quarters only, all published before the release (the DTS appears next business day)
        d = {}
        for q in hist_q:
            if q in dtsq and shift_q(q, -4) in dtsq and dtsdays[q] > 55 and dtsdays[shift_q(q, -4)] > 55:
                d[q] = 100 * (dtsq[q] / dtsq[shift_q(q, -4)] - 1)
        sig.setdefault("DTS", {})[t] = d

    # ---------- forecasts ----------
    fc = defaultdict(dict)
    for t in tested:
        p1, p4 = shift_q(t, -1), shift_q(t, -4)
        if p1 in rep:
            fc["naive_lastq"][t] = rep[p1][0]
        if p4 in rep:
            fc["naive_yago"][t] = rep[p4][0]
        # guidance from the latest release before t's release
        prev = [g for g in guide if g["release_date"] < rep[t][1]]
        if prev:
            g = prev[-1]
            fy = t.year + 1 if t.month > 6 else t.year
            if int(g["fiscal_year"]) == fy:
                mid = float(g["mid"])
                fc["guide_mid"][t] = mid
                done = [rep[q][0] for q in qs if q < t and (q.year + 1 if q.month > 6 else q.year) == fy]
                fc["guide_implied"][t] = (4 * mid - sum(done)) / (4 - len(done))
        for name, byt in sig.items():
            if t not in byt:
                continue
            h = byt[t]
            if t not in h or p1 not in h:
                continue
            past = [q for q in qs if q < t and q >= dt.date(2013, 12, 31) and q in h and shift_q(q, -1) in h
                    and shift_q(q, -1) in rep]
            if p1 in rep:
                fc[f"{name}_gap"][t] = h[t] + (rep[p1][0] - h[p1])
            if len(past) >= MIN_FIT:
                a, b = fit_ols([h[q] for q in past], [rep[q][0] for q in past])
                fc[f"{name}_level"][t] = a + b * h[t]
                _, b2 = fit_ols([h[q] - h[shift_q(q, -1)] for q in past],
                                [rep[q][0] - rep[shift_q(q, -1)][0] for q in past], intercept=False)
                fc[f"{name}_change"][t] = rep[p1][0] + b2 * (h[t] - h[p1])

    versions = [k for k in fc if not k.startswith("naive")]
    print(f"Reported quarters: {len(rep)} ({qs[0]} to {qs[-1]}); tested from {tested[0]}: {len(tested)}")
    print(f"Versions tried (excluding the two simple forecasts): {len(versions)}: {', '.join(versions)}\n")

    # ---------- correlations of changes ----------
    print("Correlation of quarter-to-quarter change in signal growth with change in pays per control growth")
    for name, byt in sig.items():
        for label, keep in (("all", lambda q: True), ("excl 2020-23", lambda q: not 2020 <= q.year <= 2023)):
            xs, ys = [], []
            for t in tested:
                h = byt.get(t, {})
                p1 = shift_q(t, -1)
                if t in h and p1 in h and p1 in rep and keep(t):
                    xs.append(h[t] - h[p1]); ys.append(rep[t][0] - rep[p1][0])
            if len(xs) > 5:
                print(f"  {name:9s} {label:13s} n={len(xs):3d} r={np.corrcoef(xs, ys)[0, 1]:+.2f}")
    print()

    eras = [
        ("All tested", lambda q: True),
        ("Without 2020-2023", lambda q: not 2020 <= q.year <= 2023),
        ("FY2015 to Mar 2020 (one decimal)", lambda q: q <= dt.date(2020, 3, 31)),
        ("Jun 2020 to Dec 2023", lambda q: dt.date(2020, 6, 30) <= q <= dt.date(2023, 12, 31)),
        ("2024 on (11 quarters)", lambda q: q >= dt.date(2024, 3, 31)),
        ("Last 10 quarters", lambda q: q >= shift_q(tested[-1], -9)),
    ]

    def evaluate(name, base, keep):
        common = [t for t in tested if keep(t) and t in fc[name] and t in fc[base]]
        if not common:
            return None
        e = np.array([abs(fc[name][t] - rep[t][0]) for t in common])
        eb = np.array([abs(fc[base][t] - rep[t][0]) for t in common])
        wins = int((e < eb - 1e-9).sum()); ties = int((abs(e - eb) <= 1e-9).sum())
        n_dec = [(t, 1 if t <= dt.date(2020, 6, 30) else 0) for t in common]
        exact = sum(abs(rnd(fc[name][t], d) - rep[t][0]) < 1e-9 for t, d in n_dec)
        exact_b = sum(abs(rnd(fc[base][t], d) - rep[t][0]) < 1e-9 for t, d in n_dec)
        decided = len(common) - ties
        p = stats.binomtest(wins, decided, 0.5, alternative="greater").pvalue if decided else float("nan")
        return dict(n=len(common), wins=wins, ties=ties, miss=e.mean(), miss_b=eb.mean(), exact=exact,
                    exact_b=exact_b, p=p)

    for base in ("naive_lastq", "naive_yago"):
        print(f"===== Against simple forecast: {base} =====")
        for era, keep in eras:
            print(f"--- {era}")
            print(f"  {'version':16s} {'n':>3s} {'wins':>5s} {'ties':>4s} {'miss':>6s} {'simple':>6s} "
                  f"{'exact':>5s} {'s.exact':>7s} {'p':>5s}")
            for name in versions:
                r = evaluate(name, base, keep)
                if r:
                    print(f"  {name:16s} {r['n']:3d} {r['wins']:5d} {r['ties']:4d} {r['miss']:6.2f} {r['miss_b']:6.2f} "
                          f"{r['exact']:5d} {r['exact_b']:7d} {r['p']:5.2f}")
        print()

    print("===== Signals against ADP's own guidance midpoint (guide_mid as the base) =====")
    for era, keep in eras:
        print(f"--- {era}")
        for name in versions:
            if name.startswith("guide_mid"):
                continue
            r = evaluate(name, "guide_mid", keep)
            if r:
                print(f"  {name:16s} n={r['n']:3d} wins={r['wins']:3d} ties={r['ties']:3d} miss {r['miss']:.2f} "
                      f"vs guidance {r['miss_b']:.2f}; exact {r['exact']} vs {r['exact_b']}")
    print()

    # ---------- noise of DTS ----------
    d_all = sig["DTS"][tested[-1]]
    dg = [d_all[q] for q in sorted(d_all) if q >= dt.date(2014, 9, 30)]
    bg = [sig["BLS"][tested[-1]][q] for q in sorted(d_all) if q >= dt.date(2014, 9, 30) and q in sig["BLS"][tested[-1]]]
    print("DTS withheld tax categories counted:", dict(dtscats))
    print(f"DTS quarterly YoY growth: sd of quarter-to-quarter change {np.std(np.diff(dg)):.2f} points "
          f"(BLS {np.std(np.diff(bg)):.2f}); range {min(dg):.1f} to {max(dg):.1f}")
    calm = [d_all[q] for q in sorted(d_all) if dt.date(2014, 9, 30) <= q <= dt.date(2019, 12, 31)]
    calm_b = [sig["BLS"][tested[-1]][q] for q in sorted(d_all) if dt.date(2014, 9, 30) <= q <= dt.date(2019, 12, 31)]
    print(f"  2014-19 only: DTS sd of change {np.std(np.diff(calm)):.2f}, BLS {np.std(np.diff(calm_b)):.2f}")
    print()

    # ---------- table of the last quarters ----------
    print("Quarter-by-quarter, last 12 tested quarters (forecasts as made before each release)")
    show = ["naive_lastq", "naive_yago", "guide_mid", "BLS_gap", "BLS_change", "NER_gap", "NER_change", "DTS_change"]
    print("  quarter     rel        ppc  " + " ".join(f"{s[:11]:>11s}" for s in show) + "   BLSg   NERg")
    for t in tested[-12:]:
        row = " ".join(f"{fc[s][t]:11.2f}" if t in fc[s] else f"{'':11s}" for s in show)
        bg_ = sig["BLS"].get(t, {}).get(t); ng_ = sig.get("NER", {}).get(t, {}).get(t)
        print(f"  {t} {rep[t][1]} {rep[t][0]:5.1f}  {row}  {bg_ if bg_ is None else round(bg_, 2)!s:>5s}  "
              f"{ng_ if ng_ is None else round(ng_, 2)!s:>5s}")
    print()

    # ---------- lead ----------
    print("Lead: days after quarter end when the quarter's last month first appeared (ALFRED daily vintages)")
    leads = defaultdict(list)
    for p in sorted(glob.glob(os.path.join(DATA, "alfred_daily", "*.csv"))):
        sid, qe = os.path.basename(p)[:-4].rsplit("_", 1)
        qd = dt.date.fromisoformat(qe)
        rows = list(csv.reader(open(p)))
        head = rows[0]
        last_month = dt.date(qd.year, qd.month, 1).isoformat()
        rec = [r for r in rows[1:] if r[0] == last_month]
        first = None
        if rec:
            for j, col in enumerate(head[1:], start=1):
                if j < len(rec[0]) and rec[0][j] not in ("", "."):
                    first = dt.date.fromisoformat(col.rsplit("_", 1)[1][:4] + "-" + col.rsplit("_", 1)[1][4:6] + "-" + col.rsplit("_", 1)[1][6:])
                    break
        if first and qd in rep and rep[qd][1]:
            leads[sid.replace("NPPTTL", "NER").replace("ADPMNUSNERSA", "NER")].append(
                ((first - qd).days, (dt.date.fromisoformat(rep[qd][1]) - first).days))
    for sid, v in leads.items():
        a = np.array(v)
        print(f"  {sid:7s} n={len(v)}: complete {a[:, 0].min()}-{a[:, 0].max()} days after quarter end "
              f"(median {np.median(a[:, 0]):.0f}); ADP reports {a[:, 1].min()}-{a[:, 1].max()} days later "
              f"(median {np.median(a[:, 1]):.0f})")
    gl = [(t - dt.date.fromisoformat(rep[shift_q(t, -1)][1])).days for t in tested if t in fc["guide_mid"]]
    print(f"  Guidance used for quarter t is given {min(gl)}-{max(gl)} days before quarter t ends "
          f"(median {np.median(gl):.0f}), in the release for the previous quarter")
    miss_bls = [t for t in tested if t not in fc["BLS_gap"]]
    miss_ner = [t for t in tested if t not in fc["NER_gap"]]
    print(f"  Quarters with no BLS signal before ADP's release: {[str(t) for t in miss_bls]}; "
          f"no NER signal: {[str(t) for t in miss_ner]}")
    rl = [(dt.date.fromisoformat(rep[t][1]) - t).days for t in tested]
    print(f"  ADP releases {min(rl)}-{max(rl)} days after quarter end (median {np.median(rl):.0f})")


if __name__ == "__main__":
    main()

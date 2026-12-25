"""Scores the frozen forecasts of Osaka Gas's quarterly lag profit (100 million yen). Rules: frozen_choices.json.
Inputs: lag.csv (as first printed), notices.csv (print dates of the Customs notices), Customs prices (signal_lng.py)."""
import csv, datetime as dt, statistics as st, sys
from signal_lng import lng, fx
sys.stdout.reconfigure(encoding="utf-8")
P, C = lng(); FX = fx()
KT_PER_MCM = 45.0 / 54.6            # thousand tonnes of LNG in one million cubic metres of 45 MJ gas

def f(x): return None if x in ("", None) else float(x)
R = {}                              # one row per results release: fiscal year (year it starts in), quarter 1..4
for r in csv.DictReader(open("lag.csv", encoding="utf-8")):
    R[int(r["fy"]), int(r["q"])] = {k: (v if k in ("release", "note", "url", "page") else f(v)) for k, v in r.items()}
NOTICE = {(int(r["year"]), int(r["month"])): r["printed"] for r in csv.DictReader(open("notices.csv", encoding="utf-8"))}

def months(k):                      # quarter 1 is April to June of the year fy
    y, q = k; m0 = {1: 4, 2: 7, 3: 10, 4: 1}[q]; yy = y + (q == 4)
    return [(yy, m0 + i) for i in range(3)]
def back(m, n): i = m[0] * 12 + m[1] - 1 - n; return i // 12, i % 12 + 1
def prev(k, n=1): i = k[0] * 4 + k[1] - 1 - n; return i // 4, i % 4 + 1
def name(k): a = months(k); return f"{a[0][0]}-{a[0][1]:02d}..{a[2][1]:02d}"
def period_year(k): return months(k)[0][0]

# ---- the reported quarter = year to date less the year to date of the release before (first printed both times)
def quarter(k, col, prior=False):
    c = col + ("_prior" if prior else "")
    a = R.get(k, {}).get(c)
    if a is None: return None
    if k[1] == 1: return a
    b = R.get(prev(k), {}).get(c)
    return None if b is None else a - b
Q, V, KNOWN = {}, {}, {}            # lag profit, gas volume, and the date each lag figure was first in print
for k in sorted(R):
    for col, D in (("lag", Q), ("vol", V)):
        x = quarter(k, col)
        if x is not None: D[k] = x
        p = prev(k, 4); y = quarter(k, col, True)
        if p not in D and y is not None:       # a year-ago figure that no earlier document gave as a level
            D[p] = y
            if col == "lag": KNOWN[p] = R[k]["release"]
    if k in Q: KNOWN[k] = R[k]["release"]

def gap(k, price):                  # yen a tonne: price inside the tariff less price paid now
    M = months(k)
    tar = st.mean(st.mean(price[back(m, j)] for j in (3, 4, 5)) for m in M)
    return tar - st.mean(price[m] for m in M)
def full(k, price=P, vol=None):     # 100 million yen if every cubic metre followed the published rule
    v = vol if vol is not None else V.get(prev(k, 4), V.get(k))
    return gap(k, price) * v * KT_PER_MCM * 1000 / 1e8

def asof(k): 
    n = NOTICE[months(k)[2]]; return n
def known(k): return sorted(j for j in Q if j < k and KNOWN[j] <= asof(k))
def middle_slope(pairs):            # least total miss through zero = middle of the ratios, weighted by size
    s = sorted((y / x, abs(x)) for x, y in pairs if x); w = sum(b for _, b in s); c = 0
    for a, b in s:
        c += b
        if c >= w / 2: return a
def ls_slope(pairs): return sum(x * y for x, y in pairs) / sum(x * x for x, _ in pairs)

MIN_TRAIN = 8
def main(k, price=P): return middle_slope([(full(j), Q[j]) for j in known(k)]) * full(k, price)
def side_slope1(k): return full(k)
def side_40days(k):                 # third month not out yet: use the second month's price
    M = months(k); p = dict(P); p[M[2]] = P[M[1]]; return main(k, p)
def side_tank(k):                   # gas burned is half this month's cargo and half last month's
    pp = {m: (P[m] + P[back(m, 1)]) / 2 for m in P if back(m, 1) in P}
    g = lambda j: (st.mean(st.mean(P[back(m, i)] for i in (3, 4, 5)) for m in months(j)) - st.mean(pp[m] for m in months(j))) * V.get(prev(j, 4), V.get(j)) * KT_PER_MCM * 1000 / 1e8
    return middle_slope([(g(j), Q[j]) for j in known(k)]) * g(k)

def r_last(k): return Q.get(prev(k))
def r_yearago(k): return Q.get(prev(k, 4))
def r_zero(k): return 0.0
def r_avg4(k): x = [Q.get(prev(k, i)) for i in (1, 2, 3, 4)]; return None if None in x else st.mean(x)
def r_trend(k): a, b = Q.get(prev(k)), Q.get(prev(k, 2)); return None if None in (a, b) else 2 * a - b
def remaining(k):                   # what the company's own yearly forecast still leaves for the rest of the year
    r = R.get(prev(k))
    if not r or r["fcst"] is None: return None
    return r["fcst"] - (0 if k[1] == 1 else r["lag"])
def adj(k):                         # its printed sensitivities x (actual oil and yen less its assumptions), per quarter
    r = R.get(prev(k)); n = 5 - k[1]
    if not r or None in (r["s_oil"], r["s_fx"], r["a_oil"], r["a_fx"]): return None
    oil = st.mean(C[m] / FX[m] for m in months(k)); yen = st.mean(FX[m] for m in months(k))
    return (r["s_oil"] * (oil - r["a_oil"]) + r["s_fx"] * (yen - r["a_fx"])) / n
def r_co_even(k): x = remaining(k); return None if x is None else x / (5 - k[1])
def r_co_next(k): return remaining(k)
def r_co_even_upd(k): x, a = r_co_even(k), adj(k); return None if None in (x, a) else x + a
def r_co_next_upd(k): x, a = remaining(k), adj(k); return None if None in (x, a) else x + a
def r_co_half(k):                   # amendment 1: its printed April-September forecast (2011 to 2016 only), for quarters 1 and 2
    r = R.get(prev(k))
    if k[1] > 2 or not r or r["fcst_h1"] is None: return None
    return r["fcst_h1"] / 2 if k[1] == 1 else r["fcst_h1"] - r["lag"]
def r_co_half_upd(k): x, a = r_co_half(k), adj(k); return None if None in (x, a) else x + a
def r_pricefit(k):                  # plain price change: BOTH the delay (1 to 6 months) and the slope chosen from the past
    best = None
    for d in range(1, 7):
        g = lambda j: st.mean(P[back(m, d)] - P[m] for m in months(j)) / 1000
        T = [(g(j), Q[j]) for j in known(k)]; b = ls_slope(T); e = st.mean(abs(y - b * x) for x, y in T)
        if best is None or e < best[0]: best = (e, b * g(k))
    return best[1]
def r_ratiolast(k):                 # the same rule, slope = last quarter's own ratio
    return None if not full(prev(k)) else Q[prev(k)] / full(prev(k)) * full(k)

VERSIONS = {"MAIN": main, "side: slope 1, nothing fitted": side_slope1, "side: 40 days early": side_40days, "side: half from tank": side_tank}
RIVALS = {"last quarter": r_last, "year ago": r_yearago, "zero": r_zero, "average of last 4": r_avg4, "last + last change": r_trend,
          "company forecast, spread evenly": r_co_even, "company forecast, all in next quarter": r_co_next,
          "company forecast even, oil and yen updated": r_co_even_upd, "company forecast next, oil and yen updated": r_co_next_upd,
          "price change, delay and slope fitted": r_pricefit,
          "company April-September forecast": r_co_half, "the same, oil and yen updated": r_co_half_upd}

def counted():
    out = []
    for k in sorted(Q):
        if k not in R or R[k].get("exclude") or months(k)[2] not in NOTICE: continue   # before June 2011 fewer than 8 figures were in print
        if len(known(k)) >= MIN_TRAIN and None not in [v(k) for v in (r_last, r_yearago)]: out.append(k)
    return out

def table(ks, title):
    print(f"\n== {title}: {len(ks)} quarters")
    if not ks: return
    act = {k: Q[k] for k in ks}; fm = {k: main(k) for k in ks}
    for n, fn in VERSIONS.items(): print(f"   {n:45s} average miss {st.mean(abs(fn(k) - act[k]) for k in ks):7.1f}")
    miss = {}
    for n, fn in RIVALS.items():
        kk = [k for k in ks if fn(k) is not None]
        if not kk: continue
        e = st.mean(abs(fn(k) - act[k]) for k in kk); m = st.mean(abs(fm[k] - act[k]) for k in kk)
        w = sum(abs(fm[k] - act[k]) < abs(fn(k) - act[k]) for k in kk)
        miss[n] = e
        print(f"   rival {n:45s} average miss {e:7.1f}   ours on the same {m:7.1f}   won {w} of {len(kk)}")
    return miss

if __name__ == "__main__":
    ks = counted(); out = [k for k in ks if not 2020 <= period_year(k) <= 2023]
    print("quarter, release, days from Customs notice to results, reported, main, " + ", ".join(RIVALS))
    for k in ks:
        d = (dt.date.fromisoformat(R[k]["release"]) - dt.date.fromisoformat(asof(k))).days
        cells = " ".join("     -" if fn(k) is None else f"{fn(k):6.0f}" for fn in RIVALS.values())
        print(name(k), R[k]["release"], f"{d:3d}", f"{Q[k]:7.1f}", f"{main(k):7.1f}", "|", cells, "" if k in out else " (2020-23)")
    table(out, "OUTSIDE 2020 TO 2023 (this decides)"); table(out[-8:], "last 8 of those")
    table([k for k in out if period_year(k) < 2020], "2014 to 2019"); table([k for k in out if period_year(k) > 2023], "2024 on")
    table(ks, "all"); table([k for k in ks if k not in out], "2020 to 2023 only")

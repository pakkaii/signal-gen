"""Scorer, frozen before any reported figure was read. Reads data/prices.csv, tonnes.csv, revenue.csv, notices.csv and the ECB file.
python -I -X utf8 score.py            scores everything in frozen_choices.json"""
import csv, io, pathlib, statistics as st, sys, zipfile
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent


def rows(name):
    with open(H / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def halves(a, b):
    y, h = int(a[:4]), int(a[5])
    out = []
    while f"{y}H{h}" <= b:
        out.append(f"{y}H{h}")
        y, h = (y, 2) if h == 1 else (y + 1, 1)
    return out


ALL = halves("2013H1", "2026H2")
back = lambda p, n: ALL[ALL.index(p) - n] if ALL.index(p) >= n else None
months = lambda p, lag=0: [f"{(int(p[:4]) * 12 + (0 if p[5] == '1' else 6) + i - lag) // 12}{(int(p[:4]) * 12 + (0 if p[5] == '1' else 6) + i - lag) % 12 + 1:02d}" for i in range(6)]
vat = lambda m: .17 if m < "201805" else .16 if m < "201904" else .13

# ---- currency: dollars per yuan, monthly mean of ECB daily rates
fx = {}
with zipfile.ZipFile(H / "data" / "eurofxref-hist.zip") as z:
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
        m = r["Date"][:4] + r["Date"][5:7]
        if m >= "201301" and r["USD"] not in ("", "N/A") and r["CNY"] not in ("", "N/A"):
            fx.setdefault(m, []).append(float(r["USD"]) / float(r["CNY"]))
fx = {m: st.mean(v) for m, v in fx.items()}

# ---- official price: ten-day prices joined at the grade change, monthly mean, gaps filled in a straight line
px = {}
for r in rows("data/prices.csv"):
    px.setdefault(r["month"], []).append(float(r["price"]) * float(r["join_factor"]))
gross = {m: st.mean(v) for m, v in px.items()}
mm = [f"{y}{m:02d}" for y in range(2016, 2027) for m in range(1, 13)]
filled = []
for i, m in enumerate(mm):
    if m not in gross:
        a = next((j for j in range(i - 1, -1, -1) if mm[j] in px), None)
        b = next((j for j in range(i + 1, len(mm)) if mm[j] in px), None)
        if a is not None and b is not None and b - a <= 3:
            gross[m] = gross[mm[a]] + (gross[mm[b]] - gross[mm[a]]) * (i - a) / (b - a)
            filled.append(m)


def P(p, usd, tax=True, lag=0):
    if p is None:
        return None
    v = [gross.get(m) for m in months(p, lag)]
    if None in v:
        return None
    return st.mean(x / ((1 + vat(m)) if tax else 1) * (fx[m] if usd else 1) for x, m in zip(v, months(p, lag)))


def ratio(a, b, *k, **kw):      # a missing price half gives a ratio of 1 (rule 'missing')
    x, y = P(a, *k, **kw), P(b, *k, **kw)
    return x / y if x and y else 1.0


REV = {(r["company"], r["period"]): r for r in rows("revenue.csv")}
TON = {(r["company"], r["period"]): r for r in rows("tonnes.csv")}
SEEN = {(r["company"], r["period"]) for r in rows("seen.csv")}


def forecasts(c, p):
    """All forecasts for company c, half p, from figures in print on the forecast date."""
    t = TON.get((c, p))
    if not t or not t["tonnes"]:
        return None
    day, usd = t["forecast_date"], c == "MMC"
    if P(p, usd) is None:
        return None

    def rev(k, coal):
        r = REV.get((c, back(p, k)))
        if not r or not r["revenue"] or r["release"] >= day:
            return None
        return float(r["revenue"]) - (float(r["gold_revenue"] or 0) if coal else 0)
    if rev(1, 1) is None or rev(2, 1) is None or not t["tonnes_last_half"]:
        return None
    q1 = float(t["tonnes"]) / float(t["tonnes_last_half"])
    q2 = float(t["tonnes"]) / float(t["tonnes_year_ago"]) if t["tonnes_year_ago"] else None
    g = float(t["gold_sum"] or 0)
    pr = {k: ratio(p, back(p, k), usd) for k in range(1, 7)}
    F = {"main": rev(1, 1) * q1 * pr[1] + g}
    F["side: half the price move"] = rev(1, 1) * q1 * pr[1] ** .5 + g
    F["side: price one month earlier"] = rev(1, 1) * q1 * ratio(p, back(p, 1), usd, lag=1) + g
    for coal, tag in ((1, ""), (0, " [gold not split out]")):
        G = g if coal else 0
        r = {k: rev(k, coal) for k in range(1, 7)}
        for price in (0, 1):
            w = {k: (r[k] * (pr[k] if price else 1) if r[k] is not None else None) for k in r}
            s = (" x price" if price else "") + tag
            F["A last half" + s] = w[1] + G
            F["A year ago" + s] = w[2] + G
            F["A mean of last half and year ago" + s] = (w[1] + w[2]) / 2 + G
            if w[3]:
                F["A year ago x latest growth" + s] = w[2] * w[1] / w[3] + G
            for n in (3, 4, 6):
                if all(w[k] is not None for k in range(1, n + 1)):
                    F[f"A average of last {n}" + s] = st.mean(w[k] for k in range(1, n + 1)) + G
    F["B last half's average price x new tonnes"] = rev(1, 1) * q1 + g
    F["B main, tax left in"] = rev(1, 1) * q1 * ratio(p, back(p, 1), usd, tax=False) + g
    F["B main, no currency step"] = rev(1, 1) * q1 * ratio(p, back(p, 1), False) + g
    F["B main, gold not split out"] = rev(1, 0) * q1 * pr[1]
    if q2:
        F["B year-ago average price x new tonnes"] = rev(2, 1) * q2 + g
        F["B year-ago average price x new tonnes x price"] = rev(2, 1) * q2 * pr[2] + g
        F["B mean of the last two average prices x new tonnes"] = (rev(1, 1) * q1 + rev(2, 1) * q2) / 2 + g
    return F


def table(cells, title, show=None):
    """cells: list of (company, period). Prints every forecast; returns names of the hardest A and B."""
    n = len(cells)
    res = {}
    for c, p in cells:
        a = float(REV[(c, p)]["revenue"])
        for k, f in FC[(c, p)].items():
            res.setdefault(k, {})[(c, p)] = abs(f / a - 1)
    full = {k: v for k, v in res.items() if len(v) == n}
    miss = {k: st.mean(v.values()) for k, v in full.items()}
    wins = lambda x, y, z=cells: sum(full[x][q] < full[y][q] for q in z)
    hA = min((k for k in full if k[0] == "A"), key=miss.get)
    hB = min((k for k in full if k[0] == "B"), key=miss.get)
    last = sorted(cells, key=lambda q: q[1])[-8:]
    print(f"\n== {title}: {n} results in {len({p for _, p in cells})} different half-years")
    print(f"   main: average miss {miss['main']:.1%}")
    for lab, h in (("hardest without tonnes (grade A)", hA), ("hardest shorter form (grade B)", hB)):
        print(f"   {lab}: {h}: {miss[h]:.1%}; main wins {wins('main', h)} of {n}, last {len(last)}: {wins('main', h, last)}; main's miss {1 - miss['main'] / miss[h]:+.0%} smaller")
    print(f"   best shorter form against hardest without tonnes: wins {wins(hB, hA)} of {n}")
    if show:
        for k in sorted(miss, key=miss.get):
            print(f"     {miss[k]:7.1%}  main wins {wins('main', k):2d}  {k}")
        for k in sorted(set(res) - set(full)):
            print(f"     (only {len(res[k])} of {n})  {k}")
    return hA, hB


FC = {}
for (c, p), r in sorted(REV.items()):
    if r["revenue"]:
        f = forecasts(c, p)
        if f:
            FC[(c, p)] = f
counted = lambda c: [(k, p) for k, p in FC if k == c and ("2017H1" <= p <= "2019H2" if c == "MMC" else "2018H1" <= p <= "2019H2") or k == c and p >= "2024H1"]

if __name__ == "__main__":
    print("months filled by a straight line:", filled)
    M, L = counted("MMC"), counted("HIDILI")
    hA, hB = table(M, "Mongolian Mining, counted half-years", True)
    print("\n   half-year  reported    main   miss |  hardest A  miss | hardest B miss | tonnes ratio, price ratio")
    for q in M:
        a, f = float(REV[q]["revenue"]), FC[q]
        t = TON[q]
        print(f"   {q[1]}   {a:9.1f} {f['main']:8.1f} {f['main'] / a - 1:+6.1%} | {f[hA]:8.1f} {f[hA] / a - 1:+6.1%} | {f[hB]:8.1f} {f[hB] / a - 1:+6.1%} | {float(t['tonnes']) / float(t['tonnes_last_half']):.2f} {ratio(q[1], back(q[1], 1), True):.2f}  lead {t['forecast_date']} to {REV[q]['release']}{'  seen' if q in SEEN else ''}")
    for d in M:
        rest = [q for q in M if q != d]
        e = {k: st.mean(abs(FC[q][k] / float(REV[q]["revenue"]) - 1) for q in rest) for k in FC[M[-1]] if all(k in FC[q] for q in rest)}
        h = min((k for k in e if k[0] == "A"), key=e.get)
        print(f"   without {d[1]}: main {e['main']:.1%}, hardest A {e[h]:.1%} ({h})")
    if L:
        table(L, "Hidili, counted half-years", True)
        for q in L:
            a, f = float(REV[q]["revenue"]), FC[q]
            print(f"   {q[1]}   {a:9.1f} {f['main']:8.1f} {f['main'] / a - 1:+6.1%}  lead {TON[q]['forecast_date']} to {REV[q]['release']}")
        table(M + L, "Both companies", False)
    ns = [q for q in M if q not in SEEN]
    if len(ns) != len(M):
        table(ns, "Mongolian Mining, only half-years nobody had seen")
    for c in ("MMC", "HIDILI"):
        a = [q for q in FC if q[0] == c]
        if a:
            table(a, c + ", all half-years with a forecast, 2020 to 2023 included")

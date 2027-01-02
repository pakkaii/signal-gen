"""Scores the rule fixed in frozen_choices.json. Reads from data/ (not tracked): revenue.csv (quarter, revenue, printed, base_only), restated.csv (quarter, revenue, printed), flags.csv (quarter, reason),
flow_h.csv (utc, m3s), flow_d.csv (date, m3s), price_h.csv (utc, eur), price_d.csv (date, eur), eurofxref-hist.zip, reservoir.csv (date, fill), zone.csv (month, mwh); and dates.csv (tracked: quarter, results).
Prints averages and wins only; quarter by quarter goes to data/out_periods.csv. A quarter is a number: year x 4 + 0..3."""
import csv, datetime as dt, io, json, pathlib, sys, zipfile
from zoneinfo import ZoneInfo
H = pathlib.Path(__file__).resolve().parent; C = json.load(open(H / "frozen_choices.json", encoding="utf-8")); SHARE = C["energy"]["s"]
OSLO, UTC, day = ZoneInfo("Europe/Oslo"), dt.timezone.utc, dt.date.fromisoformat
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf-8"))) if (H / p).exists() else []
mean = lambda x: sum(x) / len(x)
ix = lambda s: int(s[:4]) * 4 + int(s[5]) - 1                     # '2018Q1' -> number
nm = lambda q: f"{q // 4}Q{q % 4 + 1}"
first = lambda q: dt.date(q // 4, q % 4 * 3 + 1, 1)
days = lambda q: [first(q) + dt.timedelta(i) for i in range((first(q + 1) - first(q)).days)]
LAST = ix("2026Q3")

# ---------- inputs ----------
REV = {ix(r["quarter"]): (float(r["revenue"]), day(r["printed"])) for r in rd("data/revenue.csv")}
NEW = {ix(r["quarter"]): (float(r["revenue"]), day(r["printed"])) for r in rd("data/restated.csv")}
FLAG = {ix(r["quarter"]): r["reason"] for r in rd("data/flags.csv")}
RES = {ix(r["quarter"]): day(r["results"]) for r in rd("dates.csv")}
QD = {day(r["date"]): float(r["m3s"]) for r in rd("data/flow_d.csv")}
QH = {r["utc"]: float(r["m3s"]) for r in rd("data/flow_h.csv")}
PD = {day(r["date"]): float(r["eur"]) for r in rd("data/price_d.csv")}
PH = {r["utc"]: float(r["eur"]) for r in rd("data/price_h.csv")}
RD = {day(r["date"]): float(r["fill"]) for r in rd("data/reservoir.csv")}
ZM = {r["month"]: float(r["mwh"]) for r in rd("data/zone.csv")}
with zipfile.ZipFile(H / "data/eurofxref-hist.zip") as z:
    FX = {day(r["Date"]): float(r["NOK"]) for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")) if r["Date"] >= "2007" and r["NOK"].strip() not in ("", "N/A")}
def near(T, d, back=10):
    """value of day d, or the last one known before it"""
    for i in range(back + 1):
        v = T.get(d - dt.timedelta(i))
        if v is not None: return v
    raise KeyError(d)
def flow_day(d):
    if d in QD: return QD[d]
    a = next((d - dt.timedelta(i) for i in range(1, 6) if d - dt.timedelta(i) in QD), None); b = next((d + dt.timedelta(i) for i in range(1, 6) if d + dt.timedelta(i) in QD), None)
    if a is None or b is None or (b - a).days > 6: raise KeyError(f"flow gap at {d}")
    return QD[a] + (QD[b] - QD[a]) * (d - a).days / (b - a).days


# ---------- energy and value ----------
def work(d): return .5 if dt.date(2025, 10, 1) <= d <= dt.date(2025, 12, 31) else 0. if dt.date(2026, 5, 16) <= d <= dt.date(2026, 11, 15) else 1.
def kwh(q, d, s=SHARE, cap=True, flat=True, stop=True):
    """kWh an hour from a flow q (m3/s) at the gauge"""
    q *= s; lim = (lambda x, c: min(x, c)) if cap else (lambda x, c: x)
    return 3600 * (.146 * lim(q, 124) + (.0247 * lim(q, 140) * (work(d) if stop else 1) if flat else 0))
MEMO, FILLED = {}, {}
def V(q, hourly=True, fx=True, **k):
    """million kroner (or euros) of the quarter's river at the day-ahead price"""
    key = (q, hourly, fx, *sorted(k.items()))
    if key not in MEMO:
        t = 0; n = m = 0
        for d in days(q):
            r = near(FX, d) if fx else 1; qd, pd = flow_day(d), PD[d]
            if not hourly: t += 24 * kwh(qd, d, **k) * pd * r; continue
            h = dt.datetime(d.year, d.month, d.day, tzinfo=OSLO).astimezone(UTC); e = d + dt.timedelta(1); e = dt.datetime(e.year, e.month, e.day, tzinfo=OSLO).astimezone(UTC)
            while h < e:
                u = h.strftime("%Y-%m-%dT%H"); n += 1; m += u not in QH or u not in PH
                t += kwh(QH.get(u, qd), d, **k) * PH.get(u, pd) * r; h += dt.timedelta(hours=1)
        MEMO[key] = t / 1e9
        if hourly: FILLED[q] = m / n
    return MEMO[key]
def E(q, **k):
    """GWh of the quarter's river, from daily flows"""
    key = ("E", q, *sorted(k.items()))
    if key not in MEMO: MEMO[key] = sum(24 * kwh(flow_day(d), d, **k) for d in days(q)) / 1e6
    return MEMO[key]
def P(q): return MEMO.setdefault(("P", q), mean([PD[d] * near(FX, d) for d in days(q)]))             # plain average price, kroner per MWh
def PE(q): return MEMO.setdefault(("PE", q), mean([PD[d] for d in days(q)]))
def N(q):
    """normal water: the same quarter of the 10 years before, with today's stops"""
    def one(g):
        sh = [work(d) for d in days(q)]; f = [flow_day(d) for d in days(g)]; w = mean(sh)
        return sum(24 * 3600 * (.146 * min(SHARE * x, 124) + .0247 * min(SHARE * x, 140) * w) for x in f) / 1e6
    return MEMO.setdefault(("N", q), mean([one(q - 4 * i) for i in range(1, 11)]))
def R(q): return MEMO.setdefault(("R", q), mean([near(RD, d) for d in days(q)]))
def S(q): return near(RD, first(q))
def Z(q):
    a = q % 4 * 3 + 1; return sum(ZM[f"{q // 4}-{m:02d}"] for m in range(a, a + 3))


# ---------- company ----------
def rev(g, D):
    """first print of quarter g on day D, or a newer print differing by 5% or more"""
    if g not in REV or REV[g][1] > D: return None
    v = REV[g][0]
    if g in NEW and NEW[g][1] <= D and abs(NEW[g][0] / v - 1) >= .05: v = NEW[g][0]
    return v
INLINE = {ix(r["quarter"]) for r in rd("data/outlook_quarters.csv")}      # list moved to a local file before publishing: private-use paper
def words(h, D):
    if h not in INLINE: return None
    y = h - h % 4; left = [q for q in range(h, y + 4)]
    return (sum(rev(q - 4, D) for q in range(y, y + 4)) - sum(rev(q, D) for q in range(y, h))) * rev(h - 4, D) / sum(rev(q - 4, D) for q in left)


def bases(x, h):
    L = x[h - 1]; av = lambda qs: mean([x[q] for q in qs if q in x])
    a = {"last quarter": L, **{f"average of last {n}": av(range(h - n, h)) for n in (2, 3, 4, 6, 8)}}
    b = {"year ago": x[h - 4], "same quarter of 2 years": av([h - 4, h - 8]), "same quarter of 3 years": av([h - 4, h - 8, h - 12])}
    b["year ago x latest growth"] = x[h - 4] * L / x[h - 5] if h - 5 in x else x[h - 4]
    b["last x season"] = L * x[h - 4] / x[h - 5] if h - 5 in x else L
    return a, b
def rivals(h, D):
    old = {g: v for g in range(h - 12, h) for v in [rev(g, D)] if v is not None}; zone = h >= ix("2024Q1")
    ser = {"as it is": (lambda g: 1, 1), "price": (P, P(h)), "normal water": (E, N(h)), "normal water x price": (lambda g: E(g) * P(g), N(h) * P(h)),
           "reservoirs": (R, R(h)), "reservoirs x price": (lambda g: R(g) * P(g), R(h) * P(h)), "reservoirs at start": (S, S(h)), "reservoirs at start x price": (lambda g: S(g) * P(g), S(h) * P(h)),
           "river of the quarter before x price": (lambda g: E(g - 1) * P(g), E(h - 1) * P(h)), "zone output x price": ((lambda g: Z(g) * P(g), Z(h) * P(h)) if zone else (P, P(h)))}
    O = {}
    for mv, (past, now) in ser.items():
        X = {g: past(g) for g in old}; x = {g: v / X[g] for g, v in old.items()}
        if h - 1 not in x: x[h - 1] = x[max(x)]                   # fourth quarters of 2017 and 2019 were not found: the newest quarter in print stands in
        a, b = bases(x, h)
        for n, v in {**a, **b}.items(): O[(n, mv)] = v * now
        for i in a:
            for j in b: O[(f"half {i}, half {j}", mv)] = (a[i] + b[j]) / 2 * now
        if mv in ("price", "normal water x price", "zone output x price"):
            for k in (4, 8): g = [q for q in range(h - k, h) if q in old]; O[(f"last {k} pooled", mv)] = sum(old[q] for q in g) / sum(X[q] for q in g) * now
    for n in [n for n, mv in O if mv == "as it is"]: O[(n, "half of the price move")] = (O[(n, "as it is")] + O[(n, "price")]) / 2
    w = words(h, D)
    for n in [n for n, mv in O if mv == "as it is"]:
        for mv in ("as it is", "price"):
            v = O[(n, mv)]; O[(n, mv + " | company's words")] = w if w else v; O[(n, mv + " | half company's words")] = (w + v) / 2 if w else v
    return O
def ours(h, D, hourly=True):
    y, L = h - 4, h - 1; r = rev(y, D); f = lambda g, **k: V(g, hourly, **k); o = {"OURS": r * f(h) / f(y)}
    o["B1 daily prices and flow"] = r * V(h, False) / V(y, False); o["B2 quarter averages"] = r * E(h) * P(h) / (E(y) * P(y)); o["B3 flow alone"] = r * E(h) / E(y); o["B4 price alone"] = r * P(h) / P(y)
    o["B5 no turbine limit"] = r * f(h, cap=False) / f(y, cap=False); o["B6 euro only"] = r * f(h, fx=False) / f(y, fx=False); o["B7 no area share"] = r * f(h, s=1) / f(y, s=1)
    o["B8 Bøylefoss only"] = r * f(h, flat=False) / f(y, flat=False); o["B9 no downtime rule"] = r * f(h, stop=False) / f(y, stop=False)
    q = L if rev(L, D) is not None else max(g for g in REV if g < h and rev(g, D) is not None)
    o["B10 last quarter"] = rev(q, D) * V(h, False) / V(q, False); o["B11 half B10, half ours"] = (o["B10 last quarter"] + o["OURS"]) / 2
    g = [i for i in range(h - 4, h) if rev(i, D) is not None]; o["B12 last four pooled"] = V(h, False) * sum(rev(i, D) for i in g) / sum(V(i, False) for i in g)
    o["B13 no base at all"] = f(h); o["B14 half of the move"] = (r + o["OURS"]) / 2
    return o


def verdict(w, n, l8, mo, mr, cap=True):
    if n < 12: return "too few"
    f = lambda w, l: w / n >= .7 and l >= 5 and mo < mr
    if f(w, l8): return ("caution (bar for worth building met, capped)" if cap else "worth building") if f(w - 1, l8 - 1) else "caution (one flipped win loses the bar)"
    return "caution" if mo <= .9 * mr and w / n >= .5 else "skip"
def build():
    rows = []
    for h in [*range(ix("2018Q1"), ix("2018Q3") + 1), *range(ix("2019Q1"), ix("2019Q3") + 1), *range(ix("2022Q1"), LAST + 1)]:
        D = first(h + 1) + dt.timedelta(4); mid = 2020 <= h // 4 <= 2023
        if mid and rev(h - 4, D) is None: continue                # amendment 1: no figures of 2021 by quarter
        o = ours(h, D, not mid); why = FLAG.get(h, ""); lead = (RES[h] - D).days if h in RES else None
        if lead is not None and lead < 5: why += " lead"
        if not mid and max(FILLED[h], FILLED[h - 4]) > .1: why += " gaps"
        rows.append(dict(h=h, act=REV[h][0], lead=lead, mid=mid, ok=not why.strip(), why=why.strip(), f=o, r=rivals(h, D)))
    return rows


def main():
    rows = build(); K = [r for r in rows if r["ok"] and not r["mid"]]; names = list(K[0]["r"]); O = lambda r: r["f"]["OURS"]
    late = lambda n: "zone" in n[1]
    print("quarters worked out", len(rows), "| counted", len(K), "| left out outside 2020 to 2023", sum(not r["ok"] and not r["mid"] for r in rows), "| lead", sorted(r["lead"] for r in K if r["lead"] is not None), "| simple forecasts", len(names) + 1)
    print("largest share of hours filled from daily values:", f"{100 * max(FILLED.values()):.2f}%")
    miss = lambda Q, f, m: mean([abs(f(r) - r["act"]) / (r["act"] if m == 0 else 1) for r in Q]) / (1 if m == 0 else mean([r["act"] for r in Q])); hard = []
    for m in (0, 1):
        rank = sorted(names, key=lambda n: miss(K, lambda r: r["r"][n], m)); a = rank[0]; b = next(n for n in rank if n[0] != a[0] and n[1] != a[1]); b2 = next(n for n in rank if n != a and (n[0] != a[0] or n[1] != a[1]))
        duos = []
        for i, x in enumerate((b, b2)):
            d = (f"average of the two hardest ({i + 1})", f"{a} + {x}"); duos.append(d)
            for r in rows: r["r"][d] = (r["r"][a] + r["r"][x]) / 2
        h = min([a, *duos], key=lambda n: miss(K, lambda r: r["r"][n], m)); hard.append(h)
        print(f"\n== measure {m + 1}: {'share of the quarter itself' if m == 0 else 'share of the average quarter'} ==\nhardest without the quarter's river:", h)
        for n in rank[:8]: print(f"   {100 * miss(K, lambda r: r['r'][n], m):5.1f}%  {n[0]} | {n[1]}")
        for lab, ok in (("nothing but past figures", lambda n: n[1] == "as it is"), ("with the price", lambda n: n[1] in ("price", "half of the price move")), ("with normal water", lambda n: "normal" in n[1]), ("with reservoirs", lambda n: "reserv" in n[1]), ("with zone output", lambda n: "zone" in n[1]), ("with the company's words", lambda n: "words" in n[1]), ("surely in print on the day", lambda n: not late(n))):
            q = min((n for n in names if ok(n)), key=lambda n: miss(K, lambda r: r["r"][n], m)); print(f"  hardest {lab}: {100 * miss(K, lambda r: r['r'][q], m):.1f}%", q)

        def line(tx, Q, f=O, riv=None):
            riv = riv or (lambda r: r["r"][h])
            if not Q: return
            w = [abs(f(r) - r["act"]) < abs(riv(r) - r["act"]) for r in Q]; mo, mr = miss(Q, f, m), miss(Q, riv, m); v = verdict(sum(w), len(w), sum(w[-8:]), mo, mr)
            print(f"  {tx:<46} {sum(w):>2} of {len(w):<2} last8 {sum(w[-8:])}  {100 * mo:5.1f}% vs {100 * mr:5.1f}%  {v}"); return verdict(sum(w), len(w), sum(w[-8:]), mo, mr, False)
        print("  without the cap:", line("VERDICT: ours v hardest, counted", K)); print(" views")
        for tx, Q in {"last 8": K[-8:], "2018 and 2019 (revenue not seen before)": [r for r in K if r["h"] < ix("2020Q1")], "from 2024 (revenue seen before)": [r for r in K if r["h"] >= ix("2024Q1")], "2022 and 2023 (not counted, daily prices)": [r for r in rows if r["mid"]]}.items(): line(tx, Q)
        for n in (("year ago", "as it is"), ("last quarter", "as it is"), ("year ago", "price"), ("half last quarter, half year ago", "as it is"), ("year ago", "normal water x price"), ("last 4 pooled", "zone output x price")): line("ours v " + " | ".join(n), K, riv=lambda r: r["r"][n])
        lo = []
        for i in range(len(K)):
            Q = K[:i] + K[i + 1:]; w = [abs(O(r) - r["act"]) < abs(r["r"][h] - r["act"]) for r in Q]; lo.append((sum(w), miss(Q, O, m) / miss(Q, lambda r: r["r"][h], m)))
        print(f" leaving out any one quarter (range only): wins {min(x[0] for x in lo)} to {max(x[0] for x in lo)} of {len(K) - 1}, our miss / rival's {min(x[1] for x in lo):.2f} to {max(x[1] for x in lo):.2f}")
        print(" grade B: each shorter form v hardest without the river")
        for n in K[-1]["f"]: line(n, K, f=lambda r: r["f"][n])
        print(" grade B: ours v each shorter form")
        for n in K[-1]["f"]:
            if n != "OURS": line(n, K, riv=lambda r: r["f"][n])
    with open(H / "data/out_periods.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g); fn = list(K[-1]["f"]); w.writerow(["quarter", "counted", "why", "lead", "actual", *fn, "hard1", "hard2"])
        for r in rows: w.writerow([nm(r["h"]), r["ok"] and not r["mid"], r["why"], r["lead"], r["act"], *[round(r["f"][n], 1) for n in fn], *[round(r["r"][x], 1) for x in hard]])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main()

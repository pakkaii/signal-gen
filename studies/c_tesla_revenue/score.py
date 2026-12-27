"""Scores the frozen formulas. Inputs: signals.csv, prints.csv, outlook.csv, dates.csv. Rules: frozen_choices.json."""
import csv, datetime as dt, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent
D = dt.date.fromisoformat
rd = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
QS = [f"{y}Q{q}" for y in range(2013, 2027) for q in (1, 2, 3, 4)]
back = lambda q, n: QS[QS.index(q) - n]
CAND = [q for q in QS if ("2015Q1" <= q <= "2019Q4") or ("2024Q1" <= q <= "2026Q3")]
OUT = {"2016Q3", "2018Q1"}
sig = {r["quarter"]: r for r in rd("signals.csv")}
dates = {r["quarter"]: r for r in rd("dates.csv")}
num = lambda q, k: float(sig[q][k]) if q in sig and sig[q].get(k) not in (None, "") else None
prints = {}
for r in rd("prints.csv"):                      # line, quarter, value (million USD), print_date
    prints.setdefault((r["line"], r["quarter"]), []).append((D(r["print_date"]), float(r["value"])))
for v in prints.values(): v.sort(key=lambda x: x[0])
out_rows = {}
for r in rd("outlook.csv"): out_rows.setdefault(r["quarter"], []).append(r)   # quarter, scope, basis, value

def first(line, q): return prints[(line, q)][0][1]
def R(line, q, asof):
    p = [v for d, v in prints.get((line, q), []) if d <= asof]
    return p[-1] if p else None
def cutoff(q): return D(dates[q]["first_release"]) - dt.timedelta(days=5)
def days(q):
    y, k = int(q[:4]), int(q[5])
    s = lambda y, k: dt.date(y + (k > 4), 1 + 3 * ((k - 1) % 4), 1)
    return (s(y, k + 1) - s(y, k)).days

def outlook(q, mode):
    """(total, sx, m3) of the company's outlook for q, or None."""
    rows = out_rows.get(q, [])
    if not rows: return None
    y, k = q[:4], int(q[5]); got = {}
    for r in rows:
        col = {"total": "deliveries", "sx": "sx", "m3": "m3"}[r["scope"]]
        v = float(r["value"])
        if r["basis"] == "quarter": x = v
        else:
            ks = range(1, 5) if r["basis"] == "year" else ((1, 2) if k <= 2 else (3, 4))
            done = sum(num(f"{y}Q{j}", col) for j in ks if j < k); rest = [j for j in ks if j >= k]
            if mode == "even": x = (v - done) / len(rest)
            else:
                b = {j: num(f"{int(y)-1}Q{j}", col) for j in rest}
                x = (v - done) * b[k] / sum(b.values())
        if x <= 0: return None
        got[r["scope"]] = x
    if "total" in got: return got["total"], None, None
    p = back(q, 1)
    sx = got.get("sx", num(p, "prod_sx")); m3 = got.get("m3", num(p, "prod_m3"))
    return sx + m3, sx, m3

def forecasts(line, q):
    a = cutoff(q); r = {n: R(line, back(q, n), a) for n in range(1, 7)}
    c = lambda n, k="deliveries": num(back(q, n), k)
    w = lambda n: 2 * c(n, "sx") + c(n, "m3")
    def nl(n):
        s = c(n, "lease_pct"); return None if s is None else c(n) * (1 - s / 100)
    f = {"MAIN": r[1] * c(0) / c(1), "S1": r[1] * w(0) / w(1),
         "S2": c(0) * sum(r[n] for n in (1, 2, 3, 4)) / sum(c(n) for n in (1, 2, 3, 4)) }
    f["S3"] = r[1] * nl(0) / nl(1) if nl(0) and nl(1) else f["MAIN"]
    av = lambda n: sum(r[i] for i in range(1, n + 1)) / n
    A = {"A01_last_quarter": r[1], "A02_year_ago": r[4], "A03_mean_last_and_year_ago": (r[1] + r[4]) / 2,
         "A04_year_ago_x_latest_growth": r[4] * r[1] / r[5], "A05_average_3": av(3), "A06_average_4": av(4), "A07_average_6": av(6),
         "A08_last_plus_season_in_dollars": r[1] + r[4] - r[5], "A09_trend": r[1] + (r[1] - r[5]) / 4,
         "A10_mean_of_last_and_A04": (r[1] + r[4] * r[1] / r[5]) / 2, "A11_last_x_days": r[1] * days(q) / days(back(q, 1)),
         "A12_last_production": r[1] * c(1, "production") / c(1) if c(1, "production") else r[1]}
    for m, i in (("even", 13), ("season", 16)):
        o = outlook(q, m)
        for j, (n, fb) in enumerate((("last", r[1]), ("mean", (r[1] + r[4]) / 2), ("avg4", av(4)))):
            A[f"A{i+j}_outlook_{m}_else_{n}"] = r[1] * o[0] / c(1) if o else fb
        ww = r[1] if not o else (r[1] * o[0] / c(1) if o[1] is None else r[1] * (2 * o[1] + o[2]) / w(1))
        A[f"A{19 if m == 'even' else 20}_outlook_{m}_2_to_1_else_last"] = ww
    A["A21_mean_of_A13_and_last"] = (A["A13_outlook_even_else_last"] + r[1]) / 2
    A["A22_mean_of_A16_and_last"] = (A["A16_outlook_season_else_last"] + r[1]) / 2
    b1 = r[4] * c(0) / c(4)
    pr = r[1] * c(0, "production") / c(1, "production") if c(0, "production") and c(1, "production") else f["MAIN"]
    B = {"B1_year_ago_x_growth_in_count": b1, "B2_revenue_per_car_4_quarters": f["S2"], "B3_production_instead": pr,
         "B4_half_the_change": r[1] * (1 + (c(0) / c(1) - 1) / 2), "B5_mean_of_main_and_B1": (f["MAIN"] + b1) / 2}
    return f, A, B

def verdict(n, w, l8, m, h):
    if n < 12: return "too few quarters to judge"
    full = lambda w, l8: w / n >= .7 and l8 >= 5 and m < h
    if full(w, l8): return "worth building" if full(w - 1, l8 - 1) else "build with caution (one flipped win breaks it)"
    return "build with caution" if m <= .9 * h and w / n >= .5 else "skip"

def table(line, qs, name, F, ours="MAIN", show=True):
    act = {q: first(line, q) for q in qs}
    miss = lambda g, k, q: abs(F[q][g][k] - act[q]) / act[q]
    mean = lambda g, k: st.mean(miss(g, k, q) for q in qs)
    m = mean(0, ours); print(f"\n== {line} | {name} | {ours} | n={len(qs)} | our miss {m:.2%}, middle {st.median(miss(0, ours, q) for q in qs):.2%}")
    for g, nm in ((1, "A"), (2, "B")):
        rk = sorted(F[qs[0]][g], key=lambda k: mean(g, k)); h = rk[0]
        win = [miss(0, ours, q) < miss(g, h, q) for q in qs]
        print(f" grade {nm}: hardest {h} miss {mean(g, h):.2%} | won {sum(win)}/{len(qs)} | last 8 {sum(win[-8:])} (miss {st.mean(miss(0, ours, q) for q in qs[-8:]):.2%} v {st.mean(miss(g, h, q) for q in qs[-8:]):.2%}) | {verdict(len(qs), sum(win), sum(win[-8:]), m, mean(g, h))}")
        if show:
            for k in rk: print(f"    {k:44s} {mean(g, k):7.2%}  we win {sum(miss(0, ours, q) < miss(g, k, q) for q in qs)}")
    return rk

if __name__ == "__main__":
    for line in ("automotive", "total"):
        F, skipped = {}, []
        for q in CAND:
            try:
                assert D(sig[q]["notice_date"]) <= cutoff(q), "notice late"
                if line == "automotive": F[q] = forecasts(line, q)
                else:
                    f, A, B = forecasts(line, q); fa = forecasts("automotive", q)[0]; a = cutoff(q); p = back(q, 1)
                    rest = R("total", p, a) - R("automotive", p, a)
                    F[q] = ({k: v + rest for k, v in fa.items()}, A, B)
                first(line, q)
            except Exception as e: F.pop(q, None); skipped.append((q, repr(e)))
        print("\n########", line, "| left out for missing data:", skipped)
        al = [q for q in CAND if q in F]; cnt = [q for q in al if q not in OUT]
        table(line, cnt, "COUNTED", F)
        for s in ("S1", "S2", "S3"): table(line, cnt, "counted", F, s, False)
        for nm, sub in (("all candidates", al), ("from 2016Q4", [q for q in cnt if q >= "2016Q4"]), ("from 2018Q2", [q for q in cnt if q >= "2018Q2"]),
                        ("2015-2019", [q for q in cnt if q < "2020"]), ("2024 on", [q for q in cnt if q > "2020"]), ("2026 only (not remembered)", [q for q in cnt if q >= "2026"])):
            if sub: table(line, sub, nm, F, "MAIN", False)
        if line == "automotive":
            hard = min(F[cnt[0]][1], key=lambda k: st.mean(abs(F[q][1][k] - first(line, q)) / first(line, q) for q in cnt))
            print("\nquarter lead actual main S1 hardestA(" + hard + ") | misses signed main, S1, hardest")
            for q in al:
                a = first(line, q); v = [F[q][0]["MAIN"], F[q][0]["S1"], F[q][1][hard]]
                print(q, (D(dates[q]["first_release"]) - D(sig[q]["notice_date"])).days, f"{a:.0f}", *(f"{x:.0f}" for x in v), "|", *(f"{x/a-1:+.1%}" for x in v), "OUT" if q in OUT else "")
            print("\nleave one quarter out:")
            for q in cnt:
                s = [x for x in cnt if x != q]; act = {x: first(line, x) for x in s}
                ms = lambda g, k: st.mean(abs(F[x][g][k] - act[x]) / act[x] for x in s)
                h = min(F[s[0]][1], key=lambda k: ms(1, k)); w = [abs(F[x][0]["MAIN"] - act[x]) < abs(F[x][1][h] - act[x]) for x in s]
                print(f"  without {q}: {sum(w)}/{len(s)} last8 {sum(w[-8:])} {ms(0,'MAIN'):.2%} v {ms(1,h):.2%} {h} {verdict(len(s), sum(w), sum(w[-8:]), ms(0,'MAIN'), ms(1,h))}")

"""Independent review of the Enex test: my own reading of frozen_choices.json, written before score.py was opened.
Reads the energy commission's workbook straight from data/ and the reported figures from enex.csv and copec.csv."""
import csv, datetime as dt, pathlib, statistics as st
import openpyxl
H = pathlib.Path(__file__).resolve().parent
S, YA, REL = {}, {}, {}
for r in csv.DictReader(open(H / "enex.csv", encoding="utf-8")):
    S[r["period"]], YA[r["period"]], REL[r["period"]] = float(r["sales_mch"]), float(r["year_ago_same_release_mch"]), dt.date.fromisoformat(r["release_date"])
CO = {r["period"]: r for r in csv.DictReader(open(H / "copec.csv", encoding="utf-8"))}

def back(q, n):
    i = int(q[:4]) * 4 + int(q[5]) - 1 - n
    return f"{i // 4}Q{i % 4 + 1}"

def end(q):
    y, k = int(q[:4]), int(q[5])
    return dt.date(y + (k == 4), k * 3 % 12 + 1, 1) - dt.timedelta(1)

ROWS = []
for r in openpyxl.load_workbook(H / "data/cne/margen_rm.xlsx", data_only=True)["Serie Histórica"].iter_rows(min_row=6, max_col=12, values_only=True):
    if isinstance(r[1], dt.datetime):
        ROWS.append((r[1].date(), r[3], r[5], r[7], r[8], r[9], r[11]))

def prices(w=0.4, cut=0, by_day=False, col="station"):
    """Quarter averages. cut = last weeks of each quarter unread. by_day = split a week over two quarters by its days."""
    acc = {}
    for d, pg, pd, a, b, c, di in ROWS:
        vals = (a, b, c, di) if col == "station" else (pg, pd)
        if any(not isinstance(x, (int, float)) for x in vals): continue
        v = w * (a + b + c) / 3 + (1 - w) * di if col == "station" else w * pg + (1 - w) * pd
        for k in (range(7) if by_day else (0,)):
            e = d + dt.timedelta(k)
            acc.setdefault(f"{e.year}Q{(e.month + 2) // 3}", []).append(v)
    return {q: st.mean(v[:len(v) - cut] if cut else v) for q, v in acc.items()}

def m(q, P, P_now=None):
    p, l, l5 = back(q, 4), back(q, 1), back(q, 5)
    now = P_now or P
    return S[p] * now[q] / P[p] * (S[l] / YA[l]) / (P[l] / P[l5])

def rivals(q, P, P_now=None):
    now = P_now or P
    p, l = back(q, 4), back(q, 1)
    return {"R1 last quarter": S[l], "R2 year ago": S[p], "R3 year ago x latest growth": S[p] * S[l] / YA[l], "R4 half and half": (S[p] + S[l]) / 2,
            "R5 year ago x price": S[p] * now[q] / P[p], "R6 last quarter x price": S[l] * now[q] / P[l]}

def usable(q):
    return all(back(q, n) in S for n in (0, 1, 4)) and max(REL[back(q, 1)], REL[back(q, 4)]) <= end(q) + dt.timedelta(10)

SPAN = [f"{y}Q{k}" for y in range(2014, 2027) for k in range(1, 5)]
COUNT = [q for q in SPAN if ("2014Q4" <= q <= "2019Q4" or q >= "2024Q1") and q in S and usable(q)]
err = lambda f, q: 100 * abs(f - S[q]) / S[q]

def score(qs, f, P, P_now=None, only=None, show=None):
    ours = {q: err(f(q), q) for q in qs}
    rv = {}
    for q in qs:
        for n, v in rivals(q, P, P_now).items():
            if not only or n[:2] in only: rv.setdefault(n, {})[q] = err(v, q)
    hard = min(rv, key=lambda n: st.mean(rv[n].values()))
    w = [ours[q] < rv[hard][q] for q in qs]
    a, b = st.mean(ours.values()), st.mean(rv[hard].values())
    v = "BUILD" if len(qs) >= 12 and sum(w) >= .7 * len(w) and sum(w[-8:]) >= 5 and a < b else "caution" if len(qs) >= 12 and a <= .9 * b and 2 * sum(w) >= len(w) else "too few" if len(qs) < 12 else "skip"
    if show is not None: print(f"{show:<46} n {len(qs):>2} ours {a:5.2f} | {hard:<27} {b:5.2f} | wins {sum(w):>2}, last eight {sum(w[-8:])} | {v}")
    return v, a, b, sum(w), hard, ours, rv

if __name__ == "__main__":
    P = prices(); F = lambda q: m(q, P)
    print("counted", len(COUNT), COUNT[0], COUNT[-1], "| left out:", [q for q in SPAN if ("2014Q4" <= q <= "2019Q4" or "2024Q1" <= q <= "2026Q3") and q not in COUNT])
    v, a, b, w, hard, ours, rv = score(COUNT, F, P, show="MAIN, counted quarters")
    for n in rv: print(f"    {n:<28} {st.mean(rv[n].values()):5.2f}   ours wins {sum(ours[q] < rv[n][q] for q in COUNT)}")
    print("quarter  ours  signed  R5  R6")
    for q in COUNT: print(q, f"{ours[q]:5.1f} {100*(F(q)/S[q]-1):+6.1f} {rv['R5 year ago x price'][q]:5.1f} {rv['R6 last quarter x price'][q]:5.1f}")
    print("\nPrice table against prices.csv, largest gap:", max(abs(P[r["quarter"]] - float(r["station_basket_pesos_per_litre"])) for r in csv.DictReader(open(H / "prices.csv", encoding="utf-8"))))
    j = [(abs(y[k] / x[k] - 1), y[0], k) for x, y in zip(ROWS, ROWS[1:]) if x[0] >= dt.date(2013, 7, 1) for k in (3, 4, 5, 6)]
    print("largest weekly station price moves since July 2013:", [(f"{100*g:.0f}%", str(d), {3: '93', 4: '95', 5: '97', 6: 'diesel'}[k]) for g, d, k in sorted(j, reverse=True)[:6]])
    print("comparative differs from first print:", [q for q in S if back(q, 4) in S and YA[q] != S[back(q, 4)]])

    print("\n-- cuts --")
    touched = ["2014Q4", "2018Q4", "2019Q1", "2019Q2", "2019Q3", "2019Q4"]
    score([q for q in COUNT if q not in touched], F, P, show="without touched quarters")
    score([q for q in COUNT if q not in ("2017Q3", "2026Q1")], F, P, show="without seen quarters, narrow")
    score([q for q in COUNT if q[:4] != "2025" and q not in ("2017Q1", "2017Q2", "2017Q3", "2026Q1")], F, P, show="without seen quarters, wide")
    score([q for q in COUNT if q < "2020"], F, P, show="2014 to 2019"); score([q for q in COUNT if q > "2020"], F, P, show="2024 to 2026")
    score([q for q in COUNT if q != "2017Q4"], F, P, show="without the derived quarter 2017Q4")
    score([q for q in COUNT if q not in ("2017Q4", "2018Q1", "2018Q4", "2019Q1")], F, P, show="without any quarter that uses 2017Q4")
    score(COUNT, F, P, only=("R1", "R2", "R3", "R4"), show="against R1 to R4 only, information")
    alt = lambda name, vals: print(f"{name:<34}", vals)
    alt("drop one quarter, verdicts not skip", [q for q in COUNT if score([x for x in COUNT if x != q], F, P)[0] != "skip"])
    alt("drop one year, verdicts not skip", [y for y in sorted({q[:4] for q in COUNT}) if score([x for x in COUNT if x[:4] != y], F, P)[0] != "skip"])
    print("\n-- one change at a time --")
    for g in range(0, 11):
        X = prices(g / 10); score(COUNT, lambda q: m(q, X), X, show=f"petrol weight {g/10}")
    X = prices(by_day=True); score(COUNT, lambda q: m(q, X), X, show="weeks split by day")
    for c in (1, 2, 4):
        X = prices(cut=c); score(COUNT, lambda q: m(q, P, X), P, X, show=f"last {c} weeks of the forecast quarter unread")
    score(COUNT, lambda q: (m(q, P) + rivals(q, P)["R6 last quarter x price"]) / 2, P, show="other: half M, half last quarter x price")
    score(COUNT, lambda q: S[back(q, 4)] * P[q] / P[back(q, 4)] * ((S[back(q, 1)] / YA[back(q, 1)]) / (P[back(q, 1)] / P[back(q, 5)])) ** .5, P, show="other: half of the latest litre growth")
    E = {}                                       # a tax-like fixed share: price passes through at beta
    for beta in (.6, .7, .8, .9, 1.1, 1.2):
        X = {q: v ** beta for q, v in P.items()}; score(COUNT, lambda q: m(q, X), X, show=f"pass-through {beta} (all forecasts alike)")
    print("\n-- side versions --")
    g = lambda q: int(CO[q]["litres_thousand_m3"]) / int(CO[q]["year_ago_same_release"])
    C = [q for q in COUNT if q in CO and back(q, 1) in CO and (REL[q] - dt.date.fromisoformat(CO[q]["release_date"])).days >= 5]
    print("Copec at least 5 days ahead:", len(C), "| late:", [(q, (REL[q] - dt.date.fromisoformat(CO[q]["release_date"])).days) for q in COUNT if q not in C])
    score(C, lambda q: m(q, P) * g(q) / g(back(q, 1)), P, show="S1 with Copec")
    score(C, lambda q: S[back(q, 4)] * P[q] / P[back(q, 4)] * g(q), P, show="S2 Copec only")
    K = prices(col="parity"); f = lambda x, y: 1 + .69 * (K[x] / K[y] - 1)
    score(COUNT, lambda q: S[back(q, 4)] * f(q, back(q, 4)) * S[back(q, 1)] / YA[back(q, 1)] / f(back(q, 1), back(q, 5)), P, show="S3 refinery")
    L = [(REL[q] - end(q)).days - 10 for q in COUNT]; print("lead in days from quarter end + 10:", min(L), st.median(L), max(L))
    print("\n-- added after reading score.py and results.md --")
    r2 = lambda q: S[back(q, 1)] / YA[back(q, 1)] / (P[back(q, 1)] / P[back(q, 5)])
    T = [q for q in COUNT if back(q, 2) in S and back(q, 6) in P]
    score(T, lambda q: S[back(q, 4)] * P[q] / P[back(q, 4)] * (r2(q) + r2(back(q, 1))) / 2, P, show="litre growth averaged over two quarters")
    X4 = {q: st.mean(P[back(q, i)] for i in range(4)) for q in COUNT}
    N = [q for q in COUNT if back(q, 5) in S]
    score(N, lambda q: sum(S[back(q, i)] / P[back(q, i)] for i in range(1, 5)) / 4 * P[q], P, show="base: mean litres of the last four quarters")
    r7 = [err((S[back(q, 4)] * P[q] / P[back(q, 4)] + S[back(q, 1)] * P[q] / P[back(q, 1)]) / 2, q) for q in COUNT]
    print(f"possible harder rival, half R5 and half R6, both price-adjusted: miss {st.mean(r7):.2f}, ours closer in {sum(ours[q] < x for q, x in zip(COUNT, r7))}")
    k = [q for q in COUNT if q > "2020"]
    for n in ("R5 year ago x price", "R6 last quarter x price"): print("2024 to 2026 against", n, f"{st.mean(rv[n][q] for q in k):.2f}, ours closer in {sum(ours[q] < rv[n][q] for q in k)} of {len(k)}")
    t = [(REL[q] - end(q)).days for q in COUNT]; print("release delay, days from quarter end: min, true middle, max", min(t), st.median(t), max(t), "| sorted", sorted(t))
    for y in ("2014", "2015", "2016", "2017", "2018", "2019", "2023", "2024", "2025"):
        print("four quarters added up", y, round(sum(S[f"{y}Q{i}"] for i in range(1, 5))))

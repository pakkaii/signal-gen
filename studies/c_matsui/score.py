"""Scores the frozen forecasts. Reads revenue.csv (reported side) and, if it exists, monthly.csv
(month, trading_value_bn, margin_loans_bn, commission_m, fx_m, notice_date).
Without monthly.csv only the forecasts that need reported revenue alone are scored.
Run: python -I -X utf8 score.py"""
import calendar
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "revenue.csv", encoding="utf-8")))


def num(x):
    return float(x) if x not in ("", None) else None


R = {r["quarter"]: r for r in rows}


FC = [None]     # the quarter being forecast: reprinted inputs are used once they were public (amendment 1)


def cell(q, c):
    if q not in R:
        return None
    if FC[0] and FC[0] != q and R[q].get(c + "_restated") and R[q]["restated_date"] <= R[back(FC[0], 1)]["release_date"]:
        return num(R[q][c + "_restated"])
    return num(R[q][c])


def rev(q):
    return cell(q, "revenue")


def back(q, n):
    y, k = int(q[:4]), int(q[5]) - 1
    i = y * 4 + k - n
    return f"{i // 4}Q{i % 4 + 1}"


def months(q):
    k = (int(q[5]) - 1) * 3
    return [f"{q[:4]}-{k + i:02d}" for i in (1, 2, 3)]


def days(q):
    return sum(calendar.monthrange(int(m[:4]), int(m[5:]))[1] for m in months(q))


M = {}
if (HERE / "monthly.csv").exists():
    M = {r["month"]: r for r in csv.DictReader(open(HERE / "monthly.csv", encoding="utf-8"))}


def msum(q, col):
    v = [num(M[m][col]) if m in M else None for m in months(q)]
    return None if None in v else sum(v)


def margin(q):
    ms = [months(back(q, 1))[2]] + months(q)
    v = [num(M[m]["margin_loans_bn"]) if m in M else None for m in ms]
    return None if None in v else (v[0] / 2 + v[1] + v[2] + v[3] / 2) / 3


def on_time(q):
    m = months(q)[2]
    return m in M and M[m]["notice_date"] and M[m]["notice_date"] < R[q]["release_date"]


def line(q, c):
    return cell(q, c)


def formula(q, lag=1, use_days=True):
    b, p = back(q, lag), back(q, 1)
    need = [msum(q, "trading_value_bn"), msum(b, "trading_value_bn"), margin(q), margin(b),
            line(b, "equity_commission"), line(b, "interest_income"), rev(p),
            line(p, "equity_commission"), line(p, "interest_income")]
    if None in need or not on_time(q):
        return None
    tv, tvb, mg, mgb, eq, fin, rp, eqp, finp = need
    d = days(q) / days(b) if use_days else 1
    return tv * eq / tvb + mg * fin / mgb * d + (rp - eqp - finp)


def printed(q, scale):
    p = back(q, 1)
    c, f = msum(q, "commission_m"), msum(q, "fx_m")
    if None in (c, f, rev(p), line(p, "commission"), line(p, "fx")) or not on_time(q):
        return None
    rest = rev(p) - line(p, "commission") - line(p, "fx")
    if scale:
        if None in (margin(q), margin(p)):
            return None
        rest *= margin(q) / margin(p)
    return c + f + rest


def ratio(q):
    a, b = msum(q, "trading_value_bn"), msum(back(q, 1), "trading_value_bn")
    r = rev(back(q, 1))
    return r * a / b if None not in (a, b, r) and on_time(q) else None


def growth(q):
    a, b, c = rev(back(q, 4)), rev(back(q, 1)), rev(back(q, 5))
    return a * b / c if None not in (a, b, c) else None


def stand_in(q):
    p = back(q, 1)
    v = [line(q, "commission"), line(q, "fx"), rev(p), line(p, "commission"), line(p, "fx")]
    return None if None in v else v[0] + v[1] + v[2] - v[3] - v[4]


def stand_in_trend(q):
    def rest(x):
        v = [rev(x), line(x, "commission"), line(x, "fx")]
        return None if None in v else v[0] - v[1] - v[2]
    a, b = rest(back(q, 1)), rest(back(q, 2))
    v = [line(q, "commission"), line(q, "fx"), a, b]
    return None if None in v else v[0] + v[1] + a * a / b


F = {"MAIN": formula, "S1": lambda q: formula(q, 1, False), "S2": lambda q: printed(q, True),
     "S3": lambda q: formula(q, 4), "R1": lambda q: rev(back(q, 1)), "R2": lambda q: rev(back(q, 4)),
     "R3": growth, "R4": ratio, "R5": lambda q: printed(q, False), "stand_in": stand_in, "trend": stand_in_trend}
qs = [r["quarter"] for r in rows if r["first_print"] == "yes"]
miss = {}
for q in qs:
    FC[0] = q
    real = num(R[q]["revenue"])
    fc = {k: f(q) for k, f in F.items()}
    miss[q] = {k: None if v is None else v / real - 1 for k, v in fc.items()}
FC[0] = None

print("signed miss, % (blank: inputs not available)")
print("quarter   revenue " + "".join(f"{k:>10}" for k in F))
for q in qs:
    print(f"{q:8}{rev(q):9.0f} " + "".join("          " if miss[q][k] is None else f"{100 * miss[q][k]:10.1f}" for k in F))

counted = [q for q in qs if not "2020" <= q[:4] <= "2023"]
sets = {"counted (outside 2020 to 2023)": counted, "last 8": counted[-8:],
        "counted, without April to June 2024 (accounting change)": [q for q in counted if q != "2024Q2"],
        "from January 2025": [q for q in counted if q >= "2025"],
        "2022 and 2023 (not counted)": [q for q in qs if q not in counted]}
for name, s in sets.items():
    print(f"\n{name}: {len(s)} quarters")
    for k in F:
        v = [abs(miss[q][k]) for q in s if miss[q][k] is not None]
        if v:
            print(f"  {k:9} average miss {100 * sum(v) / len(v):5.2f}%   largest {100 * max(v):5.1f}%   n={len(v)}")

main = [q for q in counted if miss[q]["MAIN"] is not None]
print()
if not main:
    print("MAIN not scored: no monthly.csv (waiting for a ruling on the site's policy).")
else:
    rivals = [k for k in ("R1", "R2", "R3", "R4") if all(miss[q][k] is not None for q in main)]
    avg = {k: sum(abs(miss[q][k]) for q in main) / len(main) for k in rivals}
    hard = min(avg, key=avg.get)
    won = [abs(miss[q]["MAIN"]) < abs(miss[q][hard]) for q in main]
    m = sum(abs(miss[q]["MAIN"]) for q in main) / len(main)
    print(f"MAIN against {hard}: won {sum(won)} of {len(won)}, last 8: {sum(won[-8:])}, miss {100 * m:.2f}% against {100 * avg[hard]:.2f}%")
    both = [q for q in main if miss[q]["R5"] is not None]
    if both:
        for k in ("MAIN", "S2"):
            w = [abs(miss[q][k]) < abs(miss[q]["R5"]) for q in both if miss[q][k] is not None]
            print(f"{k} against R5: won {sum(w)} of {len(w)}")
    if len(main) < 12:
        print("Under 12 counted quarters: too few quarters to judge.")

"""Checks written after the inputs were committed and before the first score was run; tried on invented numbers first.
They cannot raise the verdict: new rivals may only lower it. Same reported figures, same formula, same wins."""
import datetime as dt
import statistics as st

import score as s
from trading_days import quarter_range

M = s.Model()
QS, L8 = M.QS, M.QS[-8:]
base = sum(M.A[q] for q in QS) / len(QS)
WAYS = {"of itself": lambda v, q: abs(v - M.A[q]) / M.A[q], "of average": lambda v, q: abs(v - M.A[q]) / base}


def table(cutf, more=False):
    O, R = {}, {}
    for q in QS:
        cut = cutf(q)
        if M.fee(s.back(q, 1), cut) is None:
            continue
        O[q] = M.ours(q, cut)["main"]
        R[q] = M.rivals(q, cut)[0]
        if more:
            R[q].update(extra(q, cut))
    return O, R


def extra(q, cut):
    """rivals nobody named before the freeze; every input was in print on the cut-off day"""
    f = {i: M.fee(s.back(q, i), cut) for i in range(1, 9)}
    L, e = f[1], {}
    g = L / f[2] if f[2] else 1
    e["new: last x its latest step"] = L * g
    e["new: last x half its latest step"] = L * (1 + (g - 1) / 2)
    e["new: middle of the last 4"] = st.median(v for v in list(f.values())[:4] if v)
    e["new: last x step a year ago, half"] = L * (1 + (f[4] / f[5] - 1) / 2) if f[4] and f[5] else L
    N0, N1, N4 = (M.notice_quarter(s.back(q, i), cut) for i in (0, 1, 4))
    ok = lambda a, b: a[2] and b[2] and a[2] > 0 and b[2] > 0
    e["new: last x revenue of all companies, whatever their number"] = L * N0[2] / N1[2] if ok(N0, N1) else L
    e["new: year ago x revenue of all companies, whatever their number"] = f[4] * N0[2] / N4[2] if ok(N0, N4) and f[4] else L
    c = M.cap(q), M.cap(s.back(q, 1))
    k = c[0] / c[1] if all(c) else 1
    e["new: last x price change squared"] = L * k * k
    e["new: last x price change x its latest step"] = L * k * g
    a, b = quarter_range(q)
    pa, pb = quarter_range(s.back(q, 1))
    e["new: last x step of all companies' revenue, half"] = (e["new: last x revenue of all companies, whatever their number"] + L) / 2
    return e


def duel(O, R, way, qs, h=None, names=None):
    m = WAYS[way]
    qs = [q for q in qs if q in O]
    names = names or list(R[qs[0]])
    avg = lambda n: sum(m(R[q][n], q) for q in qs) / len(qs)
    h = h or min(names, key=avg)
    won = [q for q in qs if m(O[q], q) < m(R[q][h], q)]
    me, r = sum(m(O[q], q) for q in qs) / len(qs), avg(h)
    w8, n8 = len([q for q in won if q in L8]), len([q for q in qs if q in L8])
    return f"won {len(won):2d} of {len(qs):2d}, last 8 {w8} of {n8}, miss {me:6.1%} against {r:6.1%} [{h}] -> {s.grade(len(won), len(qs), me, r, w8, n8)}"


def show(title, O, R, qs=QS, **k):
    print(title)
    for w in WAYS:
        print("   share", w, "|", duel(O, R, w, qs, **k))


five = lambda q: s.day(s.RESULTS[q]) - dt.timedelta(5)
O, R = table(five, True)
show("1. As scored, with the new rivals added", O, R)
for n in [n for n in R[QS[0]] if n.startswith("new")]:
    print("     ", n, "|", " | ".join(duel(O, R, w, QS, h=n) for w in WAYS))
for d in (3, 7):
    after = lambda q, d=d: quarter_range(q)[1] + dt.timedelta(d)
    show(f"2. Forecast made {d} days after the quarter ends (early notices mostly not in print)", *table(after))
show("3. Cut-off one day before the results", *table(lambda q: s.day(s.RESULTS[q]) - dt.timedelta(1)))

print("4. One year left out at a time")
for y in sorted({q[:4] for q in QS}):
    show("  without " + y, O, R, [q for q in QS if q[:4] != y])

print("5. By kind of quarter")
for n in "1234":
    show(f"  quarter {n}", O, R, [q for q in QS if q[5] == n])

rows = s.rows("prints.csv")
G = M.G
M.G = s.Prints([r for r in rows if "dated to" not in r["how"]])      # inputs whose own print day is not seen are taken away
show("6. Without inputs dated to the usual results day", *table(five))
M.G = G
first = {}
for r in rows:
    if r["kind"] == "net":
        first.setdefault(r["period"], []).append(r["printed"])
print("7. Print day of the counted figure in prints.csv, where it is not the results day in score.py:")
for q in QS:
    p = q[:4] + {"1": "Q1", "2": "H1", "3": "Q3" if q[:4] + "Q3" in first else "M9", "4": "FY"}[q[5]]
    if min(first[p]) != s.RESULTS[q]:
        print("  ", q, min(first[p]), s.RESULTS[q])
print("8. Size of moves: the figure changed by more than 15% from the quarter before")
big = [q for q in QS if M.fee(s.back(q, 1), five(q)) and abs(M.A[q] / M.fee(s.back(q, 1), five(q)) - 1) > .15]
show("  large moves", O, R, big)
show("  small moves", O, R, [q for q in QS if q not in big])
same = sum((O[q] - M.fee(s.back(q, 1), five(q))) * (M.A[q] - M.fee(s.back(q, 1), five(q))) > 0 for q in QS)
print(f"   direction right in {same} of {len(QS)}")
print("9. Days between the last trading day of the quarter and the results:",
      sorted((s.day(s.RESULTS[q]) - quarter_range(q)[1]).days for q in QS))

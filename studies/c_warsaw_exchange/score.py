"""Scores both lines. Reads data/revenue.csv and data/volumes.csv (both local). Prints misses in percent only.
revenue.csv: quarter, shares, power_spot, power_fwd, gas_spot, gas_fwd, certs, farm, other, trading, settlement
volumes.csv: quarter, main_book, main_block, nc_book, nc_block, sessions, wig_end, power_spot, power_fwd, gas_spot, gas_fwd, cert_spot, cert_fwd
"""
import csv
import math
import pathlib

H = pathlib.Path(__file__).resolve().parent
F = 0.75
LINES = ["power_spot", "power_fwd", "gas_spot", "gas_fwd", "certs"]


def load(name):
    out = {}
    for r in csv.DictReader(open(H / "data" / name, encoding="utf-8")):
        out[r["quarter"]] = {k: (float(v) if v not in ("", None) else None) for k, v in r.items() if k != "quarter"}
    return out


R, V = load("revenue.csv"), load("volumes.csv")


def back(q, n):
    i = int(q[:4]) * 4 + int(q[5]) - 1 - n
    return f"{i // 4}Q{i % 4 + 1}"


for v in V.values():
    v["certs"] = v["cert_spot"] + v["cert_fwd"]
A = {q: r["shares"] for q, r in R.items()}
B = {q: r["trading"] + r["settlement"] for q, r in R.items()}


def damp(g, f):
    return 1 + f * (g - 1)


# ---------- rivals without the signal ----------
def rivals(S, q):
    l, y = S[back(q, 1)], S[back(q, 4)]
    g = lambda n: S[back(q, n)] / S[back(q, n + 4)]
    season = sum(S[back(q, 4 * k)] / S[back(q, 4 * k + 1)] for k in (1, 2, 3)) / 3
    out = {"last quarter": l, "year ago": y, "half and half": (l + y) / 2, "year ago x latest growth": y * g(1)}
    for n in (3, 4, 6):
        out[f"average of last {n}"] = sum(S[back(q, k)] for k in range(1, n + 1)) / n
    out["last quarter x season"] = l * season
    out["half season, half growth"] = (l * season + y * g(1)) / 2
    out["year ago x average growth of 4"] = y * sum(g(n) for n in (1, 2, 3, 4)) / 4
    return out


def wig(q):
    p = V.get(back(q, 1), V[q])      # 2016Q1 has no start value: its end value is used
    return (V[q]["wig_end"] + p["wig_end"]) / 2


def rivals_shares(q):
    out = rivals(A, q)
    l, y, p, yq = A[back(q, 1)], A[back(q, 4)], back(q, 1), back(q, 4)
    try:
        s, w = V[q]["sessions"] / V[p]["sessions"], wig(q) / wig(p)
    except (KeyError, TypeError):
        return out
    for nm, g in (("sessions", s), ("WIG", w), ("sessions x WIG", s * w)):
        out["last quarter x " + nm] = l * g
        out["last quarter x " + nm + ", 0.75"] = l * damp(g, F)
    try:
        g = V[q]["sessions"] / V[yq]["sessions"] * wig(q) / wig(yq)
        out["half and half, each x sessions x WIG"] = (l * s * w + y * g) / 2
    except (KeyError, TypeError):
        pass
    return out


# ---------- shares ----------
def book(q):
    return V[q]["main_book"] + V[q]["nc_book"]


def total(q):
    return book(q) + V[q]["main_block"] + V[q]["nc_block"]


def fitted(q):
    xs = []
    k = 1
    while back(q, k) >= "2016Q2":
        a, b = back(q, k), back(q, k + 1)
        xs.append((math.log(book(a) / book(b)), math.log(A[a] / A[b])))
        k += 1
    return F if len(xs) < 8 else sum(x * y for x, y in xs) / sum(x * x for x, _ in xs)


def shares(q):
    p, y = back(q, 1), back(q, 4)
    l = A[p]
    g = book(q) / book(p)
    out = {"MAIN": l * damp(g, F), "A1 one for one": l * g}
    if y in V:
        out["A2 year-ago base"] = A[y] * damp(book(q) / book(y), F)
    out["A3 fitted fraction"] = l * g ** fitted(q)
    out["short: without NewConnect"] = l * damp(V[q]["main_book"] / V[p]["main_book"], F)
    out["short: blocks included"] = l * damp(total(q) / total(p), F)
    out["short: blocks included, one for one"] = l * total(q) / total(p)
    return out


# ---------- commodities ----------
def commod(q, base, f=1.0, hold=(), settle=True, grow_other=False):
    r, v, b = R[base], V[q], V[base]
    new = old = 0
    for k in LINES:
        x = r[k] or 0
        ok = k not in hold and x > 0 and b[k] and v[k] is not None
        new += x * damp(v[k] / b[k], f) if ok else x
        old += x
    ratio = new / old
    return new + ((r["farm"] or 0) + r["other"]) * (ratio if grow_other else 1) + r["settlement"] * (ratio if settle else 1)


def commodities(q):
    p, y = back(q, 1), back(q, 4)
    en = lambda a: sum(V[a][k] for k in LINES[:4])
    out = {"MAIN": commod(q, p), "B1 settlement held": commod(q, p, settle=False)}
    if y in V:
        out["B2 year-ago base"] = commod(q, y)
    out["B3 fraction 0.75"] = commod(q, p, f=F)
    out["short: total x MWh power and gas"] = B[p] * en(q) / en(p)
    out["short: total x MWh with certificates"] = B[p] * (en(q) + V[q]["certs"]) / (en(p) + V[p]["certs"])
    out["short: other fees grown as well"] = commod(q, p, grow_other=True)
    out["short: certificates held"] = commod(q, p, hold=("certs",))
    out["short: spot held"] = commod(q, p, hold=("power_spot", "gas_spot"))
    return out


# ---------- scoring ----------
def verdict(m, h, qs):
    n = len(qs)
    if n < 12:
        return "too few"
    w = [m[q] < h[q] for q in qs]
    a, b = sum(m[q] for q in qs) / n, sum(h[q] for q in qs) / n
    if sum(w) >= .7 * n and sum(w[-8:]) >= 5 and a < b:
        return "worth building" if sum(w) - 1 >= .7 * n and sum(w[-8:]) - 1 >= 5 else "worth building on the bar, fails with one win flipped: build with caution"
    if a <= .9 * b and sum(w) >= .5 * n:
        return "build with caution"
    return "skip"


def run(name, S, ours_fn, riv_fn):
    print("=" * 100)
    print(name)
    qs = [q for q in sorted(S) if q >= "2017Q1" and q in V and back(q, 1) in V]
    cnt = [q for q in qs if not "2020" <= q[:4] <= "2023"]
    ours = {q: {k: abs(f / S[q] - 1) for k, f in ours_fn(q).items()} for q in qs}
    signed = {q: ours_fn(q)["MAIN"] / S[q] - 1 for q in qs}
    riv = {q: {k: abs(f / S[q] - 1) for k, f in riv_fn(q).items()} for q in qs}
    keys = [k for k in riv[qs[-1]] if all(k in riv[q] for q in cnt)]
    mean = lambda t, k, Q: sum(t[q][k] for q in Q) / len(Q)
    order = sorted(keys, key=lambda k: mean(riv, k, cnt))
    hard = order[0]
    print(f"quarters scored {len(qs)}, counted {len(cnt)}: {cnt[0]} to {cnt[-1]}")
    print("\nRivals without the signal, average miss on counted quarters, and quarters MAIN wins")
    for k in order:
        print(f"  {k:42s}{100 * mean(riv, k, cnt):6.1f}%   MAIN wins {sum(ours[q]['MAIN'] < riv[q][k] for q in cnt)} of {len(cnt)}")
    m = {q: ours[q]["MAIN"] for q in qs}
    h = {q: riv[q][hard] for q in qs}
    print(f"\nHardest: {hard}\nVERDICT (main formula, no-signal rivals): {verdict(m, h, cnt)}")
    sets = {"counted": cnt, "last 8": cnt[-8:], "2017 to 2019": [q for q in cnt if q < "2020"],
            "2024 on": [q for q in cnt if q > "2024"], "2020 to 2023 (not counted)": [q for q in qs if q not in cnt], "all": qs,
            "counted, not partly seen": [q for q in cnt if q not in ("2018Q1", "2018Q2", "2018Q3")],
            "counted, not 2017Q1-Q3": [q for q in cnt if q not in ("2017Q1", "2017Q2", "2017Q3")],
            "counted, no fee-change quarters": [q for q in cnt if q not in ("2018Q1", "2026Q1", "2026Q2")]}
    for k, Q in sets.items():
        a, b = 100 * sum(m[q] for q in Q) / len(Q), 100 * sum(h[q] for q in Q) / len(Q)
        print(f"  {k:34s}won {sum(m[q] < h[q] for q in Q):2d} of {len(Q):2d}   ours {a:5.1f}%   hardest {b:5.1f}%")
    worst = {}
    for q in cnt:
        worst.setdefault(verdict(m, h, [x for x in cnt if x != q]), []).append(q)
    print("  verdict with one quarter removed:", {k: (len(v) if len(v) > 6 else v) for k, v in worst.items()})
    print("\nGrade B and side versions, counted quarters")
    for k in ours[cnt[-1]]:
        Q = [q for q in cnt if k in ours[q]]
        t = {q: ours[q][k] for q in Q}
        s = f"  {k:42s}{100 * mean(ours, k, Q):6.1f}%  ({len(Q)})  against hardest: won {sum(t[q] < h[q] for q in Q)}, {verdict(t, h, Q)}"
        if k != "MAIN":
            s += f" | MAIN beats it in {sum(m[q] < t[q] for q in Q)}"
        print(s)
    print("\nQuarter by quarter: signed miss of MAIN, miss of the hardest rival, won")
    for q in qs:
        print(f"  {q}{' ' if q in cnt else '*'} {100 * signed[q]:+6.1f}%  {100 * h[q]:5.1f}%  {'won' if m[q] < h[q] else 'lost'}")


if __name__ == "__main__":
    run("LINE A: revenue from share trading", A, shares, rivals_shares)
    run("LINE B: revenue from commodity trading and settlement", B, commodities, lambda q: rivals(B, q))

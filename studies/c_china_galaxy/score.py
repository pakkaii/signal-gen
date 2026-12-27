"""One run of the rules in frozen_choices.json. Inputs: turnover_quarters.csv, data/turnover_days.csv, prints.csv,
notices.csv, profit_notices.csv, citic.csv."""
import csv
import datetime as dt
import os
from pathlib import Path

from trading_days import open_days, quarter_range

HERE = Path(__file__).resolve().parent
IN = Path(os.environ.get("INPUTS", HERE))
RESULTS = {  # quarter: day the figure came out (title lists of hkexnews.hk)
    "2017Q2": "2017-08-30", "2017Q3": "2017-10-30", "2017Q4": "2018-03-28", "2018Q1": "2018-04-26", "2018Q2": "2018-08-30",
    "2018Q3": "2018-10-30", "2018Q4": "2019-03-27", "2019Q1": "2019-04-24", "2019Q2": "2019-08-27", "2019Q3": "2019-10-28",
    "2019Q4": "2020-03-29", "2024Q1": "2024-04-29", "2024Q2": "2024-08-29", "2024Q3": "2024-10-30", "2024Q4": "2025-03-28",
    "2025Q1": "2025-04-29", "2025Q2": "2025-08-28", "2025Q3": "2025-10-30", "2025Q4": "2026-03-30", "2026Q1": "2026-04-29",
    "2026Q2": "2026-08-28", "2026Q3": "2026-10-29"}
QS = list(RESULTS)
OLD, NEW, LAST8 = QS[:11], QS[11:], QS[-8:]
SEEN1 = ["2018Q1"]
SEEN2 = ["2018Q1", "2019Q1", "2024Q1", "2025Q1", "2026Q1", "2024Q3", "2025Q3", "2026Q3"]
day = dt.date.fromisoformat


def rows(name):
    with open(IN / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def back(q, n):
    k = int(q[:4]) * 4 + int(q[5]) - 1 - n
    return f"{k // 4}Q{k % 4 + 1}"


def fl(x):
    return float(x) if x not in ("", None) else None


class Prints:
    """all printed values of one company: (kind, period) -> [(day printed, value)]"""
    def __init__(self, rs):
        self.d = {}
        for r in rs:
            self.d.setdefault((r["kind"], r["period"]), []).append((day(r["printed"]), float(r["value"])))
        for v in self.d.values():
            v.sort()

    def asof(self, period, d, kind="net"):
        v = [x for p, x in self.d.get((kind, period), []) if p <= d]
        return v[-1] if v else None

    def first(self, period):
        v = self.d.get(("net", period))
        return v[0][1] if v else None

    def reprint(self, period):
        v = self.d.get(("net", period), [])
        return v[-1][1] if len(v) > 1 else None

    def quarter(self, q, d):
        y, n = q[:4], q[5]
        g = lambda p: self.asof(y + p, d)
        dif = lambda a, b: a - b if a is not None and b is not None else None
        if n == "1":
            return g("Q1")
        if n == "2":
            h = g("H1") if g("H1") is not None else dif(g("M9"), g("Q3"))
            return dif(h, g("Q1"))
        if n == "3":
            return g("Q3") if g("Q3") is not None else dif(g("M9"), g("H1"))
        return dif(g("FY"), g("M9"))


def actuals(P, notes):
    def less(y, longer, shorter):
        L, S = P.first(y + longer), P.first(y + shorter)
        rL, rS = P.reprint(y + longer), P.reprint(y + shorter)
        if rS is not None and abs(rS / S - 1) > .01:
            if rL is None:
                notes.append(f"{y}{shorter} reprinted {rS / S - 1:+.1%}, {y}{longer} never reprinted: first prints used")
            elif abs(rL / L - 1) <= .01:
                notes.append(f"{y}{shorter} reprinted {rS / S - 1:+.1%}, {y}{longer} unchanged: reprint taken off")
                S = rS
            else:
                notes.append(f"{y}{shorter} reprinted {rS / S - 1:+.1%}, {y}{longer} {rL / L - 1:+.1%}: first prints used")
        return L - S
    out = {}
    for q in QS:
        y, n = q[:4], q[5]
        out[q] = (P.first(y + "Q1") if n == "1" else less(y, "H1", "Q1") if n == "2" else
                  (P.first(y + "Q3") if P.first(y + "Q3") is not None else less(y, "M9", "H1")) if n == "3"
                  else less(y, "FY", "M9"))
    return out


class Model:
    def __init__(self, override=None):
        self.T = {r["quarter"]: r for r in rows("turnover_quarters.csv")}
        self.days = [(day(r["date"]), float(r["sh_a"]) + float(r["sz_a"])) for r in rows("data/turnover_days.csv")
                     if r["sh_a"] and r["sz_a"]]
        self.G, self.C = Prints(rows("prints.csv")), Prints(rows("citic.csv"))
        self.N = [(r["month"], day(r["printed"]), float(r["revenue"]), float(r["net_profit"])) for r in rows("notices.csv")]
        self.PN = {r["quarter"]: (day(r["printed"]), float(r["growth"])) for r in rows("profit_notices.csv")}
        self.override = override or {}
        self.notes = []
        self.A = actuals(self.G, self.notes)

    # ---- what was in print
    def fee(self, q, cut):
        if (q, cut) in self.override:
            return self.override[q, cut]
        return self.G.quarter(q, cut)

    def t(self, q, *f):
        v = [fl(self.T[q][x]) for x in f] if q in self.T else [None]
        return None if None in v else sum(v)

    def cap(self, q):
        return self.t(q, "sh_cap_mean", "sz_cap_mean")

    # ---- ours
    def ours(self, q, cut):
        L, p = self.fee(back(q, 1), cut), back(q, 1)
        A = ("sh_a_sum", "sz_a_sum")
        rat = lambda *f: self.t(q, *f) / self.t(p, *f) if self.t(q, *f) and self.t(p, *f) else None
        x = lambda r: L * r if L is not None and r is not None else None
        o = {"main": x(rat(*A))}
        past = [(self.fee(back(q, i), cut), self.t(back(q, i), *A)) for i in range(1, 5)]
        past = [z for z in past if None not in z]
        o["S1"] = self.t(q, *A) * sum(a for a, _ in past) / sum(b for _, b in past)
        o["S2"] = (o["main"] + L) / 2
        o["S3"] = x(rat("sh_all_sum", "sz_all_sum"))
        nd = lambda z: len(open_days(z))
        o["B1"] = x(rat(*A) * nd(p) / nd(q))
        o["B2"], o["B3"] = x(rat("sh_a_sum")), x(rat("sz_a_sum"))
        o["B4"] = x(rat("sh_vol_sum", "sz_vol_sum"))
        a, b = quarter_range(q)
        this = [v for d, v in self.days if a <= d <= b]
        pa, pb = quarter_range(p)
        pm = [v for d, v in self.days if pa <= d <= pb]
        base = sum(pm) / len(pm)
        for k, m in (("B5", 1), ("B6", 2)):
            w = [v for d, v in self.days if a <= d <= b and (d.month - a.month) < m]
            o[k] = x(sum(w) / len(w) / base)
        y = back(q, 4)
        o["B7"] = self.fee(y, cut) * self.t(q, *A) / self.t(y, *A) if self.t(y, *A) and self.fee(y, cut) else None
        for k in (3, 5, 10):                                     # last k trading days not yet seen
            w = this[:-k]
            o[f"less{k}"] = x(sum(w) / len(w) * len(this) / sum(pm))
        return o

    # ---- rivals
    def bases(self, q, cut, use_days, use_cap):
        f = {i: self.fee(back(q, i), cut) for i in range(1, 7)}
        need = {"last": [1], "year_ago": [4], "mean": [1, 4], "season": [1, 4, 5], "avg3": [1, 2, 3],
                "avg4": [1, 2, 3, 4], "avg6": [1, 2, 3, 4, 5, 6]}
        out = {}
        for name, idx in need.items():
            if name.startswith("avg"):
                idx = [i for i in idx if f[i] is not None]
            elif any(f[i] is None for i in idx):
                idx, name0 = [1], "last"
            cap = use_cap and self.cap(q) and all(self.cap(back(q, i)) for i in idx)
            k = lambda z: (len(open_days(z)) if use_days else 1) * (self.cap(z) if cap else 1)
            v = {i: f[i] / k(back(q, i)) for i in idx}
            if name == "season" and len(idx) == 3:
                r = v[1] * v[4] / v[5]
            else:
                r = sum(v.values()) / len(v)
            out[name] = r * k(q)
        return out

    def notice_quarter(self, q, cut):
        y, n = int(q[:4]), int(q[5])
        want = [f"{y}-{m:02d}" for m in range(3 * n - 2, 3 * n + 1)]
        got = [(r, p) for w in want for m, pr, r, p in self.N if m == w and pr <= cut]
        return (sum(r for r, _ in got), sum(p for _, p in got)) if len(got) == 3 else (None, None)

    def citic_quarter(self, q, cut):
        """CITIC's net line for one quarter as far as it can be worked out from what is in print"""
        C, y, n = self.C, q[:4], q[5]
        g = lambda p, k="net": C.asof(y + p, cut, k)
        r = None
        for yy in range(int(y), int(y) - 3, -1):                       # newest first half with both a net and a gross figure
            m9, q3, h = C.asof(f"{yy}M9", cut), C.asof(f"{yy}Q3", cut), C.asof(f"{yy}H1", cut, "gross")
            if None not in (m9, q3, h):
                r = (m9 - q3) / h
                break
        if n in "13":
            return g("Q" + n)
        a, b = (g("H1", "gross"), g("Q1")) if n == "2" else (g("FY", "gross"), g("M9"))
        return a * r - b if None not in (a, b, r) else None

    def early(self, q, cut):
        L, Y = self.fee(back(q, 1), cut), self.fee(back(q, 4), cut)
        e = {k: None for k in ("N1", "N2", "N3", "N4", "N5", "NP", "C1", "C2", "C3", "CN", "CX", "CY")}
        (r0, p0), (r1, p1), (r4, _) = (self.notice_quarter(back(q, i), cut) for i in (0, 1, 4))
        if r0 and r1:
            e["N1"] = L * r0 / r1
            e["N4"] = (e["N1"] + L) / 2
        if r0 and r4 and Y:
            e["N2"] = Y * r0 / r4
        if e["N1"] and e["N2"]:
            e["N3"] = (e["N1"] + e["N2"]) / 2
        if p0 and p1 and p0 > 0 and p1 > 0:
            e["N5"] = L * p0 / p1
        if q in self.PN and self.PN[q][0] <= cut and Y:
            e["NP"] = Y * (1 + self.PN[q][1])
        y, n, y1 = q[:4], q[5], str(int(q[:4]) - 1)
        C, G = self.C, self.G
        if n in "13":
            a, b = C.asof(y + "Q" + n, cut), C.asof(y1 + "Q" + n, cut)
            if a and b and Y:
                e["C1"] = Y * a / b
            elif n == "3":                                       # amendment 1: only nine months printed
                v = (C.asof(y + "M9", cut), C.asof(y1 + "M9", cut), G.asof(y1 + "M9", cut), G.asof(y + "H1", cut))
                if None not in v:
                    e["C1"] = v[2] * v[0] / v[1] - v[3]
        else:
            tot, done = ("H1", "Q1") if n == "2" else ("FY", "M9")
            v = (C.asof(y + tot, cut, "gross"), C.asof(y1 + tot, cut, "gross"), G.asof(y1 + tot, cut), G.asof(y + done, cut))
            if None not in v:
                e["C1"] = v[2] * v[0] / v[1] - v[3]
        a, b = self.citic_quarter(q, cut), self.citic_quarter(back(q, 1), cut)
        if a and b:
            e["C2"] = L * a / b
        elif n == "2":                                           # amendment 2: no recent net/gross ratio, so half on half
            h, f1, h1 = (C.asof(z, cut, "gross") for z in (y + "H1", y1 + "FY", y1 + "H1"))
            g = [G.asof(z, cut) for z in (y1 + "FY", y1 + "H1", y + "Q1")]
            if None not in (h, f1, h1, *g):
                e["C2"] = (g[0] - g[1]) * h / (f1 - h1) - g[2]
        if e["C1"] and e["C2"]:
            e["C3"] = (e["C1"] + e["C2"]) / 2
        both = [x for x in (e["C2"], e["N1"]) if x]
        e["CN"] = sum(both) / len(both) if both else None
        e["CX"] = e["C2"] or e["N1"] or e["NP"]
        e["CY"] = e["C1"] or e["N2"] or e["NP"]
        return e

    def rivals(self, q, cut):
        out = {}
        for sname, d, c in (("", 0, 0), (" +days", 1, 0), (" +price", 0, 1), (" +days+price", 1, 1)):
            b = self.bases(q, cut, d, c)
            for k, v in b.items():
                out[k + sname] = v
        e = self.early(q, cut)
        for k, v in e.items():
            for fb in ("last", "mean", "season", "avg4"):
                for s in ("", " +days+price"):
                    out[f"{k} else {fb}{s}"] = v if v is not None else out[fb + s]
        return out, e


def grade(w, n, m, r, w8, n8):
    if n < 12:
        return "too few"
    if w / n >= .7 and w8 >= 5 and m < r:
        return "worth building"
    return "caution" if m <= .9 * r and w / n >= .5 else "skip"


def run(M, show=True):
    P = print if show else (lambda *a, **k: None)
    O, R, E = {}, {}, {}
    for q in QS:
        cut = day(RESULTS[q]) - dt.timedelta(5)
        O[q] = M.ours(q, cut)
        R[q], E[q] = M.rivals(q, cut)
    miss = lambda v, q: abs(v / M.A[q] - 1)
    names = list(R[QS[0]])
    avg = lambda k, qs, S=R: sum(miss(S[q][k], q) for q in qs) / len(qs)

    def duel(k, qs, S=O, against=None, show8=True):
        qs = [q for q in qs if S[q].get(k) is not None]
        h = against or min(names, key=lambda n: avg(n, qs))
        won = [q for q in qs if miss(S[q][k], q) < miss(R[q][h], q)]
        l8 = [q for q in qs if q in LAST8]
        return dict(n=len(qs), won=len(won), lost=[q for q in qs if q not in won], m=avg(k, qs, S), h=h, r=avg(h, qs),
                    w8=len([q for q in won if q in LAST8]), n8=len(l8))

    P("reported figure notes:", *M.notes, sep="\n  ")
    H = min(names, key=lambda n: avg(n, QS))
    P(f"\n{len(names)} named rivals. Hardest on all 22: {H}\n")
    P("quarter  results     cut-off     reported    main   miss  hardest   miss  won  early rules in print")
    for q in QS:
        P(q, RESULTS[q], day(RESULTS[q]) - dt.timedelta(5), f"{M.A[q]:9.1f} {O[q]['main']:8.1f} {miss(O[q]['main'], q):6.1%} "
          f"{R[q][H]:8.1f} {miss(R[q][H], q):6.1%}", " yes " if miss(O[q]["main"], q) < miss(R[q][H], q) else " no  ",
          " ".join(k for k, v in E[q].items() if v is not None))
    line = lambda t, d: P(f"{t:46s} won {d['won']:2d} of {d['n']:2d}  last 8 {d['w8']} of {d['n8']}  miss {d['m']:6.1%} against "
                          f"{d['r']:6.1%}  [{d['h']}]")
    P("\nGRADE A")
    d = duel("main", QS)
    g = grade(d["won"], d["n"], d["m"], d["r"], d["w8"], d["n8"])
    line("main, all 22", d)
    P("  grade:", g, "| lost:", " ".join(d["lost"]))
    P("  one win flipped:", grade(d["won"] - 1, d["n"], d["m"], d["r"], d["w8"] - 1, d["n8"]))
    line("main, last 8, same rival", duel("main", LAST8, against=H))
    line("main, last 8, their own hardest", duel("main", LAST8))
    line("main, 2017 to 2019, same rival", duel("main", OLD, against=H))
    line("main, 2017 to 2019, own hardest", duel("main", OLD))
    line("main, 2024 to 2026, same rival", duel("main", NEW, against=H))
    line("main, 2024 to 2026, own hardest", duel("main", NEW))
    line("main, without 2018Q1 (seen)", duel("main", [q for q in QS if q not in SEEN1]))
    line("main, without 8 partly seen", duel("main", [q for q in QS if q not in SEEN2]))
    line("main, quarters where CITIC was early", duel("main", [q for q in QS if E[q]["C2"] or E[q]["C1"]]))
    P("  leaving out one quarter:")
    for x in QS:
        k = duel("main", [q for q in QS if q != x])
        P(f"   {x}: {k['won']} of {k['n']}, {k['m']:.1%} against {k['r']:.1%} [{k['h']}]",
          grade(k["won"], k["n"], k["m"], k["r"], k["w8"], k["n8"]))
    P("  twelve hardest rivals:")
    for n in sorted(names, key=lambda n: avg(n, QS))[:12]:
        k = duel("main", QS, against=n)
        P(f"   {n:32s} {k['r']:6.1%}  main wins {k['won']}")
    P("  plain ones:")
    for n in names[:28]:
        k = duel("main", QS, against=n)
        P(f"   {n:32s} {k['r']:6.1%}  main wins {k['won']}")
    P("\nSIDE VERSIONS")
    for k in ("S1", "S2", "S3"):
        line(k, duel(k, QS))
    P("\nPART OF THE QUARTER")
    for k in ("less3", "less5", "less10", "B6", "B5"):
        line(k, duel(k, QS))
    P("\nGRADE B: main against its shorter forms, on the quarters both can do")
    for k in ("B1", "B2", "B3", "B4", "B5", "B6", "B7", "S1", "S2", "S3"):
        qs = [q for q in QS if O[q].get(k) is not None]
        if qs:
            w = sum(miss(O[q]["main"], q) < miss(O[q][k], q) for q in qs)
            P(f"   {k}: {len(qs)} quarters, miss {avg(k, qs, O):6.1%}, main {avg('main', qs, O):6.1%}, main wins {w}")
    P("\nSign of main's misses:", " ".join(f"{q}{O[q]['main'] / M.A[q] - 1:+.0%}" for q in QS))
    P("Fee as a share of turnover, per 10,000 yuan:", " ".join(
        f"{q} {M.A[q] / M.t(q, 'sh_a_sum', 'sz_a_sum') * 1e4:.3f}" for q in QS))
    return d, g


if __name__ == "__main__":
    M = Model()
    run(M)
    cut = day(RESULTS["2018Q3"]) - dt.timedelta(5)
    d, g = run(Model({("2018Q2", cut): M.A["2018Q2"]}), show=False)
    print(f"\n2018Q3 forecast from the restated second quarter: won {d['won']} of {d['n']}, {d['m']:.1%} against {d['r']:.1%}, {g}")

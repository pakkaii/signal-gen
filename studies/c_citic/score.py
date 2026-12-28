"""One run of the rules in frozen_choices.json. Inputs: turnover_quarters.csv, data/turnover_days.csv, prints.csv, notices.csv.
prints.csv holds CITIC's own printed totals: kind net (the brokerage line), rev (group operating revenue), np (group net profit
of the owners); early whole-period notices are rows of rev and np with their early date."""
import csv
import datetime as dt
import os
from pathlib import Path

from trading_days import open_days, quarter_range

HERE = Path(__file__).resolve().parent
IN = Path(os.environ.get("INPUTS", HERE))
RESULTS = {  # quarter: day the figure came out (title list of hkexnews.hk)
    "2011Q4": "2012-03-29", "2012Q1": "2012-04-27", "2012Q2": "2012-08-30", "2012Q3": "2012-10-30", "2012Q4": "2013-03-27",
    "2013Q1": "2013-04-25", "2013Q2": "2013-08-29", "2013Q3": "2013-10-30", "2013Q4": "2014-03-27", "2014Q1": "2014-04-29",
    "2014Q2": "2014-08-28", "2014Q3": "2014-10-30", "2014Q4": "2015-03-23", "2015Q1": "2015-04-29", "2015Q2": "2015-08-24",
    "2015Q3": "2015-10-29", "2015Q4": "2016-03-23", "2016Q1": "2016-04-29", "2016Q2": "2016-08-24", "2016Q3": "2016-10-28",
    "2016Q4": "2017-03-22", "2017Q1": "2017-04-28", "2017Q2": "2017-08-25", "2017Q3": "2017-10-30", "2017Q4": "2018-03-22",
    "2018Q1": "2018-04-27", "2018Q2": "2018-08-23", "2018Q3": "2018-10-30", "2018Q4": "2019-03-21", "2019Q1": "2019-04-29",
    "2019Q2": "2019-08-22", "2019Q3": "2019-10-30", "2019Q4": "2020-03-19", "2024Q1": "2024-04-26", "2024Q2": "2024-08-28",
    "2024Q3": "2024-10-29", "2024Q4": "2025-03-26", "2025Q1": "2025-04-29", "2025Q2": "2025-08-28", "2025Q3": "2025-10-24",
    "2025Q4": "2026-03-26", "2026Q1": "2026-04-24", "2026Q2": "2026-08-20", "2026Q3": "2026-10-26"}
SEEN1 = ["2012Q3", "2014Q3", "2015Q3", "2015Q4", "2017Q3", "2018Q1", "2018Q3", "2019Q3", "2024Q3", "2025Q1"]
SEEN2 = SEEN1 + ["2012Q1", "2019Q1", "2026Q1", "2026Q3"]
CLSA = ["2013Q3", "2013Q4", "2014Q1", "2014Q2"]
day = dt.date.fromisoformat
KA = (3, 4, 6, 8)
RET = 5                                                           # cut-off: calendar days before the results


def rows(name):
    with open(IN / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def back(q, n):
    k = int(q[:4]) * 4 + int(q[5]) - 1 - n
    return f"{k // 4}Q{k % 4 + 1}"


def fl(x):
    return float(x) if x not in ("", None) else None


class Prints:
    """all printed values: (kind, period) -> [(day printed, value)]"""
    def __init__(self, rs):
        self.d = {}
        for r in rs:
            self.d.setdefault((r["kind"], r["period"]), []).append((day(r["printed"]), float(r["value"])))
        for v in self.d.values():
            v.sort(key=lambda z: z[0])

    def asof(self, period, d, kind="net"):
        v = [x for p, x in self.d.get((kind, period), []) if p <= d]
        return v[-1] if v else None

    def first(self, period):
        v = self.d.get(("net", period))
        return v[0][1] if v else None

    def reprint(self, period):
        v = self.d.get(("net", period), [])
        return v[-1][1] if len(v) > 1 else None

    def quarter(self, q, d, kind="net"):
        y, n = q[:4], q[5]
        g = lambda p: self.asof(y + p, d, kind)
        dif = lambda a, b: a - b if a is not None and b is not None else None
        if n == "1":
            return g("Q1")
        if n == "2":
            return dif(g("H1"), g("Q1"))
        if n == "3":
            return g("Q3") if g("Q3") is not None else dif(g("M9"), g("H1"))
        return dif(g("FY"), g("M9"))


def actuals(P, qs, notes):
    def less(y, longer, shorter):
        L, S = P.first(y + longer), P.first(y + shorter)
        if L is None or S is None:
            return None
        rL, rS = P.reprint(y + longer), P.reprint(y + shorter)
        if rS is not None and abs(rS / S - 1) > .01:
            if rL is not None and abs(rL / L - 1) <= .01:
                notes.append(f"{y}{shorter} reprinted {rS / S - 1:+.1%}, {y}{longer} unchanged: reprint taken off")
                S = rS
            else:
                notes.append(f"{y}{shorter} reprinted {rS / S - 1:+.1%}, {y}{longer} "
                             + ("never reprinted" if rL is None else f"{rL / L - 1:+.1%}") + ": first prints used")
        return L - S
    out = {}
    for q in qs:
        y, n = q[:4], q[5]
        out[q] = (P.first(y + "Q1") if n == "1" else less(y, "H1", "Q1") if n == "2" else
                  (P.first(y + "Q3") if P.first(y + "Q3") is not None else less(y, "M9", "H1")) if n == "3"
                  else less(y, "FY", "M9"))
    return out


class Model:
    def __init__(self):
        self.T = {r["quarter"]: r for r in rows("turnover_quarters.csv")}
        self.days = [(day(r["date"]), float(r["sh_a"]) + float(r["sz_a"])) for r in rows("data/turnover_days.csv")
                     if r["sh_a"] and r["sz_a"]]
        self.G = Prints(rows("prints.csv"))
        self.N = {}                                              # month -> (printed, parent revenue, parent profit, all revenue, n)
        for r in rows("notices.csv"):
            self.N[r["month"]] = (day(r["printed"]), fl(r["revenue"]), fl(r["net_profit"]), fl(r["revenue_all"]), r["companies"])
        self.notes = []
        self.A = actuals(self.G, list(RESULTS), self.notes)
        self.dropped = {}
        self.QS = []
        for q in RESULTS:
            why = ("no reported figure" if self.A[q] is None else "turnover of the quarter or the one before not held"
                   if self.t(q, "sh_a_sum", "sz_a_sum") is None or self.t(back(q, 1), "sh_a_sum", "sz_a_sum") is None
                   else "last quarter's figure not in print" if self.fee(back(q, 1), day(RESULTS[q]) - dt.timedelta(RET)) is None
                   else None)
            if why:
                self.dropped[q] = why
            else:
                self.QS.append(q)

    def fee(self, q, cut):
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
        x = lambda r: L * r if r is not None else None
        o = {"main": x(rat(*A))}
        past = [(self.fee(back(q, i), cut), self.t(back(q, i), *A)) for i in range(1, 5)]
        past = [z for z in past if None not in z]
        o["S1"] = self.t(q, *A) * sum(a for a, _ in past) / sum(b for _, b in past)
        o["S2"] = (o["main"] + L) / 2
        o["S3"] = x(.8 * rat(*A) + .2 * rat("hk_sum")) if rat("hk_sum") else None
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
        f = {i: self.fee(back(q, i), cut) for i in range(1, 9)}
        need = {"last": [1], "year_ago": [4], "mean": [1, 4], "season": [1, 4, 5], **{f"avg{k}": range(1, k + 1) for k in KA},
                **{f"ya_avg{k}": [4, *range(1, k + 1)] for k in KA}}
        out = {}
        for name, idx in need.items():
            if name.startswith("avg"):
                idx = [i for i in idx if f[i] is not None]
            elif name.startswith("ya_"):
                idx = [4] * (f[4] is not None) + [i for i in idx[1:] if f[i] is not None]
            elif any(f[i] is None for i in idx):
                idx = [1]
            cap = use_cap and self.cap(q) and all(self.cap(back(q, i)) for i in idx)
            k = lambda z: (len(open_days(z)) if use_days else 1) * (self.cap(z) if cap else 1)
            v = {i: f[i] / k(back(q, i)) for i in idx}
            if name == "season" and len(idx) == 3:
                r = v[1] * v[4] / v[5]
            elif name.startswith("ya_") and f[4] is not None:
                a = [v[i] for i in idx[1:]]
                r = (v[4] + sum(a) / len(a)) / 2
            else:
                r = sum(v.values()) / len(v)
            out[name] = r * k(q)
        return out

    def notice_quarter(self, q, cut):
        """(parent revenue, parent profit, revenue of all companies in the notice, how many companies)"""
        y, n = int(q[:4]), int(q[5])
        got = [self.N.get(f"{y}-{m:02d}") for m in range(3 * n - 2, 3 * n + 1)]
        if any(g is None or g[0] > cut for g in got):
            return None, None, None, None
        return *(sum(g[i] for g in got) for i in (1, 2, 3)), tuple(g[4] for g in got)

    def early(self, q, cut):
        L, Y = self.fee(back(q, 1), cut), self.fee(back(q, 4), cut)
        N = {i: self.notice_quarter(back(q, i), cut) for i in range(5)}
        R = {i: self.G.quarter(back(q, i), cut, "rev") for i in range(5)}
        P = {i: self.G.quarter(back(q, i), cut, "np") for i in range(5)}
        F = {i: self.fee(back(q, i), cut) for i in range(1, 5)}
        r = lambda a, b: a / b if a and b and a > 0 and b > 0 else None
        x = lambda base, k: base * k if base and k else None
        mean = lambda a, b: (a + b) / 2 if a and b else None

        def share(S):                                            # brokerage as a share of that revenue, last four quarters
            z = [(F[i], S[i]) for i in F if F[i] and S[i] and S[i] > 0]
            return S[0] * sum(a for a, _ in z) / sum(b for _, b in z) if z and S[0] and S[0] > 0 else None
        e = {"N1": x(L, r(N[0][0], N[1][0])), "N2": x(Y, r(N[0][0], N[4][0])), "N5": x(L, r(N[0][1], N[1][1])),
             "N6": share({i: N[i][0] for i in N}),
             "M1": x(L, r(N[0][2], N[1][2])) if N[0][3] == N[1][3] else None,
             "M2": x(Y, r(N[0][2], N[4][2])) if N[0][3] == N[4][3] else None,
             "R1": x(L, r(R[0], R[1])), "R2": x(Y, r(R[0], R[4])), "R6": share(R),
             "P1": x(L, r(P[0], P[1])), "P2": x(Y, r(P[0], P[4]))}
        e["N3"], e["N4"] = mean(e["N1"], e["N2"]), mean(e["N1"], L)
        e["M4"], e["R3"], e["R4"] = mean(e["M1"], L), mean(e["R1"], e["R2"]), mean(e["R1"], L)
        e["X1"] = e["R1"] or e["N1"] or e["P1"]
        e["X2"] = e["R2"] or e["N2"] or e["P2"]
        e["X3"], e["X4"], e["X5"] = mean(e["X1"], e["X2"]), mean(e["X1"], L), e["R6"] or e["N6"]
        for k in KA:
            a = [z for z in (self.fee(back(q, i), cut) for i in range(1, k + 1)) if z]
            e[f"X1h{k}"], e[f"X2h{k}"] = mean(e["X1"], sum(a) / len(a)), mean(e["X2"], sum(a) / len(a))
        return e

    def rivals(self, q, cut):
        out, B = {}, None
        for sname, d, c in (("", 0, 0), (" +days", 1, 0), (" +price", 0, 1), (" +days+price", 1, 1)):
            b = self.bases(q, cut, d, c)
            B = list(b)
            for k, v in b.items():
                out[k + sname] = v
        e = self.early(q, cut)
        for k, v in e.items():
            for fb in B:
                for s in ("", " +days+price"):
                    out[f"{k} else {fb}{s}"] = v if v is not None else out[fb + s]
        return out, e


def grade(w, n, m, r, w8, n8):
    if n < 12:
        return "too few"
    if w / n >= .7 and w8 >= 5 and m < r:
        return "worth building"
    return "caution" if m <= .9 * r and w / n >= .5 else "skip"


def run(M, P=print):
    QS = M.QS
    LAST8 = QS[-8:]
    E1 = [q for q in QS if q <= "2016Q4"]
    E2 = [q for q in QS if "2017" <= q <= "2019Q4"]
    E3 = [q for q in QS if q > "2020"]
    SIS = [q for q in QS if q >= "2017Q2"]                       # quarters the China Galaxy study also counts
    O, R, E = {}, {}, {}
    for q in QS:
        cut = day(RESULTS[q]) - dt.timedelta(RET)
        O[q] = M.ours(q, cut)
        R[q], E[q] = M.rivals(q, cut)
    names = list(R[QS[0]])
    P("reported figure notes:", *M.notes, sep="\n  ")
    P("not counted:", M.dropped)
    grades = []
    for way in ("share of the reported figure", "share of the average quarter"):
        base = sum(M.A[q] for q in QS) / len(QS)
        own = way.endswith("figure")
        miss = lambda v, q: abs(v - M.A[q]) / (M.A[q] if own else base)
        avg = lambda k, qs, S=R: sum(miss(S[q][k], q) for q in qs) / len(qs)

        def duel(k, qs, S=O, against=None):
            qs = [q for q in qs if S[q].get(k) is not None]
            h = against or min(names, key=lambda n: avg(n, qs))
            won = [q for q in qs if miss(S[q][k], q) < miss(R[q][h], q)]
            return dict(n=len(qs), won=len(won), lost=[q for q in qs if q not in won], m=avg(k, qs, S), h=h, r=avg(h, qs),
                        w8=len([q for q in won if q in LAST8]), n8=len([q for q in qs if q in LAST8]))
        line = lambda t, d: P(f"{t:50s} won {d['won']:2d} of {d['n']:2d}  last 8 {d['w8']} of {d['n8']}  miss {d['m']:6.1%} "
                              f"against {d['r']:6.1%}  [{d['h']}]")
        H = min(names, key=lambda n: avg(n, QS))
        P(f"\n================ miss as a {way} ================\n{len(names)} named rivals. Hardest on all {len(QS)}: {H}")
        if own:
            P("quarter  results     reported     main   miss  hardest   miss  won  early notices in print")
            for q in QS:
                P(q, RESULTS[q], f"{M.A[q]:9.1f} {O[q]['main']:8.1f} {miss(O[q]['main'], q):6.1%} {R[q][H]:8.1f} "
                  f"{miss(R[q][H], q):6.1%}", " yes " if miss(O[q]["main"], q) < miss(R[q][H], q) else " no  ",
                  " ".join(k for k, v in E[q].items() if v is not None and k in ("N1", "N2", "R1", "R2", "P1", "P2")))
        P("\nGRADE A")
        d = duel("main", QS)
        g = grade(d["won"], d["n"], d["m"], d["r"], d["w8"], d["n8"])
        grades.append(g)
        line(f"main, all {len(QS)}", d)
        P("  grade:", g, "| lost:", " ".join(d["lost"]))
        P("  one win flipped:", grade(d["won"] - 1, d["n"], d["m"], d["r"], d["w8"] - 1, d["n8"]))
        for t, qs in (("last 8", LAST8), ("2011 to 2016 (not in the China Galaxy study)", E1), ("2017 to 2019", E2),
                      ("2024 to 2026", E3), ("the quarters the China Galaxy study counts", SIS),
                      ("from 2017Q2 left out", [q for q in QS if q not in SIS])):
            if qs:
                line(f"main, {t}, same rival", duel("main", qs, against=H))
                line(f"main, {t}, its own hardest", duel("main", qs))
        for t, bad in (("without 10 quarters seen", SEEN1), ("without 14 seen or partly seen", SEEN2),
                       ("without CLSA's first year", CLSA), ("without 2015", [q for q in QS if q[:4] == "2015"])):
            k = duel("main", [q for q in QS if q not in bad])
            line(f"main, {t}", k)
            P("     grade:", grade(k["won"], k["n"], k["m"], k["r"], k["w8"], k["n8"]))
        P("  leaving out one quarter:", " ".join(
            f"{x}:{k['won']}/{k['n']},{k['m']:.1%}/{k['r']:.1%},{grade(k['won'], k['n'], k['m'], k['r'], k['w8'], k['n8'])};"
            for x in QS for k in [duel("main", [q for q in QS if q != x])]))
        P("  twelve hardest rivals:")
        for n in sorted(names, key=lambda n: avg(n, QS))[:12]:
            k = duel("main", QS, against=n)
            P(f"   {n:32s} {k['r']:6.1%}  main wins {k['won']}")
        P("  fewest wins for main:", min((duel("main", QS, against=n)["won"], n) for n in names))
        P("  rivals without any company notice:")
        for n in names[:48]:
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
    order = ["too few", "skip", "caution", "worth building"]
    P("\nVERDICT (lower of the two grades):", min(grades, key=order.index))
    P("\nSigned misses of main:", " ".join(f"{q}{O[q]['main'] / M.A[q] - 1:+.0%}" for q in QS))
    P("Fee as a share of turnover, per 10,000 yuan:", " ".join(
        f"{q} {M.A[q] / M.t(q, 'sh_a_sum', 'sz_a_sum') * 1e4:.3f}" for q in QS))


if __name__ == "__main__":
    run(Model())

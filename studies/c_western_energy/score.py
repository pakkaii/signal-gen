"""Scores the frozen rule. Reads data/notices.csv, reported.csv, rigs_running.csv. Nothing is fitted."""
import csv
import datetime as dt
import json
import pathlib
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
FZ = json.loads((HERE / "frozen_choices.json").read_text(encoding="utf-8"))
D = dt.date.fromisoformat
ONE = dt.timedelta(1)


def qn(q, k):
    n = int(q[:4]) * 4 + int(q[5]) - 1 + k
    return f"{n // 4}Q{n % 4 + 1}"


def bounds(q):
    a = dt.date(int(q[:4]), 3 * int(q[5]) - 2, 1)
    n = qn(q, 1)
    return a, dt.date(int(n[:4]), 3 * int(n[5]) - 2, 1)          # first day, first day after


N = []
for r in csv.DictReader(open(HERE / "data/notices.csv", encoding="utf-8")):
    run, act = D(r["run"]), D(r["act"][:10])
    if (act - run).days > 1 or (run - act).days > 45:
        act = run
    N.append((run, act, r["contractor"], r["rig"], r["well"]))


class Lists:
    """The lists as they stood on one day (run date up to `last`)."""

    def __init__(self, last, floor=None):
        self.rigs, self.wells, self.count = defaultdict(set), {}, defaultdict(int)
        for run, act, con, rig, well in N:
            if run > last or floor and (act.year not in floor or (act.year == floor[1] - 1 and act.month > 3)):
                continue
            self.rigs[con, rig].add(act)
            self.wells[con, well] = min(self.wells.get((con, well), act), act)
            self.count[con, act] += 1
        self.rigs = {k: sorted(v) for k, v in self.rigs.items()}

    def owned(self, con, names):
        if names is None:
            return dt.date(1900, 1, 1)
        for n, since in names:
            if n == con:
                return D(since) if since else dt.date(1900, 1, 1)
        return None

    def days(self, q, names, cap=30, drop=0):
        a, b = bounds(q)
        b -= drop * ONE
        tot = 0
        for (con, rig), v in self.rigs.items():
            own = self.owned(con, names)
            if own is None:
                continue
            for i, s in enumerate(v):
                # with the last days left out, notices from b on are not yet known
                if s >= b:
                    break
                e = s + cap * ONE
                if i + 1 < len(v) and v[i + 1] < e:
                    e = v[i + 1]
                tot += max(0, (min(e, b) - max(s, a, own)).days)
        return tot

    def started(self, q, names):
        a, b = bounds(q)
        return sum(1 for (con, w), s in self.wells.items()
                   if a <= s < b and (o := self.owned(con, names)) and s >= o)

    def notices(self, q, names):
        a, b = bounds(q)
        return sum(n for (con, s), n in self.count.items()
                   if a <= s < b and (o := self.owned(con, names)) and s >= o)


REP = defaultdict(dict)
REL = defaultdict(dict)
for r in csv.DictReader(open(HERE / "reported.csv", encoding="utf-8")):
    REP[r["company"]][r["quarter"]] = float(r["days"])
    if r["release_date"]:
        REL[r["company"]][r["quarter"]] = D(r["release_date"])
RUN = defaultdict(dict)
for r in csv.DictReader(open(HERE / "rigs_running.csv", encoding="utf-8")):
    RUN[r["company"]][r["for_quarter"]] = (float(r["active"]) if r["active"] else None,
                                           float(r["expected"]) if r["expected"] else None)

ALLQ = [f"{y}Q{k}" for y in (2018, 2019, 2024, 2025, 2026) for k in (1, 2, 3, 4)][:-1]
COUNTED = {"Western": ALLQ,
           "Ensign": [q for q in ALLQ if q not in ("2018Q4", "2019Q1", "2019Q2", "2019Q3", "2019Q4")],
           "Total": ALLQ[2:]}


def forecast(co, q):
    R, names = REP[co], FZ["names"][co]
    last = REL[co][q] - 2 * ONE                       # forecast date is release - 1; lists run before that
    L = Lists(last, floor=(2017, 2018) if q == "2018Q1" else None)
    y, y4, l, l5 = R[qn(q, -4)], R.get(qn(q, -8)), R[qn(q, -1)], R.get(qn(q, -5))
    f = {}
    g = lambda fn, k=-4: fn(q) / fn(qn(q, k))
    S = lambda x: L.days(x, names)
    I = lambda x: L.days(x, None)
    f["MAIN"] = y * g(S)
    f["N1"], f["N2"] = l, y
    f["N3"] = y * l / l5
    st = [R[qn(q, k)] / R[qn(q, k - 1)] for k in (-4, -8) if qn(q, k) in R and qn(q, k - 1) in R]
    f["N4"] = l * sum(st) / len(st) if st else None
    f["N5"] = (y + l) / 2
    f["N6"] = (y + y4) / 2 if y4 else None
    f["N7"] = (y + f["N3"]) / 2
    now, then = RUN[co].get(q, (None, None)), RUN[co].get(qn(q, -4), (None, None))
    f["N8"] = y * now[0] / then[0] if now[0] and then[0] else None
    a, b = bounds(q)
    f["N9"] = ((now[0] + (now[1] or now[0])) / 2 * (b - a).days) if co == "Ensign" and now[0] else None
    f["N10"] = (f["N3"] + f["N8"]) / 2 if f["N8"] else None
    f["I1"] = y * g(I)
    f["I2"] = y * g(lambda x: L.started(x, None))
    n8 = f["N8"] or f["N3"]
    f["I3"] = (f["I1"] + f["N3"]) / 2
    f["I4"] = (f["I1"] + n8) / 2
    f["I5"] = (f["I1"] + f["N3"] + n8) / 3
    f["I6"] = (f["N3"] * g(I) / (I(qn(q, -1)) / I(qn(q, -5)))) if q != "2018Q1" else None
    f["I7"] = (f["I1"] + f["I6"]) / 2 if f["I6"] else None
    f["I8"] = l * I(q) / I(qn(q, -1)) if q != "2018Q1" else None
    f["B1"] = y * g(lambda x: L.started(x, names))
    f["B2"] = l * S(q) / S(qn(q, -1)) if q != "2018Q1" else f["MAIN"]
    f["B3"] = y * g(lambda x: L.days(x, names, cap=9999))
    f["B4"] = y * g(lambda x: L.notices(x, names))
    f["cap15"] = y * g(lambda x: L.days(x, names, cap=15))
    f["cap45"] = y * g(lambda x: L.days(x, names, cap=45))
    f["less10"] = y * g(lambda x: L.days(x, names, drop=10))
    f["less30"] = y * g(lambda x: L.days(x, names, drop=30))
    fb = [k for k, v in f.items() if v is None]
    for k in fb:
        f[k] = f["N3"]
    return f, fb, S(q), I(q)


def line(F, A, qs, k, ref=None):
    m = [abs(F[q][k] - A[q]) / A[q] for q in qs]
    s = f"miss {100 * sum(m) / len(m):6.1f}%"
    if ref:
        o = [abs(F[q][ref] - A[q]) / A[q] for q in qs]
        s += f"  rival {ref} {100 * sum(o) / len(o):6.1f}%  won {sum(x < z for x, z in zip(m, o))} of {len(m)}"
    return s


def avg(F, A, qs, k):
    return sum(abs(F[q][k] - A[q]) / A[q] for q in qs) / len(qs)


def grade(F, A, qs, ref, flip=0):
    n = len(qs)
    w = [abs(F[q]["MAIN"] - A[q]) < abs(F[q][ref] - A[q]) for q in qs]
    m, o = avg(F, A, qs, "MAIN"), avg(F, A, qs, ref)
    if n < 12:
        return "too few"
    won, l8 = sum(w) - flip, sum(w[-8:]) - flip
    if won / n >= .7 and l8 >= 5 and m < o:
        return "worth building"
    if m <= .9 * o and won / n >= .5:
        return "build with caution"
    return "skip"


if __name__ == "__main__":
    out = open(HERE / "scores.csv", "w", newline="", encoding="utf-8")
    W = csv.writer(out)
    for co in ("Western", "Ensign", "Total"):
        A = REP[co]
        F, FB = {}, {}
        for q in ALLQ if co != "Total" else COUNTED[co]:
            if q in A and q in REL[co]:
                F[q], FB[q], s, i = forecast(co, q)
                if co == "Western" and len(F) == 1:
                    W.writerow(["company", "quarter", "reported", "release", *F[q]])
                W.writerow([co, q, A[q], REL[co][q], *[round(v, 1) for v in F[q].values()]])
        qs = [q for q in COUNTED[co] if q in F]
        nx = [k for k in F[qs[0]] if k[0] == "N"]
        al = nx + [k for k in F[qs[0]] if k[0] == "I"]
        bs = ["B1", "B2", "B3", "B4", "cap15", "cap45"]
        h, hn = (min(ks, key=lambda k: avg(F, A, qs, k)) for ks in (al, nx))
        hb = min(bs[:4], key=lambda k: avg(F, A, qs, k))
        print(f"\n===== {co}: {len(qs)} counted quarters {'(information only)' if co == 'Total' else ''}")
        print("quarter reported   main  miss |", h, "miss |", hn, "miss | release, days after quarter end")
        for q in F:
            e = lambda k: f"{F[q][k]:7.0f} {100 * (F[q][k] / A[q] - 1):+6.1f}%"
            print(q, f"{A[q]:7.0f}", e("MAIN"), "|", e(h), "|", e(hn), "|", REL[co][q],
                  (REL[co][q] - bounds(q)[1]).days + 1, "" if q in qs else "not counted")
        print("fallback to N3:", {k: [q for q in F if k in FB[q]] for k in F[qs[0]] if any(k in FB[q] for q in F)})
        print("GRADE A, industry allowed:", grade(F, A, qs, h), "|", line(F, A, qs, "MAIN", h),
              "| one win flipped:", grade(F, A, qs, h, 1))
        print("GRADE A, no industry     :", grade(F, A, qs, hn), "|", line(F, A, qs, "MAIN", hn))
        print("GRADE B                  :", grade(F, A, qs, hb), "|", line(F, A, qs, "MAIN", hb))
        print("last 8                   :", line(F, A, qs[-8:], "MAIN", h), "| no industry", line(F, A, qs[-8:], "MAIN", hn))
        ns = [q for q in qs if q not in FZ["score_without_seen"][co]]
        print("without seen quarters    :", line(F, A, ns, "MAIN", h))
        print("all scored quarters      :", line(F, A, list(F), "MAIN", h))
        print("before 2020 | after 2023 :", line(F, A, [q for q in qs if q < "2020"], "MAIN", h), "|",
              line(F, A, [q for q in qs if q > "2020"], "MAIN", h))
        print("each quarter removed     :", {q: grade(F, A, [x for x in qs if x != q], h) for q in qs
                                             if grade(F, A, [x for x in qs if x != q], h) != grade(F, A, qs, h)} or "no change")
        print("every forecast: miss, main's wins against it")
        for k in ["MAIN", *al, *bs, "less10", "less30"]:
            print(f"   {k:7}", line(F, A, qs, "MAIN", k) if k != "MAIN" else line(F, A, qs, k),
                  "| last 8", f"{100 * avg(F, A, qs[-8:], k):.1f}%")
        for k in ("less10", "less30"):
            print("   partial", k, line(F, A, qs, k, h))
    out.close()

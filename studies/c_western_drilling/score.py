"""Scores frozen_choices.json. Reads revenue.csv (local), the earlier study's lists and counting rule (unchanged), and the oil price.
  python score.py        the score      python score.py --fake     test run on made-up revenue, to see that it runs; prints no growth and no forecast"""
import csv, datetime as dt, pathlib, random, sys
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "c_western_energy"))
import score as W                     # the earlier study: Lists (the frozen count), qn, bounds, dates, rigs running
import openpyxl
FAKE = "--fake" in sys.argv
qn, OWN, DAY = W.qn, W.FZ["names"]["Western"], dt.timedelta(1)
COUNTED = [f"{y}Q{k}" for y in (2018, 2019, 2024, 2025, 2026) for k in (1, 2, 3, 4)][:-1]
INFO = [f"2023Q{k}" for k in (1, 2, 3, 4)]
SEEN = ["2024Q1", "2025Q2", "2025Q4"]

WTI, col = {}, None
for r in openpyxl.load_workbook(H.parent / "c_mmg/data/CMO-Historical-Data-Monthly.xlsx", read_only=True)["Monthly Prices"].iter_rows(values_only=True):
    if col is None and "Crude oil, WTI" in r:
        col = r.index("Crude oil, WTI")
    if isinstance(r[0], str) and r[0][4:5] == "M" and isinstance(r[col], (int, float)):
        WTI.setdefault(f"{r[0][:4]}Q{(int(r[0][5:]) + 2) // 3}", []).append(r[col])
WTI = {q: sum(v) / 3 for q, v in WTI.items() if len(v) == 3}

R, U, P, PY, REL = {}, {}, {}, {}, dict(W.REL["Western"])      # PY: price per day a year ago as printed in the same report (amendment)
if FAKE:
    random.seed(1)
    for y in range(2015, 2027):
        for k in range(1, 5):
            q = f"{y}Q{k}"
            R[q], U[q], P[q] = random.uniform(20, 60), random.uniform(3, 9), random.uniform(20, 30)
            PY[q] = random.uniform(20, 30)
    REL.update({q: W.bounds(q)[1] + 28 * DAY for q in INFO})
else:
    for r in csv.DictReader(open(H / "revenue.csv", encoding="utf-8")):
        q = r["quarter"]
        R[q] = float(r["segment_revenue"]) / 1000
        if r["us_days"]:
            U[q] = float(r["us_days"]) * float(r["us_revenue_per_day_usd"]) * float(r["cad_per_usd"]) / 1e6
        if r["canada_revenue_per_day"]:
            P[q] = float(r["canada_revenue_per_day"])
        if r["canada_revenue_per_day_year_ago_same_report"]:
            PY[q] = float(r["canada_revenue_per_day_year_ago_same_report"])
        if q in INFO:
            REL[q] = dt.date.fromisoformat(r["report_date"])
RUN = {q: v[0] for q, v in W.RUN["Western"].items() if v[0]}
mean = lambda v: sum(v) / len(v)


def forecast(q, before=5, drop=0, only_main=False):
    y, l, l5 = qn(q, -4), qn(q, -1), qn(q, -5)
    last = REL[q] - before * DAY
    full = W.Lists(last)
    edge = {"2018Q1": (2017, 2018), "2023Q1": (2022, 2023)}.get(q)
    ya = W.Lists(last, floor=edge) if edge else full
    gS = ya.days(q, OWN, drop=drop) / ya.days(y, OWN, drop=drop)
    f = {"MAIN": (R[y] - U[y]) * gS + U[l]}
    if only_main:
        return f["MAIN"]
    C = lambda k: R[k] - U[k]
    A = lambda k: full.days(k, None)
    S = lambda k: full.days(k, OWN)
    gA, price = ya.days(q, None) / ya.days(y, None), P[l] / PY[l] if l in PY else None
    past = [qn(q, -k) for k in range(1, 7)]
    f["S1"] = R[y] * gS
    f["S2"] = C(y) * gS * price + U[l] if price else None
    f["S3"] = C(l) * S(q) / S(l) + U[l]
    f["N1"], f["N2"] = R[l], R[y]
    f["N3"] = R[y] * R[l] / R[l5] if l5 in R else None
    st = [R[qn(q, k)] / R[qn(q, k - 1)] for k in (-4, -8) if qn(q, k) in R and qn(q, k - 1) in R]
    f["N4"] = R[l] * mean(st) if st else None
    f["N5"] = (R[l] + R[y]) / 2
    f["N6"] = (R[y] + R[qn(q, -8)]) / 2 if qn(q, -8) in R else None
    f["N7"] = (R[y] + f["N3"]) / 2 if f["N3"] else None
    for n in (3, 4, 6):
        f[f"M{n}"] = mean([R[k] for k in past[:n]]) if all(k in R for k in past[:n]) else None
    f["N8"] = R[y] * RUN[q] / RUN[y] if q in RUN and y in RUN else None
    e = [RUN[k] for k in past[:4] if k in RUN]
    f["N9"] = f["M4"] * RUN[q] / mean(e) if q in RUN and len(e) >= 3 else None
    f["N10"] = (f["N3"] + f["N8"]) / 2 if f["N3"] and f["N8"] else None
    f["N11"] = C(y) + U[l]
    f["N12"] = C(y) * price + U[l] if price else None
    f["O1"] = R[y] * WTI[q] / WTI[y]
    f["O2"] = R[y] * (1 + WTI[q] / WTI[y]) / 2
    f["O3"] = R[l] * WTI[q] / WTI[l]
    f["O4"] = R[y] * (1 + WTI[l] / WTI[l5]) / 2
    f["I1"], f["I1s"] = R[y] * gA, C(y) * gA + U[l]
    f["I1p"] = C(y) * gA * price + U[l] if price else None
    f["I2"], f["I2s"] = R[l] * A(q) / A(l), C(l) * A(q) / A(l) + U[l]
    f["I3"] = (f["I1s"] + f["N3"]) / 2 if f["N3"] else None
    f["I4"] = (f["I1s"] + f["I2s"]) / 2
    f["I5"] = (f["I1s"] + f["N8"]) / 2 if f["N8"] else None
    f["I6"] = f["I1"] * (R[l] / R[l5]) / (A(l) / A(l5)) if l5 in R and A(l5) else None
    f["I7"] = (f["I1"] + f["I6"]) / 2 if f["I6"] else None
    for n in (2, 3, 4):
        k = past[:n]
        f[f"K{n}"] = sum(C(j) for j in k) / sum(A(j) for j in k) * A(q) + U[l] if all(j in U and A(j) for j in k) else None
    f["J1"] = mean([f["I1s"], f["I2s"], f["K4"]]) if f["K4"] else None
    f["J2"] = (f["I1s"] + f["O2"]) / 2
    return f


miss = lambda f, q: abs(f - R[q]) / R[q]


def grade(m, o, flip=0):
    n, w = len(m), [a < b for a, b in zip(m, o)]
    if n < 12:
        return "too few"
    if (sum(w) - flip) / n >= .7 and sum(w[-8:]) - flip >= 5 and mean(m) < mean(o):
        return "worth building"
    return "build with caution" if mean(m) <= .9 * mean(o) and (sum(w) - flip) / n >= .5 else "skip"


def main():
    F, gaps = {}, {}
    for q in INFO + COUNTED:
        f = forecast(q)
        gaps[q] = [k for k, v in f.items() if v is None]
        F[q] = {k: f["I1"] if v is None else v for k, v in f.items()}
    keys = list(F[COUNTED[0]])
    A_ = [k for k in keys if k[0] in "NMOIKJ"and k != "MAIN"]
    free = [k for k in A_ if k[0] in "NMO"]
    ms = lambda k, qs: [miss(F[q][k], q) for q in qs]
    av = lambda k, qs=COUNTED: mean(ms(k, qs))
    h, hf, hb = min(A_, key=av), min(free, key=av), min(("S1", "S3"), key=av)

    def line(tag, qs, k="MAIN", ref=h):
        m, o = ms(k, qs), ms(ref, qs)
        print(f"{tag:42} {k} {100 * mean(m):5.1f}%  {ref} {100 * mean(o):5.1f}%  won {sum(a < b for a, b in zip(m, o))} of {len(qs)}  {grade(m, o) if len(qs) > 11 else ''}")
    if FAKE:
        print("test run on made-up revenue:", len(COUNTED), "counted,", len(A_), "rivals; gaps", {q: g for q, g in gaps.items() if g}); return
    with open(H / "scores.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["quarter", "reported", "results", *keys])
        for q in F:
            w.writerow([q, R[q], REL[q], *[round(v, 3) for v in F[q].values()]])
    print("COUNTED", len(COUNTED), "| hardest rival", h, "| hardest without any list figure", hf, "| harder shorter form", hb)
    line("GRADE A (the verdict)", COUNTED); m, o = ms("MAIN", COUNTED), ms(h, COUNTED)
    print("   with one win flipped:", grade(m, o, 1), "| two:", grade(m, o, 2))
    line("without any list figure in the rival", COUNTED, ref=hf); line("GRADE B", COUNTED, ref=hb)
    line("last 8", COUNTED[-8:]); line("last 8, rival without list", COUNTED[-8:], ref=hf)
    line("2018-2019", COUNTED[:8]); line("2024-2026", COUNTED[8:])
    line("without quarters partly seen", [q for q in COUNTED if q not in SEEN])
    line("without 2024 (year-ago base in 2023)", [q for q in COUNTED if q[:4] != "2024"])
    line("without 2026Q2 (five days missing)", [q for q in COUNTED if q != "2026Q2"])
    line("second quarters", [q for q in COUNTED if q[5] == "2"]); line("other quarters", [q for q in COUNTED if q[5] != "2"])
    line("2023, information", INFO); line("all scored", INFO + COUNTED)
    one = {q: grade(*[ms(k, [x for x in COUNTED if x != q]) for k in ("MAIN", h)]) for q in COUNTED}
    print("grade with one quarter removed:", {q: g for q, g in one.items() if g != grade(m, o)} or "no change")
    print("signed misses:", {q: f"{100 * (F[q]['MAIN'] / R[q] - 1):+.0f}%/{100 * (F[q][h] / R[q] - 1):+.0f}%" for q in F})
    print("days from quarter end to results:", {q: (REL[q] - W.bounds(q)[1]).days + 1 for q in COUNTED})
    print("rivals without an input (take I1):", {q: g for q, g in gaps.items() if g})
    print("US part, share of segment revenue:", {q: f"{100 * U[q] / R[q]:.0f}%" for q in F})
    print("every forecast: miss, last 8, main's wins, main's wins in last 8")
    for k in sorted(keys, key=av):
        w = [a < b for a, b in zip(m, ms(k, COUNTED))]
        print(f"   {k:5} {100 * av(k):5.1f}% {100 * av(k, COUNTED[-8:]):5.1f}%  {sum(w)} {sum(w[-8:])}")
    for tag, kw in (("lists to the day before results", dict(before=2)), ("last 3 days missing", dict(drop=3)), ("last 10 days missing", dict(drop=10)), ("last 30 days missing", dict(drop=30))):
        x = [miss(forecast(q, only_main=True, **kw), q) for q in COUNTED]
        print(f"{tag:34} {100 * mean(x):5.1f}%  won {sum(a < b for a, b in zip(x, o))} of {len(x)}  {grade(x, o)}")


main()

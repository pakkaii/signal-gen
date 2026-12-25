"""Independent rebuild of the CCU / Argentina test, written from frozen_choices.json and frozen_amendment.json (score.py was not copied).
Levels are recomputed from the saved official files, Argentina's year to date is re-read from CCU's accounts, segment sales are searched in
each release. Run: ../../.venv/Scripts/python -I -X utf8 review.py > out_review.txt"""
import csv, json, pathlib, re, subprocess
HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE / "data"


def rows(name):
    with open(HERE / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def n(q):                       # quarter as a running number
    return int(q[:4]) * 4 + int(q[5]) - 1


def name(i):
    return f"{i // 4}Q{i % 4 + 1}"


def avg(v):
    v = list(v)
    return sum(v) / len(v)


# ---------- 1. levels from the raw files
index = {a[:7]: b for a, b in json.load(open(RAW / "ipc.json", encoding="utf-8"))["data"]}
daily = {}
for f in sorted((RAW / "fx").glob("clp_*.json")):
    for day in json.load(open(f, encoding="utf-8"))["results"]:
        v = day["detalle"][0]["tipoCotizacion"]
        if v:
            daily[day["fecha"]] = 1 / v
end, month_level, avg_rate, avg_cpi, end_cpi, end_rate = {}, {}, {}, {}, {}, {}
for i in range(n("2017Q1"), n("2026Q3") + 1):
    y, k = i // 4, i % 4
    months = [f"{y}-{m:02d}" for m in (3 * k + 1, 3 * k + 2, 3 * k + 3)]
    per_month = [avg(v for d, v in daily.items() if d.startswith(m)) for m in months]
    last = daily[max(d for d in daily if d.startswith(months[2]))]
    end[i], end_cpi[i], end_rate[i] = index[months[2]] * last, index[months[2]], last
    month_level[i] = avg(index[m] * r for m, r in zip(months, per_month))
    avg_rate[i], avg_cpi[i] = avg(per_month), avg(index[m] for m in months)
gap = max(abs(end[n(r["quarter"])] / float(r["level_end"]) - 1) for r in rows("signals.csv"))
print(f"1. Levels rebuilt from raw files: largest difference from signals.csv {gap:.1e}")

# ---------- 2. figures against the documents
fig = {n(r["quarter"]): r for r in rows("figures.csv")}
seg = {i: float(r["segment_quarter"]) for i, r in fig.items()}
arg = {i: float(r["argentina_ytd"]) for i, r in fig.items()}


def text(p, mode="-layout"):
    return subprocess.run(["pdftotext", mode, "-enc", "UTF-8", str(p), "-"], capture_output=True).stdout.decode("utf-8", "replace")


print("\n2. Figures against the company files (release holds the quarter; accounts hold the Argentine year to date; own quarter column = new less old year to date)")
geo = json.load(open(RAW / "geo.json"))
for i in sorted(fig):
    q = name(i)
    pr, fs = RAW / f"ccu/pr_{q}.pdf", RAW / f"ccu/fs_{q}.pdf"
    a = b = c = "-"
    if pr.exists():
        v = f"{int(seg[i]):,}"
        a = "yes" if re.search(r"(?<![\d.,])" + v.replace(",", "[.,]") + r"(?![\d])", text(pr)) else "NO"
    if fs.exists():
        v = f"{round(arg[i] * 1000):,}"
        b = "yes" if re.search(v.replace(",", "[.,]"), text(fs)) else "NO"
        col = geo[q]["Argentina"]
        if len(col) == 4 and i % 4:
            c = f"{col[2] / 1000 - (arg[i] - arg[i - 1]):+.3f}"
    print(f"   {q} segment {seg[i]:9,.0f} in release: {a:3s} | Argentina to date {arg[i]:11,.1f} in accounts: {b:3s} | printed quarter less difference: {c}")

# ---------- 3. the two scores
START = n("2018Q3")


class Model:
    """amended=False: every year from 2018 rewritten whole (as frozen). amended=True: January to June 2018 stays as printed."""

    def __init__(self, amended):
        self.am = amended

    def carry(self, data, i, level):
        """year to date printed after quarter i, moved to `level`; pieces before the rule are carried from their own average level"""
        if i < START or (self.am and i in (START, START + 1)):
            first = i - i % 4
            tot = 0
            for j in range(first, min(i, START - 1) + 1):
                piece = data[j] - (data[j - 1] if j % 4 else 0)
                tot += piece * level / month_level[j]
            if i >= START:
                tot += (data[i] - data[START - 1]) * level / end[i]
            return tot
        return data[i] * level / end[i]

    def reprinted(self, data, i, level):
        """what CCU will show for the same months at the next quarter end"""
        if self.am and i == START - 1:
            return data[i]
        if self.am and i == START:
            return data[START - 1] + (data[i] - data[START - 1]) * level / end[i]
        return self.carry(data, i, level)

    def fresh(self, data, i, level):
        """own sales of quarter i at `level`"""
        return self.carry(data, i, level) - (self.carry(data, i - 1, level) if i % 4 else 0)

    def predict(self, i):
        prev, ya, pya = i - 1, i - 4, i - 5
        growth = self.carry(arg, prev, 1) / self.carry(arg, pya, 1)
        growth_q = self.fresh(arg, prev, 1) / self.fresh(arg, pya, 1)
        qa = lambda j: arg[j] - (arg[j - 1] if j % 4 else 0)
        oth = lambda j: seg[j] - qa(j)
        g_oth = oth(prev) / oth(pya) if oth(prev) > 0 and oth(pya) > 0 else 1
        others = oth(ya) * min(2, max(.5, g_oth))
        claw = self.reprinted(arg, prev, end[i]) - arg[prev] if i % 4 else 0
        o = self.fresh(arg, ya, end[i])
        o_avg = self.fresh(arg, ya, month_level[i])
        tot, run = {}, 0
        for j in sorted(seg):
            run = seg[j] + (run if j % 4 else 0)
            tot[j] = run
        out = {"MAIN": claw + o * growth + others, "V1": claw + o + others, "V2": claw + o * growth_q + others,
               "V3": (self.reprinted(tot, prev, end[i]) - tot[prev] if i % 4 else 0) + self.fresh(tot, ya, end[i]) * self.carry(tot, prev, 1) / self.carry(tot, pya, 1),
               "R1": seg[prev], "R2": seg[ya], "R3": seg[ya] * seg[prev] / seg[pya]}
        if i - 8 in seg:
            out["R4"] = (seg[ya] + seg[i - 8]) / 2
        rule = ya >= START
        out["R5"] = qa(ya) / (end_rate[ya] if rule else avg_rate[ya]) * avg_cpi[i] / (end_cpi[ya] if rule else avg_cpi[ya]) * avg_rate[i] + oth(ya)
        out["R6"] = o_avg * growth + others
        # rivals nobody named
        out["X4"] = avg(seg[i - k] for k in range(1, 5))          # mean of the last four quarters (asked for in TEST_BRIEF_R5)
        out["X6"] = o_avg + others                                 # careful arithmetic with no growth guess and no rewriting
        out["X6b"] = o_avg + oth(ya)                               # the same, other countries as a year ago
        out["C"] = o * growth + others
        return out


COUNT = [i for i in range(n("2018Q4"), n("2019Q4") + 1)] + [i for i in range(n("2024Q1"), n("2026Q3") + 1)]
NAMES = ["MAIN", "V1", "V2", "V3", "R1", "R2", "R3", "R4", "R5", "R6", "X4", "X6", "X6b", "C"]
RIVALS = ["R1", "R2", "R3", "R4", "R5", "R6"]
err = {}
for lab, am, file in (("FROZEN", False, "forecasts.csv"), ("CORRECTED", True, "forecasts_amended.csv")):
    m = Model(am)
    P = {i: m.predict(i) for i in range(START, n("2026Q3") + 1)}
    theirs = {n(r["quarter"]): r for r in rows(file)}
    diff = max(abs(P[i][k] - float(theirs[i][k])) for i in P for k in P[i] if k in theirs[i] and theirs[i][k])
    E = err[lab] = {i: {k: abs(v - seg[i]) / seg[i] * 100 for k, v in P[i].items()} for i in P}
    print(f"\n3. {lab}: largest difference from the tester's {file}, any quarter or version: {diff:.2f} million pesos")
    for what, qs in (("counted", COUNT), ("last 8", COUNT[-8:]), ("Q4 2018 to 2019", COUNT[:5]), ("2024 on", COUNT[5:]), ("the 15 with a two-year average", COUNT[1:])):
        print(f"   {what} ({len(qs)}): " + ", ".join(f"{k} {avg(E[i][k] for i in qs if k in E[i]):.2f} ({sum(E[i]['MAIN'] < E[i][k] for i in qs if k in E[i])}/{sum(k in E[i] for i in qs)})" for k in NAMES))
    print("   misses weighted by size, total miss over total sales, counted: " + ", ".join(f"{k} {sum(E[i][k] * seg[i] for i in COUNT if k in E[i]) / sum(seg[i] for i in COUNT if k in E[i]):.1f}" for k in ("MAIN", "R2", "R4", "R6", "X6")))


def word(E, qs, rival):
    qs = [i for i in qs if rival in E[i]]
    a, b, w = avg(E[i]["MAIN"] for i in qs), avg(E[i][rival] for i in qs), sum(E[i]["MAIN"] < E[i][rival] for i in qs)
    l8 = [i for i in COUNT[-8:] if i in qs]
    if len(qs) < 12:
        v = "too few"
    elif a < b and w / len(qs) >= .7 and sum(E[i]["MAIN"] < E[i][rival] for i in l8) >= 5:
        v = "worth building"
    elif a <= .9 * b and w / len(qs) >= .5:
        v = "caution"
    else:
        v = "skip"
    return f"{a:.1f} v {b:.1f} ({100 * (1 - a / b):+.0f}%), {w}/{len(qs)} -> {v}"


print("\n4. Verdict word against each rival, one at a time (counted quarters)")
for lab, E in err.items():
    for r in RIVALS + ["X4", "X6", "X6b"]:
        print(f"   {lab:9s} {r:3s} {word(E, COUNT, r)}")


def hardest(E, qs, pool=RIVALS):
    """compared on the quarters both have, so that a rival short of one quarter is not passed over"""
    c = [i for i in qs if all(r in E[i] for r in pool)]
    return min(pool, key=lambda r: avg(E[i][r] for i in c))


print("\n5. Leave one quarter out (corrected version; hardest named rival chosen again each time on common quarters)")
E = err["CORRECTED"]
for q in COUNT:
    s = [i for i in COUNT if i != q]
    h = hardest(E, s)
    print(f"   without {name(q)}: hardest {h}; against it {word(E, s, h)}; v R6 {word(E, s, 'R6')}; v R4 {word(E, s, 'R4')}; v X6 {word(E, s, 'X6')}")
SHOCK = {"crash of 2018 and rebound (2018Q4)": ["2018Q4"], "early 2019 (2019Q1, 2019Q2)": ["2019Q1", "2019Q2"], "August 2019 slump (2019Q3, 2019Q4)": ["2019Q3", "2019Q4"],
         "after the December 2023 devaluation (2024)": ["2024Q1", "2024Q2", "2024Q3", "2024Q4"], "2025": ["2025Q1", "2025Q2", "2025Q3", "2025Q4"], "2026": ["2026Q1", "2026Q2", "2026Q3"]}
print("\n6. By separate shock: average miss inside each, then the score without it (corrected version)")
wins = 0
for lab, qs in SHOCK.items():
    inside = [n(q) for q in qs]
    s = [i for i in COUNT if i not in inside]
    wins += avg(E[i]["MAIN"] for i in inside) < avg(E[i]["R6"] for i in inside)
    print(f"   {lab}: MAIN {avg(E[i]['MAIN'] for i in inside):.1f} R2 {avg(E[i]['R2'] for i in inside):.1f} R6 {avg(E[i]['R6'] for i in inside):.1f} X6 {avg(E[i]['X6'] for i in inside):.1f} | without: v R6 {word(E, s, 'R6')}; v R4 {word(E, s, 'R4')}")
print(f"   shocks in which the corrected formula is closer than careful arithmetic: {wins} of {len(SHOCK)}")
print("\n7. The same leave-one-out for the frozen version, verdict words only:", {name(q): word(err["FROZEN"], [i for i in COUNT if i != q], hardest(err["FROZEN"], [i for i in COUNT if i != q])).split("> ")[1] for q in COUNT})

print("\n8. Was January to June 2018 left alone? CCU's fourth-quarter 2018 release gives the segment with and without the inflation rule")
print(f"   effect printed: quarter {171884 - 149216:,}, year {483926 - 476688:,}, so July to September {(483926 - 476688) - (171884 - 149216):,}")
q3, y3, h1, y4 = arg[START] - arg[START - 1], arg[START], arg[START - 1], arg[START + 1]
f = end[START + 1] / end[START]
q4 = y4 - h1 - q3 * f
e3 = q3 * (1 - month_level[START] / end[START])
print(f"   if only July onward was rewritten: Q3 effect {e3:,.0f}, Q4 effect {q3 * (f - 1) + q4 * (1 - month_level[START + 1] / end[START + 1]):,.0f}")
m = Model(False)
h1x = m.carry(arg, START - 1, end[START])
own3 = y3 - h1x
own4 = y4 - m.carry(arg, START, end[START + 1])
print(f"   if the whole year had been rewritten: Q3 effect {h1x - h1 + own3 * (1 - month_level[START] / end[START]):,.0f}, Q4 effect {m.carry(arg, START, end[START + 1]) - y3 + own4 * (1 - month_level[START + 1] / end[START + 1]):,.0f}")

print("\n9. Cencosud, reported basis, 2022 (Quartr documents 4123051 page 32 and 4123050 pages 36-37), million pesos")
print(f"   nine months 10,279,796 less six months 6,390,271 = {10279796 - 6390271:,}; printed July to September 3,889,526")
print(f"   inflation-rule effect on sales: nine months {490680 - 191924:,} less six months {169721 + 20964:,} = {490680 - 191924 - 169721 - 20964:,}; printed quarter {320959 - 212888:,}")

print("\n10. Provisional fourth quarter 2026 (tester's assumptions: prices +1.5% in November and December, rate of 24 December)")
i = n("2026Q4")
end[i] = index["2026-10"] * 1.015 ** 2 * daily[max(daily)]
month_level[i], avg_rate[i], avg_cpi[i], end_rate[i], end_cpi[i] = end[i], 1, 1, 1, 1
p = Model(True).predict(i)
print("   " + ", ".join(f"{k} {p[k]:,.0f}" for k in ("MAIN", "V1", "V2", "R2", "R4")))

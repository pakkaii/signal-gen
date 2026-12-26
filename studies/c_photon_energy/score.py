"""Scores the frozen formula and rivals (frozen_choices.json). Reads data/figures.csv (local) and signal.csv."""
import calendar, csv, json, math, pathlib, statistics as st, sys
HERE = pathlib.Path(__file__).resolve().parent
FZ = json.load(open(HERE / "frozen_choices.json", encoding="utf8"))
days = lambda k: calendar.monthrange(*k)[1]
back = lambda k, n: ((k[0] * 12 + k[1] - 1 - n) // 12, (k[0] * 12 + k[1] - 1 - n) % 12 + 1)
key = lambda s: (int(s[:4]), int(s[5:7]))
mean = lambda v: sum(v) / len(v) if v and all(x is not None for x in v) else None
FIG = {key(r["month"]): r for r in csv.DictReader(open(HERE / "data/figures.csv", encoding="utf8"))}
SIG = {key(r["month"]): r for r in csv.DictReader(open(HERE / "signal.csv"))}
KWP = {k: float(r["kwp"]) for k, r in FIG.items() if r["kwp"]}
a = {k: float(r["prod"]) / KWP[k] / days(k) for k, r in FIG.items() if r["prod"] and k in KWP}       # output per kWp per day
p = {k: float(r["proj"]) / KWP[k] / days(k) for k, r in FIG.items() if r["proj"] and k in KWP}       # projection, same unit
x = {k: float(r["sun_over_normal"]) for k, r in SIG.items() if float(r["weight_with_data"]) >= .6}
xn = {k: float(r["national_sun_over_normal"]) for k, r in SIG.items() if r["national_sun_over_normal"]}
nh = {k: float(r["normal_hours_a_day"]) for k, r in SIG.items()}
def angstrom(k):                       # share of a usual month's light that moves with sunshine: 0.50 s / (0.25 + 0.50 s)
    d = sum(calendar.monthrange(k[0], i)[1] for i in range(1, k[1])) + 15
    dec = math.radians(23.45) * math.sin(2 * math.pi * (284 + d) / 365)
    N = 24 / math.pi * math.acos(-math.tan(math.radians(49.4)) * math.tan(dec)); s = nh[k] / N
    return .5 * s / (.25 + .5 * s)
half = lambda k: 4 <= k[1] <= 9
def r12(k, sunclean=None):             # last 12 months' output over projection, at least 10 of them
    ks = [back(k, i) for i in range(1, 13)]; ks = [q for q in ks if q in a and q in p and (sunclean is None or q in x)]
    if len(ks) < 10: return None
    return sum(a[q] * days(q) for q in ks) / sum(p[q] * days(q) * (1 if sunclean is None else 1 + sunclean(q) * (x[q] - 1)) for q in ks)
def same(k, n, d=a):                   # average of the same calendar month over the last n years, or as many as exist (n=99: all)
    v = [d[(y, k[1])] for y in range(k[0] - 1, 2012, -1) if (y, k[1]) in d]
    return mean(v[:n]) if v else None
def season3(k):                        # last three months, x what the same calendar months usually do
    ks = [back(k, i) for i in (1, 2, 3)]; b = [same(q, 99) if q[0] == k[0] else same((k[0], q[1]), 99, {z: v for z, v in a.items() if z < q}) for q in ks]
    n = same(k, 99)
    if n is None or any(q not in a for q in ks) or any(v is None for v in b): return None
    return n * sum(a[q] * days(q) for q in ks) / sum(v * days(q) for v, q in zip(b, ks))
def level(k, n):                       # average of same months x last 12 months over their own such average
    ks = [back(k, i) for i in range(1, 13)]; b = [(a.get(q), same(q, n)) for q in ks]; b = [(u, v, q) for (u, v), q in zip(b, ks) if u is not None and v is not None]
    n0 = same(k, n)
    return n0 * sum(u * days(q) for u, v, q in b) / sum(v * days(q) for u, v, q in b) if n0 and len(b) >= 10 else None
def slope(k, base, sun, group=None):   # least squares through zero of (output / base - 1) on (sun - 1), earlier months only
    ks = [q for q in sorted(a) if q < k and q in sun and base(q) is not None and (group is None or group(q) == group(k))]
    if len(ks) < (FZ["min_learning_months"] if group is None else FZ["min_learning_months_per_half"]): return None
    X = [sun[q] - 1 for q in ks]; Y = [a[q] / base(q) - 1 for q in ks]
    return sum(u * v for u, v in zip(X, Y)) / sum(u * u for u in X)
def mul(*v):
    if any(z is None for z in v): return None
    r = 1
    for z in v: r *= z
    return r
ly = lambda k: a.get(back(k, 12))
pr = lambda k: p.get(back(k, 12)) if back(k, 12) in p else same(k, 3)      # last year's projection; if missing, 3 same months
prr = lambda k: mul(pr(k), r12(k))
def withsun(base, sun=None, group=None, fixed=None):
    def f(k):
        s = sun or x
        if k not in s: return None
        c = fixed(k) if callable(fixed) else fixed if fixed is not None else slope(k, base, s, group)
        return mul(base(k), None if c is None else 1 + c * (s[k] - 1))
    return f
MAIN = withsun(prr, group=half)
SIDE = {"trailing result cleaned of its own sunshine": lambda k: (lambda f: None if k not in x else mul(pr(k), r12(k, angstrom), 1 + angstrom(k) * (x[k] - 1)))(0),
        "slope from the textbook light rule, nothing learned": withsun(prr, fixed=angstrom)}
def yoygrow(k): return mul(ly(k), None if back(k, 1) not in a or back(k, 13) not in a else a[back(k, 1)] / a[back(k, 13)])
def yr12(k):
    u = [a.get(back(k, i)) for i in range(1, 13)]; v = [a.get(back(k, i)) for i in range(13, 25)]
    return mul(ly(k), None if None in u + v else sum(u) / sum(v))
A = {"projection x last 12 months' result": prr, "last year's projection": pr, "same month last year": ly,
     **{f"average of {n} same months": (lambda n: lambda k: same(k, n))(n) for n in (2, 3, 4, 5)}, "average of all same months": lambda k: same(k, 99),
     "last 3 months x usual season": season3, "all same months x last 12 months' level": lambda k: level(k, 99), "3 same months x last 12 months' level": lambda k: level(k, 3),
     "last year x latest growth": yoygrow, "last year x growth of last 12 months": yr12, "same as last month": lambda k: a.get(back(k, 1)),
     "half last month, half last year": lambda k: mean([a.get(back(k, 1)), ly(k)]),
     "average of last 3 months": lambda k: mean([a.get(back(k, i)) for i in (1, 2, 3)]), "average of last 4 months": lambda k: mean([a.get(back(k, i)) for i in (1, 2, 3, 4)]),
     "average of last 6 months": lambda k: mean([a.get(back(k, i)) for i in range(1, 7)])}
def mix(*n): return lambda k: mean([A0[i](k) for i in n])
A0 = dict(A); P, Y3, Y5, YA, S3, L, LV = ("projection x last 12 months' result", "average of 3 same months", "average of 5 same months", "average of all same months",
     "last 3 months x usual season", "same month last year", "all same months x last 12 months' level")
for c in [(P, L), (P, Y3), (P, Y5), (P, YA), (P, S3), (YA, S3), (Y5, S3), (Y3, S3), (YA, L), (P, YA, S3), (P, Y3, S3), (P, Y5, S3), (P, YA, S3, L), (P, LV)]:
    A["mix: " + " + ".join(c)] = mix(*c)
B = {"no trailing result": withsun(pr, group=half), "one slope all year": withsun(prr), "straight ratio, no slope": withsun(prr, fixed=1.0),
     "national sunshine": withsun(prr, sun=xn, group=half), "national sunshine, one slope": withsun(prr, sun=xn),
     "all same months x sun, two slopes": withsun(lambda k: same(k, 99), group=half), "3 same months x sun, two slopes": withsun(lambda k: same(k, 3), group=half),
     "last 3 months x season x sun, two slopes": withsun(season3, group=half),
     "last year x change in sunshine": lambda k: mul(ly(k), x[k] / x[back(k, 12)] if k in x and back(k, 12) in x else None),
     "last year x change in sunshine, textbook slope": lambda k: mul(ly(k), (1 + angstrom(k) * (x[k] - 1)) / (1 + angstrom(k) * (x[back(k, 12)] - 1)) if k in x and back(k, 12) in x else None)}
start = key(FZ["first_scored_month"]); ALL = [k for k in sorted(a) if k >= start]
prev = lambda k: back(k, 1) if back(k, 1) in KWP else back(k, 2)
moved = [k for k in ALL if abs(KWP[k] / KWP[prev(k)] - 1) > FZ["size_change_left_out"]]
derived = [k for k in ALL if FIG[k]["note"]]
left = set(moved) | {key(s) for s in FZ["left_out"]}
def fc(f, k):                          # kWh: per-kWp forecast x size in the last report in print x days
    v = f(k); return None if v is None else v * KWP[prev(k)] * days(k)
act = {k: float(FIG[k]["prod"]) for k in ALL}
def run(ks, quiet=False):
    m = {k: fc(MAIN, k) for k in ks}; ks = [k for k in ks if m[k] is not None]
    miss = lambda f, ks=ks: st.mean(abs(f[k] / act[k] - 1) for k in ks)
    out = {}
    for g, D in (("A", A), ("B", B), ("side", SIDE)):
        for n, f in D.items():
            F = {k: fc(f, k) for k in ks}; ok = [k for k in ks if F[k] is not None]
            if len(ok) == len(ks) and ks: out[(g, n)] = (miss(F), sum(abs(m[k] - act[k]) < abs(F[k] - act[k]) for k in ks), sum(abs(F[k] - act[k]) for k in ks) / sum(act[k] for k in ks))
            elif not quiet: print("   not scored (missing in", len(ks) - len(ok), "months):", g, n)
    return ks, m, miss(m), sum(abs(m[k] - act[k]) for k in ks) / sum(act[k] for k in ks), out
def verdict(w, n, l8, mm, rm):
    if n < 12: return "too few"
    if w / n >= .7 and l8 >= 5 and mm < rm: return "worth building"
    if mm <= .9 * rm and w / n >= .5: return "build with caution"
    return "skip"
def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cnt = [k for k in ALL if not 2020 <= k[0] <= 2023 and k not in left]
    ks, m, mm, mv, out = run(cnt); s = lambda k: f"{k[0]}-{k[1]:02d}"
    print("counted months", len(ks), s(ks[0]), "to", s(ks[-1]), "| left out, size moved:", [s(k) for k in moved], "| derived from year-to-date:", [s(k) for k in derived], "| no forecast:", [s(k) for k in cnt if k not in ks])
    print(f"MAIN miss {mm:.1%}, by volume {mv:.1%}")
    H = {}
    for g in ("A", "B", "side"):
        print("--", {"A": "GRADE A: no sunshine", "B": "GRADE B: shorter forms that use sunshine", "side": "side versions"}[g])
        for (q, n), (r, w, v) in sorted(out.items(), key=lambda z: z[1][0]):
            if q == g: print(f"   {r:6.1%}  by volume {v:6.1%}  main closer in {w} of {len(ks)}  {n}"); H.setdefault(g, n)
    for g, D in (("A", A), ("B", B)):
        F = {k: fc(D[H[g]], k) for k in ks}; win = {k: abs(m[k] - act[k]) < abs(F[k] - act[k]) for k in ks}
        def show(t, q):
            if q: print(f"   {t}: {sum(win[k] for k in q)} of {len(q)}; miss {st.mean(abs(m[k]/act[k]-1) for k in q):.1%} against {st.mean(abs(F[k]/act[k]-1) for k in q):.1%}; median {st.median(abs(m[k]/act[k]-1) for k in q):.1%} against {st.median(abs(F[k]/act[k]-1) for k in q):.1%}")
        l8 = ks[-8:]; w = sum(win.values()); rm = out[(g, H[g])][0]
        print(f"== GRADE {g}, hardest: {H[g]}"); show("counted", ks); show("last 8", l8)
        print("   VERDICT", verdict(w, len(ks), sum(win[k] for k in l8), mm, rm), "| one win flipped:", verdict(w - 1, len(ks), sum(win[k] for k in l8) - 1, mm, rm))
        show("2016 to 2019", [k for k in ks if k[0] < 2020]); show("2024 on", [k for k in ks if k[0] > 2023])
        show("April to September", [k for k in ks if half(k)]); show("October to March", [k for k in ks if not half(k)])
        seen = {key(z) for z in FZ["partly_seen"]}; show("without months partly seen", [k for k in ks if k not in seen])
        out2 = sorted(ks, key=lambda k: abs(F[k] / act[k] - 1))[:-3]; show("without the rival's 3 worst months", out2)
        lo = [(st.mean(abs(m[k]/act[k]-1) for k in ks if k != q) / st.mean(abs(F[k]/act[k]-1) for k in ks if k != q), s(q)) for q in ks]
        print(f"   our miss / rival's miss with any one month removed: {min(lo)[0]:.2f} (without {min(lo)[1]}) to {max(lo)[0]:.2f} (without {max(lo)[1]})")
        al = [k for k in ALL if fc(MAIN, k) is not None and fc(D[H[g]], k) is not None]; mk = {k: fc(MAIN, k) for k in al}; fk = {k: fc(D[H[g]], k) for k in al}
        print(f"   all months incl. 2020 to 2023 and left-out: {sum(abs(mk[k]-act[k]) < abs(fk[k]-act[k]) for k in al)} of {len(al)}; miss {st.mean(abs(mk[k]/act[k]-1) for k in al):.1%} against {st.mean(abs(fk[k]/act[k]-1) for k in al):.1%}")
    L8 = {k: fc(ly, k) for k in ks}
    print("direction: right side of last year's same month in", sum((m[k] > L8[k]) == (act[k] > L8[k]) for k in ks), "of", len(ks))
    k = ks[-1]; print("newest slopes: all months together", round(slope((2026, 12), prr, x, lambda q: True) or 0, 2), {("Apr-Sep" if h else "Oct-Mar"): round(slope(q, prr, x, half), 2) for h, q in ((1, (2027, 4)), (0, (2026, 12))) if slope(q, prr, x, half)})
    import datetime as dt
    ld = [(dt.date.fromisoformat(FIG[k]["release"]) - dt.date(k[0] + k[1] // 12, k[1] % 12 + 1, FZ["sun_out_by_day"])).days for k in ks if FIG[k]["release"]]
    print("lead in days from the", FZ["sun_out_by_day"], "th: shortest", min(ld), "middle", st.median(ld), "longest", max(ld), "of", len(ld), "dated")
if __name__ == "__main__": main()

"""Independent rebuild for the review, written from frozen_choices.json. Reads DMI's daily files of the Alm. Brand study
(read only), claims.csv, normals.csv, shares.csv. Prints averages, wins and verdict words only."""
import csv, json, math, statistics as st, pathlib, sys
from collections import defaultdict
import numpy as np
H = pathlib.Path(__file__).resolve().parent; AB = H.parent / "c_alm_brand"
sys.path.insert(0, str(AB)); from build_index import PROV            # only the list of municipalities by province
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
qi = lambda s: 4 * int(s[:4]) + int(s[5]) - 1
CUT = 4 * 2022 + 1                                                   # April to June 2022

# ---------- index from the daily files
pop = json.load(open(AB / "data/pop.json")); gi = pop["dimension"]["geo"]["category"]["index"]
tot = sum(pop["value"][str(i)] for i in gi.values())
wt = {m: pop["value"][str(gi[g])] / tot / len(ms.split()) for g, ms in PROV.items() for m in ms.split()}
daily = {}
for par in ("max_wind_speed_3sec", "max_precip_30m"):
    d = defaultdict(dict)
    for y in range(2011, 2027):
        for r in rows(AB / f"data/daily/{par}_{y}.csv"):
            m = r["muni"].lstrip("0")
            if m in wt and r["value"] != "": d[r["date"]][m] = float(r["value"])
    daily[par] = d
g98 = {m: np.percentile([v[m] for k, v in daily["max_wind_speed_3sec"].items() if k < "2016" and m in v], 98) for m in wt}
def build(par, f):
    out = defaultdict(float)
    for day, v in daily[par].items():
        out[4 * int(day[:4]) + (int(day[5:7]) - 1) // 3] += sum(wt[m] * f(x, m) for m, x in v.items()) / sum(wt[m] for m in v)
    return out
S = build("max_wind_speed_3sec", lambda x, m: max(0., x - 24.5)); R = build("max_precip_30m", lambda x, m: max(0., x - 10))
C = build("max_wind_speed_3sec", lambda x, m: 1000 * max(0., x / g98[m] - 1) ** 3)
ref = {qi(r["period"]): r for r in rows(AB / "index.csv")}
cl = {qi(r["period"]): float(r["value"]) for r in rows(H / "claims.csv")}; Q = sorted(cl)
pm = {qi(r["period"]): float(r["premium_m"]) for r in rows(H / "claims.csv") if r["premium_m"]}
print("index rebuilt: largest difference", {n: round(max(abs(z[q] - float(ref[q][n])) for q in Q), 4) for n, z in dict(S=S, R=R, C=C).items()})
sh = {r["when"]: float(r["danish_share"]) for r in rows(H / "shares.csv")}; FAC = sh["after"] / sh["before"]
counted = [q for q in Q if 2016 <= q // 4 <= 2019 or q >= 4 * 2024]; covid = [q for q in Q if 2020 <= q // 4 <= 2023]
mean = lambda v: sum(v) / len(v)

# ---------- our side
def fit(past, cols, y):
    use = list(range(len(cols)))
    while use:
        A = np.column_stack([np.ones(len(past))] + [[cols[j][p] for p in past] for j in use]); b = np.linalg.solve(A.T @ A, A.T @ np.array([y[p] for p in past]))
        if (b[1:] >= 0).all(): return b[0], {j: b[i + 1] for i, j in enumerate(use)}
        use.remove(use[int(b[1:].argmin())])
    return mean([y[p] for p in past]), {}
def scaled(z, f): return {q: z[q] * (f if q >= CUT else 1) for q in Q}
def main(q, names="SR", f=FAC, base=8, plain=False, skip=(), deseason=False, centre=None):
    past = [p for p in Q if p < q]; cols = [scaled(dict(S=S, R=R, C=C)[n], f) for n in names]; learn = [p for p in past if p not in skip]
    if deseason:
        sm = lambda z: {p: z[p] - mean([z[x] for x in learn if x % 4 == p % 4]) for p in learn}
        a, b = fit(learn, [sm(c) for c in cols], sm(cl))
    else: a, b = fit(learn, cols, cl)
    if plain: return max(0, a + sum(w * cols[j][q] for j, w in b.items()))
    near = past[-base:] if centre is None else centre(past, q)
    return max(0, mean([cl[p] for p in near]) + sum(w * (cols[j][q] - mean([cols[j][p] for p in near])) for j, w in b.items()))

# ---------- rivals of the frozen list
NORM = [(r["print_date"], float(r["yearly_m"]), {k: float(r[f"q{k}"]) for k in (1, 2, 3, 4) if r[f"q{k}"]}) for r in rows(H / "normals.csv")]
FIX = [n for n in NORM if n[0] < "2023-04"] + [("2023-04-20", 800., {1: .4, 4: .3}), ("2023-10-13", 800., {1: .4, 2: .1, 3: .2, 4: .3})]   # dates read by the reviewer
def fday(q): n = q + 1; return f"{n // 4}-{3 * (n % 4) + 1:02d}-03"
def frozen(q, norm=NORM):
    past = [p for p in Q if p < q]; v = [cl[p] for p in past]; same = [p for p in past if p % 4 == q % 4]; s = [cl[p] for p in same]; post = [p for p in past if p >= CUT]
    f = dict(last=v[-1], yago=cl[q - 4], avgall=mean(v), same2=mean(s[-2:]), same3=mean(s[-3:]), sameall=mean(s)); f |= {f"avg{k}": mean(v[-k:]) for k in (2, 3, 4, 6, 8)}
    f["avg_post"] = mean([cl[p] for p in post]) if post else f["avgall"]; sp = [p for p in post if p % 4 == q % 4]; f["same_post"] = mean([cl[p] for p in sp]) if sp else f["sameall"]
    top = max(past, key=cl.get); f["sameall_less_dearest"] = mean([cl[p] for p in same if p != top])
    f["season8"] = max(0, f["avg8"] + f["sameall"] - f["avgall"]); f["growth"] = min(10, cl[q - 4] * v[-1] / cl[q - 5]) if q - 5 in cl else f["avg8"]
    n = [x for x in norm if x[0] < fday(q)][-1]; lp = pm[max(p for p in pm if p < q)]; f["normal"] = n[1] / 4 / lp * 100
    k = n[2].get(q % 4 + 1); f["normal_season"] = f["normal"] * (4 * k if k else f["sameall"] / f["avgall"]); f["notice"] = f["avg8"]
    half = {"yago": "last avg3 avg4 avg6 avg8", "sameall": "avg3 avg4 avg6 avg8 avgall yago", "normal": "avg3 avg4 avg6 avg8 yago same3 sameall", "normal_season": "avg3 avg4 avg6 avg8 yago same3 sameall"}
    return f | {f"half_{a}_{b}": (f[a] + f[b]) / 2 for a, bs in half.items() for b in bs.split()}

# ---------- the reviewer's list (review.md, committed before it was scored)
def extra(q):
    past = [p for p in Q if p < q]; v = [cl[p] for p in past]; same = [p for p in past if p % 4 == q % 4]; s = [cl[p] for p in same]; f = frozen(q, FIX); e = {}
    e["1 median same quarter"] = st.median(s); e["2 median last 4"] = st.median(v[-4:]); e["2 median last 8"] = st.median(v[-8:])
    for a in (.2, .3):
        l = v[0]
        for x in v[1:]: l += a * (x - l)
        e[f"3 smoothed {a}"] = l
    e["4 season x last 4"] = f["sameall"] * f["avg4"] / f["avgall"]; e["4 season x last 8"] = f["sameall"] * f["avg8"] / f["avgall"]
    for k in (3, 4): e[f"5 season + last {k}"] = max(0, f["sameall"] + f[f"avg{k}"] - f["avgall"])
    gap = [cl[p] - mean([cl[x] for x in past if x % 4 == p % 4]) for p in past[-4:]]; e["6 season + half recent surprise"] = max(0, f["sameall"] + mean(gap) / 2)
    for k in (3, 4, 6, 8): e[f"7 half less-dearest, half last {k}"] = (f["sameall_less_dearest"] + f[f"avg{k}"]) / 2
    e["8 same quarter trimmed"] = mean(sorted(s)[1:-1]) if len(s) >= 4 else mean(s)
    w = [cl[p] for p in past if (p % 4 in (0, 3)) == (q % 4 in (0, 3))]; e["9 half-year average"] = mean(w); e["9 half-year, last 4"] = mean(w[-4:])
    e["10 same quarter, 4 years"] = mean(s[-4:]); e["10 same quarter, 5 years"] = mean(s[-5:]); e["11 thirds"] = (f["sameall"] + f["avg3"] + f["avgall"]) / 3
    top = max(past, key=cl.get); ns = f["normal"] * f["sameall_less_dearest"] / mean([cl[p] for p in past if p != top]); e["12 company level, season less dearest"] = ns; e["12 half of it, half last 3"] = (ns + f["avg3"]) / 2
    e["13 year ago, capped"] = min(f["yago"], f["sameall"]); e["14 middle of the frozen list"] = st.median(frozen(q).values())
    return e
HIND = lambda q: frozen(q)["normal"] * 4 * {0: .4, 1: .1, 2: .2, 3: .3}[q % 4]

# ---------- scoring
def word(n, w, w8, m, r):
    def one(w): return "worth building" if w / n >= .7 and w8 >= 5 and m < r else "caution" if m <= .9 * r and w / n >= .5 else "skip"
    a = one(w); return "too few" if n < 12 else "caution" if a == "worth building" and one(w - 1) != a else a
def score(own, riv, qs, low=0, tag="", top=5, two=True, quiet=False):
    qs = [q for q in qs if cl[q] >= low]; d = lambda q: cl[q] if low else 1; miss = lambda f: mean([abs(f[q] - cl[q]) / d(q) for q in qs])
    F = {k: {q: riv[q][k] for q in qs} for k in riv[qs[0]]}; M = {k: miss(f) for k, f in F.items()}
    if two: a, b = sorted(M, key=M.get)[:2]; F["two hardest"] = {q: (F[a][q] + F[b][q]) / 2 for q in qs}; M["two hardest"] = miss(F["two hardest"])
    h = min(M, key=M.get); win = [abs(own[q] - cl[q]) < abs(F[h][q] - cl[q]) - 1e-12 for q in qs]; m = miss(own); u = 100 if low else 1; w = word(len(qs), sum(win), sum(win[-8:]), m, M[h])
    if not quiet:
        print(f"{tag}{'% of own, from ' + str(low) if low else 'points'}: n {len(qs)}, won {sum(win)}, last 8 {sum(win[-8:])}, miss {m * u:.2f} against {M[h] * u:.2f} ({h}), {100 * (1 - m / M[h]):+.0f}% smaller -> {w}")
        if top: print("    hardest:", "; ".join(f"{k} {M[k] * u:.2f}" for k in sorted(M, key=M.get)[:top]))
    return w, m, M[h], h
both = lambda own, riv, tag, qs=counted, **k: [score(own, riv, qs, l, tag, **k) for l in (0, 1.)]

if __name__ == "__main__":
    U = [q for q in Q if q >= Q[8]]; own = {q: main(q) for q in U}; A = {q: frozen(q) for q in U}
    print("\n1. REBUILD, frozen list of", len(A[U[0]]), "+ two hardest"); both(own, A, "  "); score(own, A, counted, .5, "  "); score(own, A, covid, 0, "  2020-2023, ")
    print("   share of average level", [f"{100 * x / mean([cl[q] for q in counted]):.0f}%" for x in score(own, A, counted, quiet=True)[1:3]])
    old = {}
    for l in open(H / "out_first.txt", encoding="utf-8"):
        t = l.replace(" x ", " ").split()
        if len(t) > 8 and len(t[0]) == 6 and t[0][4] == "Q": old[qi(t[0])] = [float(x) for x in t[1:7]]
    print("   largest difference from out_first.txt over", len(old), "quarters:", round(max(abs(a - b) for q, r in old.items() for a, b in zip((cl[q], own[q], A[q]["avg8"], A[q]["yago"], A[q]["sameall"], A[q]["normal_season"]), r)), 3), "(rounding is 0.005)")
    print("   grade B:", {n: round(mean([abs(f(q) - cl[q]) for q in counted]), 2) for n, f in {"storm": lambda q: main(q, "S"), "rain": lambda q: main(q, "R"), "plain": lambda q: main(q, plain=True), "cube": lambda q: main(q, "CR"), "no factor": lambda q: main(q, f=1)}.items()})
    print("\n2. COMPANY SPLIT WITH THE DATES ON WHICH IT WAS PRINTED"); A2 = {q: frozen(q, FIX) for q in U}; both(own, A2, "  ")
    print("   normal_season:", *(round(mean([abs(z[q]["normal_season"] - cl[q]) for q in counted]), 3) for z in (A, A2)))
    print("\n3. EXTRA SIMPLE FORECASTS"); E = {q: extra(q) for q in U}; print("  number:", len(E[U[0]])); both(own, E, "  alone, ", two=False, top=8); AE = {q: A2[q] | E[q] for q in U}; both(own, AE, "  all together, ", top=6); score(own, AE, counted, .5, "  all together, ")
    print("   15, for information (split given to all years):", round(mean([abs(HIND(q) - cl[q]) for q in counted]), 2))
    print("\n4. FRAGILITY")
    for l in (0, 1.): r = [score(own, A, [x for x in counted if x != q], l, quiet=True) for q in counted]; print(f"   each quarter out, {'own' if l else 'points'}:", {w: sum(x[0] == w for x in r) for w in {x[0] for x in r}}, "gain from", round(min(1 - x[1] / x[2] for x in r), 2), "to", round(max(1 - x[1] / x[2] for x in r), 2))
    for t, qs in {"2016-2019": [q for q in counted if q < 8080], "2024-2026": [q for q in counted if q >= 8096]}.items(): score(own, A, qs, 0, f"  {t}, ", top=0)
    for h in ("sameall", "avg8", "half_sameall_avg3"): print(f"   against {h} alone:", *(score(own, {q: {h: A[q][h]} for q in U}, counted, l, two=False, quiet=True) for l in (0, 1.)))
    print("\n5. OUR SIDE, HINDSIGHT ONLY (cannot lift the verdict)")
    same = lambda past, q: [p for p in past if p % 4 == q % 4]; less = lambda past, q: [p for p in same(past, q) if p != max(past, key=cl.get)]
    V = {"a season base": lambda q: main(q, centre=same), "b season base less dearest": lambda q: main(q, centre=less), "c half ours, half season+last 3": lambda q: (own[q] + A[q]["half_sameall_avg3"]) / 2,
         "d slopes without 2020-23": lambda q: main(q, skip=covid), "d slopes without Jul-Sep 2023": lambda q: main(q, skip=[8094]), "e factor 1": lambda q: main(q, f=1), "e factor 0.6": lambda q: main(q, f=.6), "e factor 0.9": lambda q: main(q, f=.9),
         "f last 4": lambda q: main(q, base=4), "g slopes on deseasoned": lambda q: main(q, deseason=True), "g + season base": lambda q: main(q, deseason=True, centre=same), "plain fit (grade B)": lambda q: main(q, plain=True)}
    for n, f in V.items():
        o = {q: f(q) for q in counted}; r = [score(o, A, counted, l, quiet=True) for l in (0, 1.)]; w = [sum(abs(o[q] - cl[q]) < abs(A[q]["half_sameall_avg3"] - cl[q]) for q in counted if cl[q] >= l) for l in (0, 1.)]
        print(f"   {n}: points {r[0][1]:.2f} against {r[0][2]:.2f} {r[0][0]}; own {100 * r[1][1]:.0f}% against {100 * r[1][2]:.0f}% {r[1][0]}; wins against half season, half last 3: {w[0]} of 27, {w[1]} of 20")
    print("\n6. STATEMENTS IN results.md")
    SF = scaled(S, FAC); o = sorted(counted, key=SF.get); ab = lambda f, qs: mean([abs(f(q) - cl[q]) for q in qs]); riv = lambda q: A[q]["half_sameall_avg3"]
    for n, qs in (("least", o[:9]), ("middle", o[9:18]), ("most", o[18:])): print(f"   9 quarters with {n} storm: ours {ab(own.get, qs):.2f}, half season half last 3 {ab(riv, qs):.2f}, won {sum(abs(own[q] - cl[q]) < abs(riv(q) - cl[q]) - 1e-12 for q in qs)}")
    sm = lambda z: [z[p] - mean([z[x] for x in Q if x % 4 == p % 4]) for p in Q]
    for n, z in (("storm", SF), ("rain", scaled(R, FAC))): print(f"   {n}: correlation {np.corrcoef([z[q] for q in Q], [cl[q] for q in Q])[0, 1]:.2f}, without the season {np.corrcoef(sm(z), sm(cl))[0, 1]:.2f}; 2014-2019 {np.corrcoef([z[q] for q in Q if q < 8080], [cl[q] for q in Q if q < 8080])[0, 1]:.2f}, from 2024 {np.corrcoef([z[q] for q in Q if q >= 8096], [cl[q] for q in Q if q >= 8096])[0, 1]:.2f}")
    keep = cl[8098]; cl[8098] = round((178 - 59) / 9786 * 100, 1)        # July to September 2024 without the 59m that belongs to earlier quarters
    o2 = {q: main(q) for q in U}; A3 = {q: frozen(q, FIX) for q in U}; print("   July to September 2024 without 59m from earlier quarters (hindsight):"); both(o2, A3, "     ", top=0); cl[8098] = keep

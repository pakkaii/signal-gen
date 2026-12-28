"""Scores the frozen forecast of Meridian's half-yearly group EBITDAF. Nothing is fitted.
Reads ebitdaf.csv, guidance.csv, data/costs.csv (own table, local), the finished margin study's code and files
(read only) and the published power price saved by the Contact study."""
import csv, datetime as dt, importlib.util, os, pathlib, random, statistics as st, sys
sys.dont_write_bytecode = True
H = pathlib.Path(__file__).resolve().parent; MS = H.parent / "c_meridian"
IN = pathlib.Path(os.environ.get("INPUTS", H))          # another folder only for the dry run on invented figures
os.chdir(MS); sp = importlib.util.spec_from_file_location("margin_score", MS / "score.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); os.chdir(H)
rd = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
day = dt.date.fromisoformat; back = m.back
E, REP = {}, {}
for r in rd(IN / "ebitdaf.csv"): E[r["period"]] = float(r["ebitdaf_nzd_m"]); REP[r["period"]] = day(r["printed"])
MARG = {p: min(v) for d in (m.comp, m.first) for p, v in d.items()}      # first print wins, comparative where there is none
C = {(r["report"], int(r["span"])): float(r["this_year"]) - float(r["last_year"]) for r in rd(IN / "data/costs.csv")}
CD = {(r["report"], int(r["span"])): day(r["printed"]) for r in rd(IN / "data/costs.csv")}
GUI = [r for r in rd(IN / "guidance.csv") if r["rival_ebitdaf_nzd_m"]]
PR = {}
for l in [l for f in (H.parent / "c_contact_energy/data/emi/price.csv", H / "data/price_2013_14.csv") for l in open(f, encoding="utf-8-sig")]:
    c = l.strip().split(",")
    if len(c) == 5 and c[0][:2].isdigit() and c[2] == "NZ": PR[(int(c[0][6:]), int(c[0][3:5]))] = float(c[4])
def price(p):
    y = int(p[:4]); k = [(y - 1, i) for i in range(7, 13)] if p.endswith("H1") else [(y, i) for i in range(1, 7)]
    return sum(PR[x] for x in k) / 6 if all(x in PR for x in k) else None
def cost_change(p, fd):
    yy = int(p[2:4])
    if p.endswith("H1"): k = (f"{yy-1:02d}12", 6); return C[k] if k in C and CD[k] < fd else None
    a, b = (f"{yy:02d}06", 12), (f"{yy-1:02d}12", 6)
    return C[a] - C[b] if a in C and b in C and CD[a] < fd and CD[b] < fd else None

AV = (2, 3, 4, 6, 8)
def forecasts(p):
    os.chdir(MS); f = m.forecasts(p); os.chdir(H)
    if not f or "MAIN" not in f: return None
    fd = f["_"][0]; e = lambda x: E[x] if x in E and REP[x] < fd else None
    g = lambda x: MARG[x][1] - E[x] if x in MARG and e(x) is not None and MARG[x][0] < fd else None
    ya, la = back(p, 2), back(p, 1)
    if g(ya) is None or g(la) is None: return None
    M, S, G = f["MAIN"], f["S3"], g(ya); c = cost_change(p, fd); C0 = c or 0.0
    o = {"MAIN": M - G - C0, "S1": M - G, "S2": S - G - C0, "S3": M - (g(la) + g(back(p, 2))) / 2,
         "B_no_cost_plain_sum": S - G, "B_last_gap": M - g(la), "B_ratio_ya": M * e(ya) / MARG[ya][1], "B_ratio_last": M * e(la) / MARG[la][1], "B_margin_alone": M}
    os.chdir(MS); z = m.half(ya, fd, f["_"][2] != "full"); os.chdir(H)
    if z: o["B_change_in_sum"] = e(ya) + S - z["S"]
    A = {"last_half": e(la), "year_ago": e(ya)}; L = [e(back(p, i)) for i in range(1, 10)]
    for n in AV:
        if None not in L[:n]: A[f"avg{n}"] = sum(L[:n]) / n
    if L[3] is not None: A["season2"] = (L[1] + L[3]) / 2
    if L[3] is not None and L[5] is not None: A["season3"] = (L[1] + L[3] + L[5]) / 3
    if L[2] is not None:
        q = L[0] / L[2]; A["ya_growth"] = L[1] * q; A["ya_half_growth"] = L[1] * (1 + (q - 1) / 2)
        if "season2" in A: A["season2_growth"] = A["season2"] * q
        if None not in (L[3], L[4]): A["last_season"] = L[0] * (L[1] / L[2] + L[3] / L[4]) / 2
    for a, bs in (("year_ago", ["last_half"] + [f"avg{n}" for n in AV]), ("last_half", ["avg3", "avg4", "avg6", "avg8", "season2"])):
        for b in bs:
            if b in A: A[f"half_{a}_half_{b}"] = (A[a] + A[b]) / 2
    if price(p) and price(ya) and price(la):
        A["ya_price"] = L[1] * price(p) / price(ya); A["last_price"] = L[0] * price(p) / price(la)
        A["ya_half_price"] = (A["ya_price"] + L[1]) / 2; A["last_half_price"] = (A["last_price"] + L[0]) / 2
        if "avg4" in A: A["half_ya_price_half_avg4"] = (A["ya_price"] + A["avg4"]) / 2
    A["ya_cost"] = L[1] - C0; A["last_cost"] = L[0] - C0
    gg = [r for r in GUI if r["period"] == p and day(r["printed"]) < fd]; v = float(max(gg, key=lambda r: r["printed"])["rival_ebitdaf_nzd_m"]) if gg else None
    for k in list(A): A[k + "+g"] = v if v is not None else A[k]; A[k + "+hg"] = (v + A[k]) / 2 if v is not None else A[k]
    o.update({"r_" + k: x for k, x in A.items()}); o["guidance"] = v; o["_"] = (fd, f["_"][1], c, M, G); return o

MAIN14 = ["2015H2", "2016H1", "2016H2", "2017H1", "2017H2", "2018H1", "2018H2", "2019H1", "2019H2", "2020H1", "2024H2", "2025H2", "2026H1", "2026H2"]
F = {p: forecasts(p) for p in sorted(E) if p in m.rep}; F = {p: f for p, f in F.items() if f}
OURS = ["MAIN", "S1", "S2", "S3"]; B = ["S1", "S2", "S3", "B_no_cost_plain_sum", "B_last_gap", "B_ratio_ya", "B_ratio_last", "B_change_in_sum", "B_margin_alone"]
ab = lambda p, n: abs(F[p][n] - E[p]) if F[p].get(n) is not None else None
def av(ps, n, way):
    v = [ab(p, n) for p in ps]
    if not v or None in v: return None
    return 100 * (sum(x / E[p] for x, p in zip(v, ps)) / len(ps) if way == "a" else sum(v) / sum(E[p] for p in ps))
def rivals(ps, way): return sorted((av(ps, n, way), n) for n in {k for p in ps for k in F[p] if k.startswith("r_")} if av(ps, n, way) is not None)
won = lambda ps, n, us="MAIN": sum(ab(p, us) < ab(p, n) for p in ps)
def word(n, w, l8, a, r):
    if n < 12: return "too few"
    if w >= .7 * n and l8 >= 5 and a < r: return "worth building"
    return "build with caution" if a <= .9 * r and w >= .5 * n else "skip"
def judge(ps, us="MAIN", hard=None, flip=0):
    out = []
    for way in "ab":
        h = hard or rivals(ps, way)[0][1]; w = won(ps, h, us) - flip; l8 = won(ps[-8:], h, us) - flip
        out.append((word(len(ps), w, l8, av(ps, us, way), av(ps, h, way)), way, h, w, l8, av(ps, us, way), av(ps, h, way)))
    return out
RANK = ["skip", "build with caution", "worth building"]
low = lambda j: min((x[0] for x in j), key=lambda s: RANK.index(s) if s in RANK else -1)
def show(name, ps, us="MAIN", hard=None):
    ps = [p for p in ps if p in F]
    if not ps: return
    j = judge(ps, us, hard); print(f"\n== {name}: {len(ps)} halves  -> {low(j)}")
    for x in j: print(f"   miss as share of {'the half   ' if x[1] == 'a' else 'the average'}: ours {x[5]:5.2f}%  hardest {x[6]:5.2f}% ({x[2]})  won {x[3]} of {len(ps)}, last {min(8, len(ps))}: {x[4]}  {x[0]}")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ps = [p for p in MAIN14 if p in F]; print("counted:", len(ps), "missing:", [p for p in MAIN14 if p not in F])
    ha, hb = rivals(ps, "a")[0][1], rivals(ps, "b")[0][1]
    print("half    reported forecast  miss%   hardest-a miss%  hardest-b miss%  cost line    forecast date results    days")
    for p, f in F.items():
        print(p, f"{E[p]:8.1f} {f['MAIN']:8.1f} {100*(f['MAIN']/E[p]-1):+6.1f}  " + "  ".join(f"{100*(f[n]/E[p]-1):+9.1f}      " if f.get(n) is not None else " " * 17 for n in (ha, hb)) + f"{'no' if f['_'][2] is None else 'yes':>8}    {f['_'][0]}  {REP[p]}  {(REP[p]-f['_'][0]).days}" + ("" if p in ps else "   not counted"))
    show("MAIN SET (the finished test's 14)", ps); all15 = sorted(set(ps) | {"2025H1"}); sc = [p for p in all15 if p != "2015H2"]
    show("all 15, with July to December 2024", all15); show("the scout's 14", sc)
    final = min((low(judge(x)) for x in (ps, all15, sc)), key=lambda s: RANK.index(s) if s in RANK else -1); fl = low(judge(ps, flip=1))
    print("\nLOWEST OF THE THREE:", final, " with one win flipped:", fl, " => RECORDED:", "build with caution" if final == "worth building" and fl != "worth building" else final)
    for t, x in (("last 8", ps[-8:]), ("2015 to 2019", [p for p in ps if p < "2020H2"]), ("2024 on", [p for p in ps if p > "2023"]), ("without halves seen (2026H1, 2026H2)", [p for p in ps if p < "2026"]), ("2020 to 2023, not counted", [p for p in F if "2020H1" < p < "2024H2"]), ("everything", list(F)), ("H1 only", [p for p in ps if p.endswith("H1")]), ("H2 only", [p for p in ps if p.endswith("H2")])): show(t, x, hard=ha)
    print("\nside versions against the main set's rivals:"); [show(v, ps, v) for v in OURS[1:]]
    print("\nGrade A rivals, main set: name, miss a, miss b, MAIN won, last 8")
    for a, n in rivals(ps, "a"):
        if "+hg" in n or "+g" in n: 
            if a > rivals(ps, "a")[0][0] * 1.15: continue
        print(f"  {n:44s} {a:6.2f} {av(ps, n, 'b'):6.2f}  {won(ps, n):2d}  {won(ps[-8:], n)}")
    print("\nGrade B, main set:")
    for n in B:
        if av(ps, n, "a") is not None: j = judge(ps, hard=n); print(f"  {n:24s} {av(ps, n, 'a'):6.2f} {av(ps, n, 'b'):6.2f}  MAIN {av(ps, 'MAIN', 'a'):.2f} {av(ps, 'MAIN', 'b'):.2f}  won {won(ps, n)}, last 8 {won(ps[-8:], n)}  {low(j)}")
    print("\nleave one out, hardest picked again:")
    for x in ps:
        q = [p for p in ps if p != x]; j = judge(q); print("  without", x, low(j), "|", "; ".join(f"{y[2]} {y[5]:.2f} v {y[6]:.2f}, {y[3]} of {len(q)}, last 8 {y[4]}" for y in j))
    random.seed(1)
    for s in (.01, .02):
        w = [sum(abs(F[p]["MAIN"] * (1 + random.gauss(0, s)) - E[p]) < ab(p, ha) for p in ps) for _ in range(5000)]; print(f"with {s:.0%} random error: middle wins {st.median(w)}, share of trials with 70% won {sum(x >= .7 * len(ps) for x in w) / len(w):.2f}")

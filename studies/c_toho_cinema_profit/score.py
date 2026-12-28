"""score.py: scores the frozen forecasts of Toho's quarterly cinema operating profit (frozen_choices.json).
Reads takings, revenue and revenue outlook from ../c_toho_cinema_revenue (its own reader, unchanged) and
data/profit.csv (fy_end_feb, quarter, cinema_cum, group_cum, film_cum) and data/guide.csv (release_date, fy_end_feb, group_half, group_year, film_year).
--fake replaces every profit by made-up numbers, to test the code. Prints no amount in yen."""
import csv, datetime as dt, importlib.util, pathlib, random, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rev", H.parent / "c_toho_cinema_revenue" / "score.py")
fake = "--fake" in sys.argv; sys.argv = [a for a in sys.argv if a != "--fake"]
rev = importlib.util.module_from_spec(spec); spec.loader.exec_module(rev)
R, REL, TK, tak, months, name, day = rev.R, rev.REL, rev.TK, rev.tak, rev.months, rev.name, rev.day
K, DRIFT = 0.40, 0.02
mean = lambda *a: sum(a) / len(a)
num = lambda s: float(s) if s not in ("", None) else None
CUM, GUIDE = {}, []
if fake:
    random.seed(5)
    for y in range(2010, 2028):
        c = g = f = 0
        for q in range(4 if y < 2027 else 2):
            c += random.uniform(5, 30); g += random.uniform(50, 90); f += random.uniform(30, 50); CUM[4 * y + q] = (c, g, f)
    GUIDE = [(REL[i], i // 4 + (i % 4 == 3), 130, 260, 170 if i // 4 + (i % 4 == 3) >= 2027 else None) for i in REL if REL[i]]
else:
    for r in csv.DictReader(open(H / "data/profit.csv", encoding="utf-8")):
        CUM[4 * int(r["fy_end_feb"]) + int(r["quarter"]) - 1] = (num(r["cinema_cum"]), num(r["group_cum"]), num(r["film_cum"]))
    GUIDE = [(day(r["release_date"]), int(r["fy_end_feb"]), num(r["group_half"]), num(r["group_year"]), num(r["film_year"])) for r in csv.DictReader(open(H / "data/guide.csv", encoding="utf-8"))]
GUIDE.sort(key=lambda g: g[0])
def quarter(i, k):
    a = CUM.get(i); b = CUM.get(i - 1)
    if a is None or a[k] is None: return None
    if i % 4 == 0: return a[k]
    return a[k] - b[k] if b and b[k] is not None else None
P, G, FS = ({i: quarter(i, k) for i in CUM if quarter(i, k) is not None} for k in range(3))
def step(i, r):                      # last year's profit + fixed share of the change in revenue - drift of the fixed costs
    y = i - 4; return P[y] + K * (r - R[y]) - DRIFT * max(0, K * R[y] - P[y])
REVS = ["LY", "YG", "YGh", "Y2", "A4S", "LS2", "O1", "O3", "O4", "O6", "O4LY", "OS2", "OS3", "Y+p", "Y2+p", "A4S+p", "O1+p", "SC"]
def rivals(i, cut):
    f, y, fy, q = {}, i - 4, i // 4, i % 4
    def put(n, fn):
        try: f[n] = fn()
        except (KeyError, TypeError, ZeroDivisionError, IndexError): f[n] = None
    pos = lambda x: x if x > 0 else 1 / 0
    p = lambda j: P[j]
    put("Y", lambda: p(y)); put("L", lambda: p(i - 1)); put("LY", lambda: mean(p(i - 1), p(y)))
    put("YG", lambda: p(y) * pos(p(i - 1)) / pos(p(i - 5))); put("YGh", lambda: p(y) * (1 + pos(p(i - 1)) / pos(p(i - 5))) / 2)
    put("YGa", lambda: p(y) + p(i - 1) - p(i - 5)); put("YGah", lambda: p(y) + (p(i - 1) - p(i - 5)) / 2)
    for n in (3, 4, 6, 8): put(f"A{n}", lambda: mean(*[p(i - j) for j in range(1, n + 1)]))
    put("Y2", lambda: mean(p(i - 4), p(i - 8))); put("Y3", lambda: mean(p(i - 4), p(i - 8), p(i - 12)))
    ym = lambda j: mean(*[p(4 * (fy - j) + a) for a in range(4)])
    put("A4S", lambda: f["A4"] * mean(*[p(i - 4 * j) / pos(ym(j)) for j in (1, 2)])); put("A4Sa", lambda: f["A4"] + mean(*[p(i - 4 * j) - ym(j) for j in (1, 2)]))
    put("YT", lambda: p(y) + f["A4"] - mean(*[p(i - j) for j in range(5, 9)])); put("YTh", lambda: mean(f["YT"], p(y)))
    for n in (3, 4, 6, 8): put(f"Y&A{n}", lambda: mean(f["Y"], f[f"A{n}"]))
    put("Y2&A4", lambda: mean(f["Y2"], f["A4"])); put("Yd", lambda: step(i, R[y]))
    # company outlook of operating profit: whole group; film segment from April 2026
    gd = [g for g in GUIDE if g[1] == fy and g[0] <= cut]
    gy = lambda: [g[3] for g in gd if g[3]][-1]; gh = lambda: [g[2] for g in gd if g[2]][-1]; fp = lambda: [g[4] for g in gd if g[4]][-1]
    full = lambda S: sum(S[4 * fy - 4 + a] for a in range(4)); done = lambda S: sum(S[j] for j in range(4 * fy, i)); left = lambda S: sum(S[j - 4] for j in range(i, 4 * fy + 4))
    put("G1", lambda: p(y) * gy() / full(G)); put("G2", lambda: p(y) * pos(gy() - done(G)) / pos(left(G)))
    def half():
        if q == 0: return p(y) * gh() / (G[y] + G[y + 1])
        if q == 1: return p(y) * pos(gh() - G[i - 1]) / G[y]
        return 1 / 0
    put("GH", half); f["GH"] = f["G2"] if f["GH"] is None else f["GH"]
    put("GS3", lambda: gy() * mean(*[p(i - 4 * j) / sum(G[4 * (fy - j) + a] for a in range(4)) for j in (1, 2, 3)]))
    put("F1", lambda: p(y) * fp() / full(FS)); put("F2", lambda: p(y) * pos(fp() - done(FS)) / pos(left(FS)))
    for a, b in (("F1", "G1"), ("F2", "G2")): f[a] = f[b] if f[a] is None else f[a]
    # revenue forecasts that use no takings, turned into profit in both ways
    rf, _ = rev.rivals(i, cut, R, 0)
    lo = sorted(o for o in rev.O if o[1] == fy and o[0] <= cut and o[3] is not None)
    for n in (2, 3):
        try: rf[f"OS{n}"] = lo[-1][3] * mean(*[R[i - 4 * j] / sum(R[4 * (fy - j) + a] for a in range(4)) for j in range(1, n + 1)])
        except (KeyError, IndexError): rf[f"OS{n}"] = R[y]
    for n in REVS:
        put(n + "*m", lambda: rf[n] * p(y) / R[y]); put(n + "*k", lambda: step(i, rf[n]))
    put("O1&k0", lambda: p(y) + K * (rf["O1"] - R[y])); put("OS3&k0", lambda: p(y) + K * (rf["OS3"] - R[y]))
    for a in ("G1", "G2", "GS3", "O1*k", "OS3*k", "O4*k"):
        for b in ("A3", "A4", "A6", "A8", "Y", "LY", "Y2"): put(f"{a}&{b}", lambda: mean(f[a], f[b]))
    gaps = [n for n in f if f[n] is None]
    for n in gaps: f[n] = f["Y"]
    return f, gaps
def touch(i): return any("2020-01" <= m <= "2021-12" for m in months(i))
def ours(i, cut):
    f, y = {}, i - 4
    r = rev.ours(i, cut); py = P[y]
    f["M"] = step(i, r["M"])
    f["S1"] = step(i, r["S1"])
    f["S2"] = P[i - 1] + K * (r["S1"] - R[i - 1])
    prs = [(R[j] - R[j - 4], P[j] - P[j - 4]) for j in range(i - 1, 0, -1) if j in P and j - 4 in P and j in R and j - 4 in R and not touch(j) and not touch(j - 4)][:12]
    if len(prs) >= 6:
        mx, my = mean(*[a for a, _ in prs]), mean(*[b for _, b in prs]); s = sum((a - mx) * (b - my) for a, b in prs) / sum((a - mx) ** 2 for a, _ in prs)
        f["S3"] = py + my + s * (r["M"] - R[y] - mx); f["_share"] = s
    else: f["S3"], f["_share"] = f["M"], None
    f["B1"] = py + K * (r["M"] - R[y])
    f["B2"] = r["M"] * py / R[y]
    try: f["B3"] = r["M"] * sum(P[i - j] for j in range(1, 5)) / sum(R[i - j] for j in range(1, 5))
    except KeyError: f["B3"] = f["B2"]
    f["B4"] = step(i, r["B1"]); f["B5"] = step(i, r["B5"])
    f["k30"] = py + .3 * (r["M"] - R[y]) - DRIFT * max(0, .3 * R[y] - py); f["k50"] = py + .5 * (r["M"] - R[y]) - DRIFT * max(0, .5 * R[y] - py)
    f["REAL"] = step(i, R[i])        # not a forecast: our profit step fed with the revenue as reported
    return f
def main():
    rows, gaps, no = [], {}, []
    for i in sorted(R):
        if REL.get(i) is None or any(j not in P or j not in R for j in (i, i - 1, i - 4)): no.append(name(i)); continue
        cut = REL[i] - dt.timedelta(days=5)
        if tak(TK, i, cut) is None: no.append(name(i)); continue
        f, g = rivals(i, cut); f.update(ours(i, cut))
        ins = ["2020-01" <= m <= "2023-12" for m in months(i)]
        kind = "counted" if not any(ins) else "straddle" if not all(ins) else "2020-23"
        if kind == "counted":
            for n in g: gaps[n] = gaps.get(n, 0) + 1
        rows.append(dict(i=i, name=name(i), kind=kind, act=P[i], f=f, lead=(REL[i] - max(rev.get(TK, m, cut)[0] for m in months(i))).days, rel=REL[i]))
    OUR = ["M", "S1", "S2", "S3", "B1", "B2", "B3", "B4", "B5", "k30", "k50", "REAL"]; RIV = [n for n in rows[0]["f"] if n not in OUR + ["_share"]]
    C = [r for r in rows if r["kind"] == "counted"]; avgq = st.mean(r["act"] for r in C)
    d = lambda r, n: abs(r["f"][n] - r["act"]); defined = lambda r: r["act"] >= .2 * avgq
    A = lambda S, n: 100 * st.mean(d(r, n) for r in S) / avgq                       # main measure: share of the average counted quarter
    O = lambda S, n: 100 * st.mean(d(r, n) / r["act"] for r in S if defined(r))     # second measure: share of the quarter itself
    grade = lambda n, w, l, a, h: "too few" if n < 12 else "worth building" if w / n >= .7 and l >= 5 and a < h else "build with caution" if a <= .9 * h and w / n >= .5 else "skip"
    print("quarters scored", len(rows), "| counted", len(C), "| no forecast possible", no); print("counted quarters where a rival fell back to the year-ago quarter:", gaps)
    print("quarters whose profit is under a fifth of the average quarter (second measure left undefined):", [r["name"] for r in C if not defined(r)], "| losses:", [r["name"] for r in rows if r["act"] <= 0])
    print("lead in days: min", min(r["lead"] for r in C), "middle", st.median(r["lead"] for r in C), "max", max(r["lead"] for r in C)); print("simple forecasts without the notices:", len(RIV))
    wins = lambda S, h, a="M": sum(d(r, a) < d(r, h) for r in S)
    PERIODS = [("COUNTED", C), ("last 8 counted", C[-8:]), ("2012-19", [r for r in C if r["rel"].year < 2021]), ("2024-26", [r for r in C if r["rel"].year > 2021]), ("without Mar 2024-Feb 2025 (Rakutenchi)", [r for r in C if not "2024-03" <= r["name"][:7] <= "2024-12"]),
               ("own and year-ago months outside 2020-23", [r for r in C if not "2024-03" <= r["name"][:7] <= "2024-12"]), ("counted + straddling", [r for r in rows if r["kind"] != "2020-23"]), ("all quarters", rows)]
    mv = sorted(C, key=lambda r: -abs(r["act"] - P[r["i"] - 4])); PERIODS += [("biggest third of moves on the year", mv[:len(C) // 3]), ("the other two thirds", mv[len(C) // 3:])]
    for tag, X in (("SHARE OF THE AVERAGE QUARTER (main)", A), ("SHARE OF THE QUARTER ITSELF", O)):
        T = [r for r in C if defined(r)] if X is O else C; h = min(RIV, key=lambda n: X(T, n))
        w, l = wins(T, h), wins(T[-8:], h)
        print(f"\n=== {tag}: hardest simple forecast {h}"); print("GRADE A:", grade(len(T), w, l, X(T, "M"), X(T, h)), "| one win flipped:", grade(len(T), w - 1, l - 1, X(T, "M"), X(T, h)))
        for t, S in PERIODS:
            if X is O: S = [r for r in S if defined(r)]
            print(f"{t:44s} n {len(S):3d}  wins {wins(S, h):3d} ({100 * wins(S, h) / len(S):3.0f}%)  our miss {X(S, 'M'):6.1f}  rival {X(S, h):6.1f}")
        bad = {}
        for x in T:
            S = [r for r in T if r is not x]; hh = min(RIV, key=lambda n: X(S, n)); g = grade(len(S), wins(S, hh), wins(S[-8:], hh), X(S, "M"), X(S, hh)); bad.setdefault(g, []).append(x["name"][:7])
        print("leaving out one quarter in turn (rival chosen again):", {g: len(v) if len(v) > 5 else v for g, v in bad.items()})
        each = {}
        for n in RIV: each.setdefault(grade(len(T), wins(T, n), wins(T[-8:], n), X(T, "M"), X(T, n)), []).append(n)
        print("grade against each simple forecast alone:", {g: len(v) if len(v) > 12 else v for g, v in each.items()})
        B = ["B1", "B2", "B3", "B4", "B5"]; hb = min(B, key=lambda n: X(T, n)); print("GRADE B: hardest shorter form", hb, f"{X(T, hb):.1f}, M {X(T, 'M'):.1f}, M wins {wins(T, hb)} of {len(T)}, last 8 {wins(T[-8:], hb)}:", grade(len(T), wins(T, hb), wins(T[-8:], hb), X(T, "M"), X(T, hb)))
        a, b = [r for r in T if r["rel"].year < 2021], [r for r in T if r["rel"].year > 2021]
        print("\nversion      counted  last 8  2012-19  2024-26   wins counted / last 8  (ours: against the hardest; simple: ours M against it)")
        top = sorted(RIV, key=lambda n: X(T, n)); top = top[:25] + [n for n in ("Y", "L", "LY", "YG", "A3", "A4", "A6", "A8", "Y2", "Y3", "G1", "G2", "GH", "F1", "F2", "O1*m", "O1*k") if n not in top[:25]]
        for n in OUR + top:
            s = (lambda S: wins(S, h, n)) if n in OUR else (lambda S: wins(S, n))
            print(f"{n:11s} {X(T, n):8.1f} {X(T[-8:], n):7.1f} {X(a, n):8.1f} {X(b, n):8.1f}   {s(T):3d} / {s(T[-8:])}{'   ours' if n in OUR else ''}")
    s = [100 * (r["f"]["M"] - r["act"]) / avgq for r in C]
    print("\nsigned miss of M, share of the average quarter: average %+.1f; last 8:" % st.mean(s), " ".join(f"{x:+.0f}" for x in s[-8:]), "| within 5:", sum(abs(x) <= 5 for x in s), "within 10:", sum(abs(x) <= 10 for x in s), "within 20:", sum(abs(x) <= 20 for x in s), "worst %.0f" % max(map(abs, s)))
    up = lambda n: sum((r["f"][n] > P[r["i"] - 4]) == (r["act"] > P[r["i"] - 4]) for r in C); print("direction on the year called right:", up("M"), "of", len(C))
    sh = [r["f"]["_share"] for r in C if r["f"]["_share"] is not None]; print("learnt share of extra revenue reaching profit (S3): quarters", len(sh), "min %.2f middle %.2f max %.2f latest %.2f" % (min(sh), st.median(sh), max(sh), sh[-1]))
    h = min(RIV, key=lambda n: A(C, n)); print(f"\nquarter            kind       lead  miss M  miss {h}  (share of the average quarter)")
    for r in rows: print(f"{r['name']}  {r['kind']:9s} {r['lead']:4d}  {100 * (r['f']['M'] - r['act']) / avgq:+7.0f} {100 * (r['f'][h] - r['act']) / avgq:+7.0f}   {'W' if d(r, 'M') < d(r, h) else '-'}")
if __name__ == "__main__": main()

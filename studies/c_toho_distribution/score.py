"""score.py: scores the frozen forecasts (frozen_choices.json). Prints misses in percent only, never an amount.
Reads data/figures.csv, data/takings.csv, data/cinemas.csv, data/outlook.csv. --fake DIR: inputs from another folder (test of the code with made-up numbers)."""
import csv, datetime as dt, pathlib, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
D_ = pathlib.Path(sys.argv[sys.argv.index("--fake") + 1]) if "--fake" in sys.argv else H / "data"
rd = lambda f: list(csv.DictReader(open(D_ / f, encoding="utf-8")))
day = dt.date.fromisoformat; mean = lambda a: sum(a) / len(a)
def months(i):                                   # i = 4 * fiscal year (ends February) + quarter - 1
    y, q = divmod(i, 4); m0 = (y - 1) * 12 + 2 + 3 * q
    return [f"{(m0 + k) // 12}-{(m0 + k) % 12 + 1:02d}" for k in range(3)]
name = lambda i: f"{months(i)[0]}..{months(i)[2]}"
tax = lambda m: 1.05 if m < "2014-04" else 1.08 if m < "2019-10" else 1.10
price = lambda i: mean([(1800 if m < "2019-06" else 1900 if m < "2023-06" else 2000 if m < "2026-07" else 2100) / tax(m) for m in months(i)])
I0 = 4 * 2026                                    # March-May 2025, first quarter on the new basis
REL, CW, CD, CP = {}, {}, {}, {}                 # release dates; running totals of W, D; last year's W on the new basis
for r in rd("figures.csv"):                      # fy_end_feb, quarter, release_date, dist_cum, cine_cum, dist_prev_cum
    i = 4 * int(r["fy_end_feb"]) + int(r["quarter"]) - 1
    REL[i] = day(r["release_date"])
    for C, k in ((CW, "dist_cum"), (CD, "cine_cum"), (CP, "dist_prev_cum")):
        if r[k]: C[i] = float(r[k])
def quarters(C): return {i: C[i] - (C[i - 1] if i % 4 else 0) for i in C if i % 4 == 0 or i - 1 in C}
W0, D0, NEW = quarters(CW), quarters(CD), {i - 4: v for i, v in quarters({k: v for k, v in CP.items() if I0 <= k < I0 + 4}).items()}
def seen(i):
    """W as it can be compared when quarter i is forecast (regrouped where that was in print)"""
    if i < I0: return W0
    n = min(i - I0, 4); known = [j for j in range(I0 - 4, I0 - 4 + n) if j in NEW]
    k = sum(NEW[j] - D0[j] for j in known) / sum(W0[j] - D0[j] for j in known) if known else 1
    kw = sum(NEW[j] for j in known) / sum(W0[j] for j in known) if known else 1
    return {j: v if j >= I0 else NEW[j] if j in known else D0[j] + k * (v - D0[j]) if j in D0 else kw * v for j, v in W0.items()}
def table(f):
    T = {}
    for r in rd(f): T.setdefault(r["month"], []).append((day(r["notice_date"]), float(r["value_myen"]), float(r["printed_growth_pct"] or "nan")))
    return T
TK, CN = table("takings.csv"), table("cinemas.csv")
def get(T, m, cut):
    v = [x for x in sorted(T.get(m, [])) if x[0] <= cut]; return v[-1] if v else None
def tak(i, cut, net=True, n=3):
    x = [get(TK, m, cut) for m in months(i)[:n]]
    return None if None in x else sum(a[1] / (tax(m) if net else 1) for a, m in zip(x, months(i)))
O = sorted((day(r["release_date"]), int(r["fy_end_feb"]), float(r["dist"]) if r["dist"] else None, float(r["total"]) if r["total"] else None) for r in rd("outlook.csv"))
def some(R, js):                                 # average over the quarters that are printed
    v = [R[j] for j in js if j in R]
    if not v: raise KeyError
    return mean(v)
def rivals(i, cut, R, W):
    f = {}; g = lambda j: R[j]; y = i - 4; fy = i // 4; q = i % 4
    def put(n, fn):
        try: f[n] = fn()
        except (KeyError, TypeError, ZeroDivisionError, IndexError, st.StatisticsError): f[n] = None
    put("L", lambda: g(i - 1)); put("Y", lambda: g(y)); put("LY", lambda: (g(i - 1) + g(y)) / 2)
    put("YG", lambda: g(y) * g(i - 1) / g(i - 5)); put("YGh", lambda: g(y) * (1 + (g(i - 1) / g(i - 5) - 1) / 2))
    put("YT", lambda: g(y) * sum(g(i - j) for j in range(1, 5)) / sum(g(i - j) for j in range(5, 9)))
    for n in (3, 4, 6, 8): put(f"A{n}", lambda: some(R, range(i - n, i)))
    for n in (2, 3): put(f"Y{n}", lambda: some(R, [i - 4 * j for j in range(1, n + 1)]))
    for n in (2, 3): put(f"LS{n}", lambda: g(i - 1) * mean([g(i - 4 * j) / g(i - 4 * j - 1) for j in range(1, n + 1)]))
    def year(F): return sum(g(j) for j in range(4 * F, 4 * F + 4))
    def share(n, F=None): return mean([g(4 * (fy - j) + q) / year(fy - j) for j in range(1, n + 1)])
    put("A4S2", lambda: f["A4"] * 4 * share(2)); put("A4S3", lambda: f["A4"] * 4 * share(3)); put("A8S2", lambda: f["A8"] * 4 * share(2))
    pn = price(i)
    put("Y+p", lambda: g(y) * pn / price(y)); put("Y2+p", lambda: mean([g(i - 4 * j) * pn / price(i - 4 * j) for j in (1, 2)])); put("Y3+p", lambda: mean([g(i - 4 * j) * pn / price(i - 4 * j) for j in (1, 2, 3)]))
    for n in (4, 8): put(f"A{n}+p", lambda: mean([g(j) * pn / price(j) for j in range(i - n, i)]))
    # Toho's yearly outlook for W; for the second line times its share of W in the last full year
    ratio = 1
    if R is not W:
        try: ratio = year(fy - 1) / sum(W[j] for j in range(4 * fy - 4, 4 * fy))
        except KeyError: ratio = None
    L = [o for o in O if o[1] == fy and o[0] <= cut and o[2]]; G = [o for o in O if o[1] == fy and o[0] <= cut and o[3]]
    out = lambda k=-1: L[k][2] * ratio
    moved = lambda: G[-1][3] / [o for o in G if o[0] <= L[-1][0]][-1][3]
    done = lambda: sum(g(j) for j in range(4 * fy, i)); left = range(i, 4 * fy + 4)
    def split(total, n): return (total - done()) * sum(g(i - 4 * j) for j in range(1, n + 1)) / sum(g(a - 4 * j) for a in left for j in range(1, n + 1))
    put("O1", lambda: split(out(), 1)); put("O2", lambda: (out() - done()) / len(left)); put("O3", lambda: split(out(), 2)); put("O3b", lambda: split(out(), 3))
    put("O4", lambda: g(y) * out() / year(fy - 1)); put("O5", lambda: split(out(0), 1)); put("O6", lambda: split(out() * moved(), 1))
    put("O7", lambda: out() * share(3)); put("O7b", lambda: out() * share(2)); put("O7g", lambda: out() * moved() * share(3))
    def caution():                               # first print of the year / April outlook of that year, W, old basis with old basis
        c = []
        for F in range(fy - 3, fy):
            a = [o for o in O if o[1] == F and o[2]]
            if a and 4 * F + 3 in CW: c.append(CW[4 * F + 3] / a[0][2])
        return mean(c)
    put("OC", lambda: out() * caution() * share(3)); put("OD", lambda: split(out() * caution(), 3))
    def cn(h):
        x = [(get(CN, m, cut), m) for m in months(i)]; a = sum(v[1] / tax(m) for v, m in x)
        b = sum(v[1] / (v[2] / 100) / tax(f"{int(m[:4]) - 1}{m[4:]}") for v, m in x); return g(y) * (1 + h * (a / b - 1))
    put("C1", lambda: cn(1)); put("C2", lambda: cn(.5))
    P = [(a, b) for a in ("O1", "O3", "O4", "O7", "OC", "C2") for b in ("L", "Y", "LY", "Y2", "Y3", "A3", "A4", "A6", "A8")]
    P += [("Y", b) for b in ("Y2", "A3", "A4", "A6", "A8")] + [("L", "Y2"), ("L", "Y3"), ("Y2", "A4"), ("Y2", "A8")] + [("Y3", b) for b in ("A3", "A4", "A6", "A8")]
    miss = [n for n in f if f[n] is None]
    for n in miss: f[n] = f["Y"]
    for a, b in P: f[f"{a}&{b}"] = (f[a] + f[b]) / 2
    return f, miss
def ours(i, cut, W, main):
    """main True: line W in two parts. False: second line D alone, one rate."""
    f, B = {}, range(i - 4, i); R = W if main else D0
    def two(js, net=True, t=None, n=3):
        s = sum(tak(j, cut, net) for j in js); t = tak(i, cut, net, n) * (3 / n)
        return t * sum(D0[j] for j in js) / s + mean([W[j] - D0[j] for j in js])
    def one(js, net=True, n=3): return tak(i, cut, net, n) * 3 / n * sum(R[j] for j in js) / sum(tak(j, cut, net) for j in js)
    fb = main and not all(j in D0 for j in B); form = two if main and not fb else one
    f["M"] = form(B); f["B1"] = one(B); f["S1"] = form([i - 1]); f["S2"] = (f["M"] + f["B1"]) / 2; f["S3"] = form([i - 4])
    f["B2"] = one([i - 4]); f["B3"] = one([i - 1]); f["B4"] = form(B, net=False); f["B5"] = form(B, n=2); f["B6"] = (f["B2"] + f["B3"]) / 2
    return f, fb
OUR = ["M", "S1", "S2", "S3", "B1", "B2", "B3", "B4", "B5", "B6"]
def grade(n, w, l, a, h): return "too few" if n < 12 else "worth building" if w / n >= .7 and l >= 5 and a < h else "build with caution" if a <= .9 * h and w / n >= .5 else "skip"
def run(main):
    rows, gaps, skipped, fell = [], {}, [], []
    for i in sorted(W0):
        W = seen(i); R = W if main else D0; act = W0[i] if main else D0.get(i)
        if act is None or i not in REL or i - 4 not in R or i - 1 not in R or months(i)[0] < "2012-12": continue
        cut = REL[i] - dt.timedelta(days=5)
        if any(tak(j, cut) is None for j in range(i - 4, i + 1)) or (not main and any(j not in D0 for j in range(i - 4, i))): skipped.append(name(i)); continue
        o, fb = ours(i, cut, W, main); f, miss = rivals(i, cut, R, W)
        if fb: fell.append(name(i))
        inside = ["2020-01" <= m <= "2023-12" for m in months(i)]; kind = "counted" if not any(inside) else "straddle" if not all(inside) else "2020-23"
        if kind == "counted":
            for n in miss: gaps[n] = gaps.get(n, 0) + 1
        third = max(get(TK, m, cut)[0] for m in months(i))
        rows.append(dict(i=i, name=name(i), kind=kind, act=act, yago=R[i - 4], f={**f, **o}, tk=tak(i, cut), rel=REL[i], third=third, lead=(REL[i] - third).days,
                         basecovid=any("2020-01" <= m <= "2023-12" for j in range(i - 4, i) for m in months(j))))
    C = [r for r in rows if r["kind"] == "counted"]; size = mean([r["act"] for r in C]); RIV = [n for n in C[0]["f"] if n not in OUR]
    print("scored", len(rows), "| counted", len(C), "| left out for want of an input:", skipped, "| one-rate fallback:", fell)
    print("rivals that fell back to year ago, counted quarters:", gaps, "| rivals:", len(RIV))
    print("lead in days: min", min(r["lead"] for r in C), "middle", st.median(r["lead"] for r in C), "max", max(r["lead"] for r in C))
    print("usual change of the figure: on the year %.1f%%, on the quarter before (basis as seen) - see L below" % st.median(abs(r["act"] / r["yago"] - 1) * 100 for r in C))
    words = {}
    for ms in ("own", "avg"):
        e = lambda r, n: abs(r["f"][n] - r["act"]) / (r["act"] if ms == "own" else size) * 100
        A = lambda S, n: mean([e(r, n) for r in S]); win = lambda S, a, h: sum(e(r, a) < e(r, h) for r in S)
        hard = min(RIV, key=lambda n: A(C, n))
        print(f"\n--- measure: miss as a share of {'the quarter itself' if ms == 'own' else 'the average counted quarter'} --- hardest grade A rival: {hard}")
        def line(tag, S, h=None, a="M"):
            h = h or hard
            if S: print(f"  {tag:52s} n {len(S):3d}  wins {win(S, a, h):3d} ({100 * win(S, a, h) / len(S):3.0f}%)  {a} {A(S, a):6.2f}  {h} {A(S, h):6.2f}")
        line("COUNTED", C); line("last 8", C[-8:]); line("2013-19", [r for r in C if r["rel"].year < 2021]); line("2024-26", [r for r in C if r["rel"].year > 2021])
        line("without March 2025-February 2026 (regrouped)", [r for r in C if not I0 <= r["i"] < I0 + 4]); line("base quarters outside 2020-23 only", [r for r in C if not r["basecovid"]])
        line("without March 2024-February 2025 (seen before)", [r for r in C if not I0 - 4 <= r["i"] < I0])
        big = sorted(C, key=lambda r: -r["tk"]); line("without the largest takings, " + big[0]["name"], [r for r in C if r is not big[0]]); line("without the three largest takings", [r for r in C if r not in big[:3]])
        mv = sorted(C, key=lambda r: -abs(r["act"] / r["yago"] - 1)); line("largest third of moves on the year", mv[:len(C) // 3]); line("the other two thirds", mv[len(C) // 3:])
        line("counted + straddling", [r for r in rows if r["kind"] != "2020-23"]); line("all", rows); line("last 8 against their own hardest", C[-8:], h=min(RIV, key=lambda n: A(C[-8:], n)))
        w, l = win(C, "M", hard), win(C[-8:], "M", hard); g = grade(len(C), w, l, A(C, "M"), A(C, hard)); fl = grade(len(C), w - 1, l - 1, A(C, "M"), A(C, hard))
        if g == "worth building" and fl != g: g = "build with caution"
        words[ms] = g; print("  GRADE A:", g, "| one win flipped:", fl)
        dr = []
        for x in C:
            S = [r for r in C if r is not x]; h = min(RIV, key=lambda n: A(S, n)); dr.append((grade(len(S), win(S, "M", h), win(S[-8:], "M", h), A(S, "M"), A(S, h)), x["name"]))
        print("  one quarter left out, rival chosen again:", {k: sum(d[0] == k for d in dr) for k in {d[0] for d in dr}}, "| other word when leaving out:", [d[1] for d in dr if d[0] != max({x[0] for x in dr}, key=lambda k: sum(y[0] == k for y in dr))])
        hb = min(OUR[4:], key=lambda n: A(C, n)); print(f"  GRADE B: hardest shorter form {hb} {A(C, hb):.2f}; M wins {win(C, 'M', hb)}, last 8 {win(C[-8:], 'M', hb)}:", grade(len(C), win(C, "M", hb), win(C[-8:], "M", hb), A(C, "M"), A(C, hb)))
        print("  version  counted  last8  2013-19 2024-26  wins against the hardest, all / last 8, own grade")
        a, b = [r for r in C if r["rel"].year < 2021], [r for r in C if r["rel"].year > 2021]
        for n in OUR: print(f"  {n:8s} {A(C, n):7.2f} {A(C[-8:], n):6.2f} {A(a, n):8.2f} {A(b, n):7.2f}   {win(C, n, hard):3d} / {win(C[-8:], n, hard)}  {grade(len(C), win(C, n, hard), win(C[-8:], n, hard), A(C, n), A(C, hard))}")
        print("  rival    counted  last8  2013-19 2024-26  M's wins against it, all / last 8, word against it")
        for n in sorted(RIV, key=lambda n: A(C, n)): print(f"  {n:8s} {A(C, n):7.2f} {A(C[-8:], n):6.2f} {A(a, n):8.2f} {A(b, n):7.2f}   {win(C, 'M', n):3d} / {win(C[-8:], 'M', n)}  {grade(len(C), win(C, 'M', n), win(C[-8:], 'M', n), A(C, 'M'), A(C, n))}")
        if ms == "own":
            s = [(r["f"]["M"] / r["act"] - 1) * 100 for r in C]
            print("  signed miss of M: average %+.1f | within 5%%: %d, within 10%%: %d, worst %.1f" % (mean(s), sum(abs(x) <= 5 for x in s), sum(abs(x) <= 10 for x in s), max(map(abs, s))))
            print("  direction on the year right:", sum((r["f"]["M"] > r["yago"]) == (r["act"] > r["yago"]) for r in C), "of", len(C), "| right side of", hard, ":", sum((r["f"]["M"] > r["f"][hard]) == (r["act"] > r["f"][hard]) for r in C))
            print("  quarter            kind      third notice results     lead  miss M  B1     " + hard)
            for r in rows: print(f"  {r['name']}  {r['kind']:9s} {r['third']}  {r['rel']} {r['lead']:4d} " + " ".join(f"{(r['f'][n] / r['act'] - 1) * 100:+7.1f}" for n in ("M", "B1", hard)) + ("  W" if e(r, "M") < e(r, hard) else "  -"))
    order = ["too few", "skip", "build with caution", "worth building"]; print("\nLOWER OF THE TWO:", min(words.values(), key=order.index)); return rows
if __name__ == "__main__":
    print("=================== MAIN LINE: whole film distribution (W)"); run(True)
    print("\n\n=================== SECOND LINE: distribution to cinemas in Japan (D), information only"); run(False)

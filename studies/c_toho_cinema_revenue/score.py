"""score.py: scores the frozen forecasts (frozen_choices.json). Reads data/figures.csv, data/takings.csv, data/dist.csv, data/outlook.csv.
--fake DIR reads the inputs from another folder (used once with made-up numbers to test the code)."""
import csv, datetime as dt, pathlib, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
D = pathlib.Path(sys.argv[sys.argv.index("--fake") + 1]) if "--fake" in sys.argv else H / "data"
rd = lambda f: list(csv.DictReader(open(D / f, encoding="utf-8")))
day = dt.date.fromisoformat
# quarter index: fiscal year end Y (Feb), quarter q -> i = 4*Y + q-1;  months of a quarter
def months(i):
    y, q = divmod(i, 4); m0 = (y - 1) * 12 + 2 + 3 * q              # March of y-1 = month index 2
    return [f"{(m0 + k) // 12}-{(m0 + k) % 12 + 1:02d}" for k in range(3)]
ago = lambda m: f"{int(m[:4]) - 1}{m[4:]}"
tax = lambda m: 1.05 if m < "2014-04" else 1.08 if m < "2019-10" else 1.10
price = lambda m: (1800 if m < "2019-06" else 1900 if m < "2023-06" else 2000 if m < "2026-07" else 2100) / tax(m)
name = lambda i: f"{months(i)[0]}..{months(i)[2]}"
F, REL, SCR, CUM = {}, {}, {}, {}
for r in rd("figures.csv"):                                          # fy_end_feb, quarter, release_date, cinema_cum, dist_cum, screens
    i = 4 * int(r["fy_end_feb"]) + int(r["quarter"]) - 1
    CUM[i] = (float(r["cinema_cum"]), float(r["dist_cum"]) if r["dist_cum"] else None)
    REL[i] = day(r["release_date"]) if r["release_date"] else None; SCR[i] = float(r["screens"]) if r["screens"] else None
def quarter(i, k):
    if i not in CUM or CUM[i][k] is None: return None
    if i % 4 == 0: return CUM[i][k]
    return CUM[i][k] - CUM[i - 1][k] if i - 1 in CUM and CUM[i - 1][k] is not None else None
R = {i: quarter(i, 0) for i in CUM if quarter(i, 0) is not None}
DR = {i: quarter(i, 1) for i in CUM if quarter(i, 1) is not None}
def table(f):
    T = {}
    for r in rd(f): T.setdefault(r["month"], []).append((day(r["notice_date"]), float(r["value_myen"]), float(r["printed_growth_pct"])))
    return T
TK, DT = table("takings.csv"), table("dist.csv")
def get(T, m, cut):                                                  # newest version in print by the cut-off
    v = [x for x in sorted(T.get(m, [])) if x[0] <= cut]
    return v[-1] if v else None
def tak(T, i, cut, net=True, n=3):                                   # (takings, like-for-like base) of the first n months
    a = b = 0
    for m in months(i)[:n]:
        x = get(T, m, cut)
        if x is None or not x[2] > 0: return None
        a += x[1] / (tax(m) if net else 1); b += x[1] / (x[2] / 100) / (tax(ago(m)) if net else 1)
    return a, b
O = [(day(r["release_date"]), int(r["fy_end_feb"]), int(r["after_quarter"]), float(r["cinema"]) if r["cinema"] else None, float(r["dist"]) if r["dist"] else None, float(r["total"]) if r["total"] else None) for r in rd("outlook.csv")]
def mean(*a): return sum(a) / len(a)
def rivals(i, cut, R, k):
    """k=0 cinema line (all rivals), k=1 the sum of two lines (short list)"""
    g = lambda j: R[j]
    f, y = {}, i - 4
    def put(n, fn):
        try: f[n] = fn()
        except (KeyError, TypeError, ZeroDivisionError, IndexError): f[n] = None
    p = lambda j: mean(*[price(m) for m in months(j)])
    fy, q = i // 4, i % 4
    L = [o for o in O if o[1] == fy and o[0] <= cut and o[3 + k if k < 2 else 3] is not None]
    if k == 1: L = [(a, b, c, d + e, e, t) for a, b, c, d, e, t in L if d is not None and e is not None]
    L.sort()
    tot = sorted(o for o in O if o[1] == fy and o[0] <= cut and o[5])
    done = lambda: sum(g(j) for j in range(4 * fy, i))
    left = range(i, 4 * fy + 4)
    put("L", lambda: g(i - 1)); put("Y", lambda: g(y)); put("LY", lambda: mean(g(i - 1), g(y)))
    put("YG", lambda: g(y) * g(i - 1) / g(i - 5)); put("YT", lambda: g(y) * sum(g(i - j) for j in range(1, 5)) / sum(g(i - j) for j in range(5, 9)))
    for n in (3, 4, 6): put(f"A{n}", lambda: mean(*[g(i - j) for j in range(1, n + 1)]))
    put("Y2", lambda: mean(g(i - 4), g(i - 8)))
    put("O1", lambda: (L[-1][3] - done()) * g(y) / sum(g(j - 4) for j in left))
    if k == 0:
        put("YGh", lambda: g(y) * (1 + (g(i - 1) / g(i - 5) - 1) / 2))
        put("Y3", lambda: mean(g(i - 4), g(i - 8), g(i - 12)))
        for n in (2, 3): put(f"LS{n}", lambda: g(i - 1) * mean(*[g(i - 4 * j) / g(i - 4 * j - 1) for j in range(1, n + 1)]))
        put("A4S", lambda: f["A4"] * mean(*[g(i - 4 * j) / mean(*[g(a) for a in range(4 * (fy - j), 4 * (fy - j) + 4)]) for j in (1, 2)]))
        put("YA4", lambda: mean(f["Y"], f["A4"])); put("Y2A4", lambda: mean(f["Y2"], f["A4"])); put("Y2LS2", lambda: mean(f["Y2"], f["LS2"]))
        put("O2", lambda: (L[-1][3] - done()) / len(left))
        put("O3", lambda: (L[-1][3] - done()) * (g(i - 4) + g(i - 8)) / sum(g(j - 4) + g(j - 8) for j in left))
        put("O4", lambda: g(y) * L[-1][3] / sum(g(j) for j in range(4 * fy - 4, 4 * fy)))
        put("O5", lambda: (L[0][3] - done()) * g(y) / sum(g(j - 4) for j in left))
        def o6():
            t0 = [o for o in tot if o[0] <= L[-1][0]][-1][5]
            return (L[-1][3] * tot[-1][5] / t0 - done()) * g(y) / sum(g(j - 4) for j in left)
        put("O6", o6)
        put("O1Y", lambda: mean(f["O1"], f["Y"])); put("O1LS2", lambda: mean(f["O1"], f["LS2"])); put("O1A4", lambda: mean(f["O1"], f["A4"])); put("O4LY", lambda: mean(f["O4"], f["LY"]))
        pn = p(i); pm = lambda js: mean(*[p(j) for j in js])
        put("Y+p", lambda: f["Y"] * pn / p(y)); put("LY+p", lambda: mean(g(i - 1) * pn / p(i - 1), g(y) * pn / p(y)))
        put("Y2+p", lambda: mean(g(i - 4) * pn / p(i - 4), g(i - 8) * pn / p(i - 8))); put("LS2+p", lambda: f["LS2"] * pn / p(i - 1))
        put("A6+p", lambda: f["A6"] * pn / pm(range(i - 6, i)))
        put("A4+p", lambda: f["A4"] * pn / pm(range(i - 4, i))); put("A4S+p", lambda: f["A4S"] * pn / pm(range(i - 4, i))); put("O1+p", lambda: f["O1"] * pn / p(y))
        put("SC", lambda: g(y) * SCR[i - 1] / SCR[i - 5])
        def dd(h):
            a, b = tak(DT, i, cut); return g(y) * (1 + h * (a / b - 1))
        put("D1", lambda: dd(1)); put("D2", lambda: dd(.5))
    miss = [n for n in f if f[n] is None]
    for n in miss: f[n] = f["Y"]
    return f, miss
def ours(i, cut):
    f = {}
    a, b = tak(TK, i, cut); y = R[i - 4]; f["M"] = y * a / b
    x = tak(TK, i - 1, cut)
    f["S1"] = R[i - 1] * a / x[0] if x and months(i)[0] != "2015-06" else f["M"]
    f["S2"] = mean(f["M"], f["S1"])
    f["S3"] = f["M"] * R[i - 1] / (R[i - 5] * x[0] / x[1]) if x and i - 5 in R else f["M"]
    A, B = tak(TK, i, cut, net=False); f["B1"] = y * A / B
    X = tak(TK, i - 1, cut, net=False); f["B2"] = R[i - 1] * A / X[0] if X and months(i)[0] != "2015-06" else f["B1"]
    old = [get(TK, ago(m), cut) for m in months(i)]
    f["B3"] = y * a / sum(o[1] / tax(ago(m)) for o, m in zip(old, months(i))) if all(old) else f["M"]
    f["B4"] = y * mean(*[get(TK, m, cut)[2] for m in months(i)]) / 100
    a2, b2 = tak(TK, i, cut, n=2); f["B5"] = y * a2 / b2
    return f
def main():
    rows, skipped, gaps = [], [], {}
    for i in sorted(R):
        if REL.get(i) is None or i - 4 not in R or i - 1 not in R: continue
        cut = REL[i] - dt.timedelta(days=5)
        if tak(TK, i, cut) is None: skipped.append(name(i)); continue
        f, miss = rivals(i, cut, R, 0)
        for n in miss: gaps[n] = gaps.get(n, 0) + 1
        ms = months(i); inside = [("2020-01" <= m <= "2023-12") for m in ms]
        kind = "counted" if not any(inside) else "straddle" if not all(inside) else "2020-23"
        third = max(get(TK, m, cut)[0] for m in ms)
        rows.append(dict(i=i, name=name(i), kind=kind, act=R[i], f={**ours(i, cut), **f}, lead=(REL[i] - third).days, rel=REL[i], third=third))
    OUR = ["M", "S1", "S2", "S3", "B1", "B2", "B3", "B4", "B5"]; RIV = [n for n in rows[0]["f"] if n not in OUR]
    e = lambda r, n: abs(r["f"][n] / r["act"] - 1) * 100
    avg = lambda S, n: st.mean(e(r, n) for r in S)
    C = [r for r in rows if r["kind"] == "counted"]
    hard = min(RIV, key=lambda n: avg(C, n))
    def line(tag, S, a="M", h=None):
        h = h or hard
        if not S: print(f"{tag:46s} none"); return
        w = sum(e(r, a) < e(r, h) for r in S)
        print(f"{tag:46s} n {len(S):3d}  {a} wins {w:3d} ({100 * w / len(S):3.0f}%)  miss {avg(S, a):6.2f}  {h} {avg(S, h):6.2f}")
        return w
    print("quarters scored", len(rows), "counted", len(C), "left out for want of a notice:", skipped)
    print("quarters where a rival fell back to Y:", gaps)
    print("lead in days from the third notice: min", min(r["lead"] for r in C), "middle", st.median(r["lead"] for r in C), "max", max(r["lead"] for r in C))
    print("\nHardest grade A rival on the counted quarters:", hard)
    w = line("COUNTED", C); line("last 8 counted", C[-8:]); line("2013-19", [r for r in C if r["rel"].year < 2021]); line("2024-26", [r for r in C if r["rel"].year > 2021])
    line("without Mar 2024-Feb 2025 (Rakutenchi)", [r for r in C if not "2024-03" <= r["name"][:7] <= "2024-12"]); line("counted + straddling", [r for r in rows if r["kind"] != "2020-23"]); line("all quarters", rows)
    move = sorted(C, key=lambda r: -abs(r["act"] / R[r["i"] - 4] - 1)); line("biggest third of moves on the year", move[:len(C) // 3]); line("the other two thirds", move[len(C) // 3:])
    line("last 8 against their own hardest", C[-8:], h=min(RIV, key=lambda n: avg(C[-8:], n)))
    mA, mH, l8 = avg(C, "M"), avg(C, hard), sum(e(r, "M") < e(r, hard) for r in C[-8:])
    grade = lambda n, w, l, a, h: "too few" if n < 12 else "worth building" if w / n >= .7 and l >= 5 and a < h else "build with caution" if a <= .9 * h and w / n >= .5 else "skip"
    print("GRADE A:", grade(len(C), w, l8, mA, mH), "| one win flipped:", grade(len(C), w - 1, l8 - 1, mA, mH))
    drop = [(avg([r for r in C if r is not x], "M"), avg([r for r in C if r is not x], hard), x["name"]) for x in C]
    print("leaving out one quarter in turn: our miss", f"{min(d[0] for d in drop):.2f} to {max(d[0] for d in drop):.2f}; rival {min(d[1] for d in drop):.2f} to {max(d[1] for d in drop):.2f}; most helped by leaving out", min(drop)[2])
    B = ["S1", "S2", "S3", "B1", "B2", "B3", "B4", "B5"]; hb = min(B[3:], key=lambda n: avg(C, n)); wb = sum(e(r, "M") < e(r, hb) for r in C); lb = sum(e(r, "M") < e(r, hb) for r in C[-8:])
    print("GRADE B: hardest shorter form", hb, f"miss {avg(C, hb):.2f}, M wins {wb} of {len(C)}, last 8 {lb}:", grade(len(C), wb, lb, mA, avg(C, hb)))
    print("\nversion     counted  last8  2013-19  2024-26   M's wins / last 8    (own version: its wins against the hardest)")
    for n in ["M"] + B + sorted(RIV, key=lambda n: avg(C, n)):
        a = [r for r in C if r["rel"].year < 2021]; b = [r for r in C if r["rel"].year > 2021]
        own = n in OUR; ww = (lambda S: sum(e(r, n) < e(r, hard) for r in S)) if own else (lambda S: sum(e(r, "M") < e(r, n) for r in S))
        print(f"{n:8s} {avg(C, n):9.2f} {avg(C[-8:], n):6.2f} {avg(a, n):8.2f} {avg(b, n):8.2f}   {ww(C):3d} / {ww(C[-8:])}{'   own' if own else ''}")
    s = [(r["f"]["M"] / r["act"] - 1) * 100 for r in C]
    print("\nsigned miss of M: average %.2f, last 8:" % st.mean(s), " ".join(f"{x:+.1f}" for x in s[-8:]), "| within 3%:", sum(abs(x) <= 3 for x in s), "within 5%:", sum(abs(x) <= 5 for x in s), "worst %.1f" % max(map(abs, s)))
    print("usual change on the year of the figure: %.1f%%; on the quarter %.1f%%" % (st.median(abs(r["act"] / R[r["i"] - 4] - 1) * 100 for r in C), st.median(abs(r["act"] / R[r["i"] - 1] - 1) * 100 for r in C)))
    print("direction on the year called right:", sum((r["f"]["M"] > R[r["i"] - 4]) == (r["act"] > R[r["i"] - 4]) for r in C), "of", len(C), "| right side of", hard, ":", sum((r["f"]["M"] > r["f"][hard]) == (r["act"] > r["f"][hard]) for r in C))
    print("\nquarter            kind      third notice  results     lead  miss M  miss " + hard + "  win")
    for r in rows: print(f"{r['name']}  {r['kind']:9s} {r['third']}    {r['rel']}  {r['lead']:4d}  {(r['f']['M'] / r['act'] - 1) * 100:+7.1f} {(r['f'][hard] / r['act'] - 1) * 100:+7.1f}   {'W' if e(r, 'M') < e(r, hard) else '-'}")
    # side score: distribution line + cinema line
    S2 = {i: R[i] + DR[i] for i in R if i in DR}; T = []
    for r in C:
        i = r["i"]; cut = REL[i] - dt.timedelta(days=5)
        if "2025-03" <= r["name"][:7] <= "2025-12" or i not in S2 or i - 4 not in S2 or i - 1 not in S2: continue
        t = tak(DT, i, cut)
        if not t: continue
        f, _ = rivals(i, cut, S2, 1); f["M"] = r["f"]["M"] + DR[i - 4] * t[0] / t[1]; T.append(dict(act=S2[i], f=f))
    if T:
        rv = [n for n in T[0]["f"] if n != "M"]; h = min(rv, key=lambda n: avg(T, n))
        print("\nSIDE SCORE, distribution + cinemas (information only)"); line("counted", T, h=h); line("last 8", T[-8:], h=h)
        print("  ", "  ".join(f"{n} {avg(T, n):.1f}" for n in sorted(rv, key=lambda n: avg(T, n))))
if __name__ == "__main__": main()

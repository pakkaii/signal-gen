"""review.py: independent rebuild (reviewer, 28 December 2026). Prints scores and checks only, never an amount in yen.
Part A reads the 70 papers again with its own patterns; part B rebuilds the forecasts from frozen_choices.json;
part C scores review_candidates.md; part D varies 0.40 and 2%. The draft's score.py is imported only to compare and for its long list of rivals."""
import csv, datetime as dt, itertools, pathlib, re, statistics as st, subprocess, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; V = H.parent / "c_toho_cinema_revenue"
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
n_ = lambda s: float(s.replace(",", ""))
mean = lambda *a: sum(a) / len(a)
# ---------- A. papers
def words(p, how):
    if how == "plumb":
        import pdfplumber
        with pdfplumber.open(p) as d: t = "\n".join(x.extract_text() or "" for x in d.pages)
    else: t = subprocess.run(["pdftotext", how, "-enc", "UTF-8", str(p), "-"], capture_output=True).stdout.decode("utf8", "replace")
    return unicodedata.normalize("NFKC", t)
def cinema(t):
    t = re.sub(r"\s+", "", t); best = None
    for m in re.finditer("映画興行事業", t):
        s = t[m.end():m.end() + 200]
        r = re.match(r"(?:の|では|全体では|、|-\d*-(?:東宝.{0,45}?決算短信)?)*(?:営業収入|収入)は、?([\d,]+)百万円", s)
        if not r: continue
        k = re.search(r"営業(利益|損失|損益)(?:-\d*-(?:東宝.{0,45}?決算短信)?)?は、?(?:-\d*-(?:東宝.{0,45}?決算短信)?)?([△-]?)([\d,]+)百万円(の(?:営業)?損失)?(.{0,30})", s[r.end():])
        if k: return n_(r[1]), n_(k[3]) * (-1 if k[2] or k[4] or k[1] == "損失" else 1), k[5]
    return best
PAPERS = {}; release_dates = {}
for p in sorted((V / "data/tanshin").glob("*.pdf")):
    k = tuple(map(int, p.stem.split("-"))); got = None
    for how in ("-raw", "-layout", "plumb"):
        t = words(p, how); got = got or cinema(t)
        d = re.search(r"((?:平成|令和)?\d+)年(\d+)月(\d+)日", re.sub(r"\s+", "", t)[:400])
        if got: break
    PAPERS[k] = got
    if d: y = int(re.sub(r"\D", "", d[1])); y += 1988 if "平成" in d[1] else 2018 if "令和" in d[1] else 0; release_dates[k] = dt.date(y, int(d[2]), int(d[3]))
CSV = {(int(r["fy_end_feb"]), int(r["quarter"])): r for r in rd(H / "data/profit.csv")}
FIG = {(int(r["fy_end_feb"]), int(r["quarter"])): r for r in rd(V / "data/figures.csv")}
print("A. papers", len(PAPERS), "| cinema profit not read:", [k for k, v in PAPERS.items() if not v], "| differs from the draft's table:", [k for k, v in PAPERS.items() if v and v[1] != float(CSV[k]["cinema_cum"])], "| revenue differs:", [k for k, v in PAPERS.items() if v and v[0] != float(FIG[k]["cinema_cum"])])
print("   results dates printed on page 1 differ from the table:", [k for k, v in release_dates.items() if v.isoformat() != FIG[k]["release_date"]], "of", len(release_dates))
rest = []
for (y, q), v in PAPERS.items():
    b = PAPERS.get((y - 1, q)); m = v and re.search(r"([\d.,]+)%(増|減)", v[2])
    if b and m and b[1] > 0:
        g = n_(m[1]) * (1 if m[2] == "増" else -1); gap = (v[1] / b[1] - 1) * 100 - g; rest.append((abs(gap), y, q))
print("   printed growth against last year's first print:", len(rest), "papers, largest gap %.2f points (%d-%d)" % max(rest))
# ---------- B. rebuild
idx = lambda y, q: 4 * y + q - 1
def single(T): return {i: (T[i] if i % 4 == 0 else T[i] - T[i - 1]) for i in T if i % 4 == 0 or i - 1 in T}
P = single({idx(*k): v[1] for k, v in PAPERS.items()}); R = single({idx(*k): v[0] for k, v in PAPERS.items()}); G = single({idx(*k): float(r["group_cum"]) for k, r in CSV.items()})
REL = {idx(*k): dt.date.fromisoformat(r["release_date"]) for k, r in FIG.items() if r["release_date"]}
def months(i): y, q = divmod(i, 4); return [(y - 1 + (2 + 3 * q + j) // 12, (2 + 3 * q + j) % 12 + 1) for j in range(3)]
vat = lambda m: 1.05 if m < (2014, 4) else 1.08 if m < (2019, 10) else 1.10
TK = {}
for r in rd(V / "data/takings.csv"): TK.setdefault(tuple(map(int, r["month"].split("-"))), []).append((dt.date.fromisoformat(r["notice_date"]), float(r["value_myen"]), float(r["printed_growth_pct"])))
def revenue(i, cut):
    a = b = 0
    for m in months(i):
        x = sorted(v for v in TK.get(m, []) if v[0] <= cut)
        if not x: return None
        a += x[-1][1] / vat(m); b += x[-1][1] * 100 / x[-1][2] / vat((m[0] - 1, m[1]))
    return R[i - 4] * a / b
def step(i, r, K=.40, D=.02): return P[i - 4] + K * (r - R[i - 4]) - D * max(0, K * R[i - 4] - P[i - 4])
Q = []
for i in sorted(P):
    if i not in REL or any(j not in P for j in (i - 1, i - 4)): continue
    cut = REL[i] - dt.timedelta(days=5)
    if any(2020 <= m[0] <= 2023 for m in months(i)): continue
    r = revenue(i, cut)
    if r is not None: Q.append(dict(i=i, act=P[i], cut=cut, rev=r))
avgq = mean(*[q["act"] for q in Q]); T1 = Q; T2 = [q for q in Q if q["act"] >= .2 * avgq]
grade = lambda n, w, l, a, h: "worth building" if w / n >= .7 and l >= 5 and a < h else "build with caution" if a <= .9 * h and w / n >= .5 else "skip"
def miss(S, f, rel): return 100 * mean(*[abs(f(q) - q["act"]) / (q["act"] if rel else avgq) for q in S])
def won(S, f, h): return sum(abs(f(q) - q["act"]) < abs(h(q) - q["act"]) for q in S)
def judge(f, h, rel):
    S = T2 if rel else T1; a, b, w, l = miss(S, f, rel), miss(S, h, rel), won(S, f, h), won(S[-8:], f, h); return a, b, w, l, grade(len(S), w, l, a, b)
M = lambda q: step(q["i"], q["rev"])
sys.argv = ["x"]; sys.path.insert(0, str(H)); import score as s
big = {}
for q in Q:
    f, _ = s.rivals(q["i"], q["cut"]); o = s.ours(q["i"], q["cut"]); q["f"] = {k: v for k, v in f.items()}; q["o"] = o; q["rf"] = s.rev.rivals(q["i"], q["cut"], s.R, 0)[0]
print("\nB. counted", len(Q), "| second measure", len(T2), "| largest gap between my M and the draft's, share of the average quarter: %.4f%%" % (100 * max(abs(M(q) - q["o"]["M"]) for q in Q) / avgq))
# own versions of the leading rivals
OUT = sorted((dt.date.fromisoformat(r["release_date"]), int(r["fy_end_feb"]), int(r["after_quarter"]), float(r["cinema"])) for r in rd(V / "data/outlook.csv") if r["cinema"])
GD = sorted((dt.date.fromisoformat(r["release_date"]), int(r["fy_end_feb"]), r["group_half"], r["group_year"], r["film_year"]) for r in rd(H / "data/guide.csv"))
def last(L, i, cut, k):
    v = [x for x in L if x[1] == i // 4 and x[0] <= cut and x[k]]; return float(v[-1][k]) if v else None
year = lambda S, y: sum(S[4 * y + a] for a in range(4))
def usual(S, W, i, n): return mean(*[S[i - 4 * j] / year(W, i // 4 - j) for j in range(1, n + 1)])
def os_(i, cut, n=3):
    try: return last(OUT, i, cut, 3) * usual(R, R, i, n)
    except (KeyError, TypeError): return R[i - 4]
gy = lambda i, cut: last(GD, i, cut, 3); gh = lambda i, cut: last(GD, i, cut, 2)
def gs(i, cut, n=3): return gy(i, cut) * usual(P, G, i, n)
mine = {"OS3*k&Y": lambda q: mean(step(q["i"], os_(q["i"], q["cut"])), P[q["i"] - 4]), "OS3*k&Y2": lambda q: mean(step(q["i"], os_(q["i"], q["cut"])), mean(P[q["i"] - 4], P[q["i"] - 8])), "GS3&Y": lambda q: mean(gs(q["i"], q["cut"]), P[q["i"] - 4]), "Y2": lambda q: mean(P[q["i"] - 4], P[q["i"] - 8]), "Y": lambda q: P[q["i"] - 4],
        "A3": lambda q: mean(*[P[q["i"] - j] for j in range(1, 4)]), "A4": lambda q: mean(*[P[q["i"] - j] for j in range(1, 5)]), "A6": lambda q: mean(*[P[q["i"] - j] for j in range(1, 7)]), "A8": lambda q: mean(*[P[q["i"] - j] for j in range(1, 9)])}
for n, f in mine.items(): print(f"   {n:9s} gap to the draft's {100 * max(abs(f(q) - q['f'][n]) for q in Q) / avgq:.3f}%% | main: ours %.1f, it %.1f, won %d, last 8 %d, %s | itself: %.1f, %.1f, %d, %d, %s" % (*judge(M, f, False), *judge(M, f, True)))
NAMED = list(Q[0]["f"]); F = lambda n: (lambda q: q["f"][n])
for rel in (False, True):
    S = T2 if rel else T1; h = min(NAMED, key=lambda n: miss(S, F(n), rel)); print("   draft's list,", "itself:" if rel else "main:  ", h, "ours %.1f it %.1f won %d last 8 %d -> %s" % judge(M, F(h), rel), "| without rivals that use our step:", (lambda g: (g, "%.1f %.1f %d %d %s" % judge(M, F(g), rel)))(min([n for n in NAMED if "k" not in n], key=lambda n: miss(S, F(n), rel))))
# ---------- C. further rivals
def more(q):
    i, cut = q["i"], q["cut"]; y, qn = divmod(i, 4); p, r = P, R; f = {}
    def put(n, fn):
        try: f[n] = fn()
        except (KeyError, TypeError, ZeroDivisionError, IndexError): f[n] = None
    GS3 = q["f"]["GS3"]; f["_"] = GS3
    half = lambda S, j: S[4 * j] + S[4 * j + 1]
    def h1():
        if qn > 1: return GS3
        g = gh(i, cut)
        return GS3 if g is None else g * mean(*[half(p, y - j) / half(G, y - j) for j in (1, 2, 3)]) * mean(*[p[i - 4 * j] / half(p, y - j) for j in (1, 2, 3)])
    def h2():
        g = gh(i, cut)
        return GS3 if qn != 1 or g is None else max(0, g - G[i - 1]) * mean(*[p[i - 4 * j] / G[i - 4 * j] for j in (1, 2, 3)])
    put("H1", h1); put("H2", h2)
    rest_ = lambda S, a: sum(S[j] for j in range(a, 4 * (a // 4) + 4)); done = lambda S: sum(S[j] for j in range(4 * y, i))
    for n in (2, 3): put(f"GR{n}", lambda: max(0, gy(i, cut) - done(G)) * mean(*[p[i - 4 * j] / rest_(G, i - 4 * j) for j in range(1, n + 1)]))
    def bias(fn, S, n):
        v = []
        for j in range(1, 9):
            if y - j in (2021, 2022) or i - 4 * j not in REL: continue
            try: a = fn(i - 4 * j, REL[i - 4 * j] - dt.timedelta(days=5)); v.append(year(S, y - j) / a)
            except (TypeError, KeyError): continue
            if len(v) == n: break
        return mean(*v)
    oc = lambda a, c: last(OUT, a, c, 3)
    for n in (2, 3):
        put(f"GB{n}", lambda: GS3 * bias(gy, G, n)); put(f"_OB{n}", lambda: os_(i, cut) * bias(oc, R, n))
        put(f"OB{n}*k", lambda: step(i, f[f"_OB{n}"])); put(f"OB{n}*m", lambda: f[f"_OB{n}"] * p[i - 4] / r[i - 4])
    def yearly(): a, b = year(P, y - 1), year(R, y - 1); return a + .4 * (oc(i, cut) - b) - .02 * max(0, .4 * b - a)
    put("OP3", lambda: yearly() * usual(P, P, i, 3)); put("OPR", lambda: (yearly() - done(P)) * mean(*[p[i - 4 * j] / rest_(P, i - 4 * j) for j in (1, 2, 3)]))
    FS_ = s.FS; fp = last(GD, i, cut, 4); put("FS3", lambda: fp * mean(*[p[i - 4 * j] / year(FS_, y - j) for j in (1, 2)]) if fp else GS3)
    o3 = os_(i, cut)
    for n in (2, 3): put(f"OS3*m{n}", lambda: o3 * mean(*[p[i - 4 * j] / r[i - 4 * j] for j in range(1, n + 1)]))
    prs = [(r[j] - r[j - 4], p[j] - p[j - 4]) for j in range(i - 1, 0, -1) if j - 4 in p and not any(m[0] in (2020, 2021) for m in months(j) + months(j - 4))][:12]
    def learnt(): mx, my = mean(*[a for a, _ in prs]), mean(*[b for _, b in prs]); sl = sum((a - mx) * (b - my) for a, b in prs) / sum((a - mx) ** 2 for a, _ in prs); return p[i - 4] + my + sl * (o3 - r[i - 4] - mx)
    put("OS3*s", learnt); put("OS3*k33", lambda: step(i, o3, 1 / 3))
    avg = lambda a, n: mean(*[p[a - j] for j in range(1, n + 1)]); ym = lambda j: mean(*[p[4 * (y - j) + a] for a in range(4)])
    for n in (3, 6, 8): put(f"A{n}S", lambda: avg(i, n) * mean(*[p[i - 4 * j] / ym(j) for j in (1, 2)])); put(f"A{n}Sa", lambda: avg(i, n) + mean(*[p[i - 4 * j] - ym(j) for j in (1, 2)]))
    put("Y3&Y", lambda: mean(q["f"]["Y3"], p[i - 4])); put("Ymid", lambda: st.median(p[i - 4 * j] for j in (1, 2, 3))); tr = lambda: avg(i, 4) - mean(*[p[i - j] for j in range(5, 9)])
    put("Y2T", lambda: mean(p[i - 4], p[i - 8]) + tr()); put("Y3T", lambda: q["f"]["Y3"] + tr()); put("Yall", lambda: mean(*[p[j] for j in range(i - 4, 0, -4) if j in p]))
    for n in ("D1", "D2"): put(n + "*k", lambda: step(i, q["rf"][n])); put(n + "*m", lambda: q["rf"][n] * p[i - 4] / r[i - 4])
    f = {a: b for a, b in f.items() if a[0] != "_"}; gone = [a for a in f if f[a] is None]
    for a in gone: f[a] = p[i - 4]
    v = list(q["f"].values()); f["allavg"], f["allmid"] = mean(*v), st.median(v); return f, gone
gaps = {}
for q in Q:
    q["g"], gone = more(q)
    for a in gone: gaps[a] = gaps.get(a, 0) + 1
    base = {**{b: q["f"][b] for b in ("A3", "A4", "A6", "A8", "Y", "Y2", "Y3", "LY")}}; al = {**q["f"], **q["g"]}
    q["mix"] = {f"{a}&{b}": mean(al[a], base[b]) for a in al if "&" not in a or a == "Y3&Y" for b in base if a != b}; q["all"] = {**al, **q["mix"]}
print("\nC. my further forecasts:", len(Q[0]["g"]), "| mixes:", len(Q[0]["mix"]), "| fell back to year ago:", gaps)
X = lambda n: (lambda q: q["all"][n])
for rel in (False, True):
    S = T2 if rel else T1; print("  ", "SHARE OF THE QUARTER ITSELF" if rel else "SHARE OF THE AVERAGE QUARTER")
    for tag, L in (("mine alone", list(Q[0]["g"])), ("mixes", list(Q[0]["mix"]))):
        for n in sorted(L, key=lambda n: miss(S, X(n), rel))[:8]: print(f"   {tag:10s} {n:14s} ours %.1f  it %.1f  won %d  last 8 %d  {len(S)}  %s" % judge(M, X(n), rel))
    w = {}
    for n in Q[0]["all"]: w.setdefault(judge(M, X(n), rel)[4], []).append(n)
    print("   word against each of all", len(Q[0]["all"]), ":", {a: len(b) for a, b in w.items()})
    h = min(Q[0]["all"], key=lambda n: miss(S, X(n), rel)); out = {}
    for z in S:
        C = [q for q in S if q is not z]; hh = min(Q[0]["all"], key=lambda n: miss(C, X(n), rel)); a, b, ww, l = miss(C, M, rel), miss(C, X(hh), rel), won(C, M, X(hh)), won(C[-8:], M, X(hh)); out.setdefault(grade(len(C), ww, l, a, b), []).append("%d-%02d" % months(z["i"])[0])
    a, b, ww, l, g = judge(M, X(h), rel); print("   hardest of all:", h, "%.1f / %.1f, %d, %d -> %s" % (a, b, ww, l, g), "| one win flipped:", grade(len(S), ww - 1, l - 1, a, b), "| one quarter out:", {k: len(v) if len(v) > 4 else v for k, v in out.items()})
    for era, C in (("2012-19", [q for q in S if q["cut"].year < 2021]), ("2024-26", [q for q in S if q["cut"].year > 2021])): print("  ", era, len(C), "ours %.1f it %.1f won %d" % (miss(C, M, rel), miss(C, X(h), rel), won(C, M, X(h))))
print("   D1/D2 as the draft left them out:", {n: "%.1f" % miss(T1, X(n), False) for n in ("D1*k", "D1*m", "D2*k", "D2*m")})
# ---------- D. neighbours
print("\nD. neighbours. Rival chosen again; it uses the same share and drift (named list). main won/last 8 word | itself won/last 8 word | lower")
RV = [n[:-2] for n in NAMED if n.endswith("*k") and "&" not in n]
def table(K, D):
    f = lambda q: step(q["i"], q["rev"], K, D); res = []
    for rel in (False, True):
        S = T2 if rel else T1; best = None
        for q in S:
            y = q["i"] - 4; d = q["f"]; v = {n: d[n] for n in d if "*k" not in n and "&k0" not in n and n != "Yd"}
            for n in RV: v[n + "*k"] = step(q["i"], (d[n + "*k"] - step(q["i"], 0)) / .40, K, D) if n + "*k" in d else d["Y"]
            for a in ("O1*k", "OS3*k", "O4*k"):
                for b in ("A3", "A4", "A6", "A8", "Y", "LY", "Y2"): v[a + "&" + b] = mean(v[a], d[b])
            q["v"] = v
        h = min(S[0]["v"], key=lambda n: miss(S, lambda q: q["v"][n], rel)); a = judge(f, lambda q: q["v"][h], rel); fx = judge(f, F("OS3*k&Y2" if rel else "OS3*k&Y"), rel); res.append((a, h, fx))
    return res
rank = ["skip", "build with caution", "worth building"]; short = {"skip": "SKIP", "build with caution": "caution", "worth building": "WORTH"}
for D in (0, .01, .02, .03, .04):
    print(f"   drift {100 * D:.0f}%: ", end="")
    for K in (.20, .25, .30, .33, .35, .40, .45, .50, .55, .60):
        a, b = table(K, D); lo = rank[min(rank.index(a[0][4]), rank.index(b[0][4]))]; lf = rank[min(rank.index(a[2][4]), rank.index(b[2][4]))]
        print(f"{K:.2f} {a[0][0]:.1f}/{a[0][1]:.1f} {a[0][2]}/{a[0][3]} {b[0][2]}/{b[0][3]} {short[lo]}{'' if lf == lo else ' (fixed rival ' + short[lf] + ')'}; ", end="")
    print()
# ---------- E. was 0.40 a good guess?
import math
best = min(((miss(T1, lambda q: step(q["i"], q["rev"], k / 100, d / 100), False), k, d) for k in range(20, 61) for d in range(0, 6)))
print("\nE. best share and drift with hindsight: miss %.1f at %.2f and %d%%; the fixed 0.40 and 2%% missed %.1f" % (best[0], best[1] / 100, best[2], miss(T1, M, False)))
w = won(T1, M, F("OS3*k&Y")); print("   chance of", w, "or more wins of 38 by coin toss: %.2f" % (sum(math.comb(38, j) for j in range(w, 39)) / 2 ** 38))
# ---------- F. dates
late = [("%d-%02d" % months(q["i"])[0], max(min(v[0] for v in TK[m]) for m in months(q["i"]))) for q in Q]
print("F. lead of the third notice in days: %d to %d" % (min((REL[q["i"]] - l[1]).days for q, l in zip(Q, late)), max((REL[q["i"]] - l[1]).days for q, l in zip(Q, late))))
# ---------- G. where the word breaks; the floor of the second measure
print("G. fixed 2%, share by hundredths:", end=" ")
for k in range(40, 51):
    a, b = table(k / 100, .02); print(f"{k / 100:.2f} {a[0][2]}/{b[0][2]} {short[rank[min(rank.index(a[0][4]), rank.index(b[0][4]))]]}", end="; ")
print()
for fl in (0, .1, .2, .3, .4):
    T2 = [q for q in Q if q["act"] > fl * avgq]; h = min(NAMED, key=lambda n: miss(T2, F(n), True)); print("   second measure, floor %.1f:" % fl, len(T2), h, "ours %.1f it %.1f won %d last 8 %d -> %s" % judge(M, F(h), True))

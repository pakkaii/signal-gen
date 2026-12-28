"""review.py: independent rebuild, written from frozen_choices.json and the saved papers, not from score.py. Percent only, never an amount."""
import csv, datetime as dt, itertools, json, pathlib, re, statistics as st, subprocess, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; V = H.parent / "c_toho_cinema_revenue/data"; N = H.parent / "c_toho_films/data/distribution"
CACHE = H / "data/review_text"; CACHE.mkdir(exist_ok=True)
nk = lambda s: unicodedata.normalize("NFKC", s); num = lambda s: float(s.replace(",", "")); day = dt.date.fromisoformat; av = lambda a: sum(a) / len(a)
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
def text(p, how):
    c = CACHE / f"{p.parent.name}_{p.stem}_{how}.txt"
    if not c.exists():
        if how == "a": t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(p), "-"], capture_output=True).stdout.decode("utf8", "replace")
        else:
            import pdfplumber
            with pdfplumber.open(p) as d: t = "\n".join(x.extract_text() or "" for x in d.pages)
        c.write_text(t, encoding="utf-8")
    return nk(c.read_text(encoding="utf-8"))
# ------------------------------------------------------------------ 1. my own reading of papers, notices, dates
W_, D_, S_, WP, SG, OW, OS, REL = {}, {}, {}, {}, {}, [], [], {}
news = [o for f in sorted((V / "news").glob("2*.json")) for o in json.load(open(f, encoding="utf-8"))]
def fyq(t):
    t = nk(t); m = re.search(r"(平成)?(\d+)年2月期", t); q = re.search(r"第(\d)四半期", t)
    return (int(m[2]) + (1988 if m[1] else 0), int(q[1]) if q else 4) if m else None
for o in news:
    if "決算短信" in nk(o["title"]) and "訂正" not in o["title"]: k = fyq(o["title"]); REL.setdefault(4 * k[0] + k[1] - 1, day(o["date"]))
paper = rows(H / "data/figures.csv")
for r in paper:
    fy, q = int(r["fy_end_feb"]), int(r["quarter"]); i = 4 * fy + q - 1; p = V / f"tanshin/{fy}-{q}.pdf"
    t = re.sub(r"\s+", "", text(p, "a"))
    if "映画営業事業" not in t: t = re.sub(r"\s+", "", text(p, "b"))
    a = r"(?:[-ー―]\d*[-ー―])?"; look = lambda who, tail: re.search(who + a + r"[はの]?" + a + r"営業収(?:入|益)[はが]?、?([\d,]{5,})百万円" + tail, t)
    REL.setdefault(i, day(r["release_date"]))
    g = r"(?:\((?!を見)[^)]{0,60}\))?"
    w = look("映画営業事業の?", rf"(?!{g}を見込)(.{{0,60}})"); s = look("映画事業全体では、?", rf"(?!{g}を見込)(.{{0,40}})"); d = re.search(r"(?:国内配給収入|映画館への(?:国内)?配給)が([\d,]+)百万円", t); n = re.search(r"変更後の区分に組み替えた前.{0,12}の営業収入は([\d,]+)百万円", t)
    if not w: w = re.search(r"映画営業事業収入は、([\d,]+)百万円", t)                                   # July 2010 words it differently
    if w: W_[i] = num(w[1])
    if d: D_[i] = num(d[1])
    if n: WP[i] = num(n[1])
    if s:
        S_[i] = num(s[1]); x = re.search(r"比([\d.]+)%(増|減)", s[2])
        if x: SG[i] = float(x[1]) * (1 if x[2] == "増" else -1)
    for who, L in (("映画営業事業の?", OW), ("映画事業全体では、?", OS)):
        o = look(who, rf"{g}を見込")
        if o: L.append((REL[i], fy + (q == 4), num(o[1])))
for f, d in (("2026-4", "2026-04-14"), ("2027-1", "2026-07-15"), ("2027-2", "2026-10-15")):       # line and segment outlook for the year to February 2027: slides only
    t = text(V / f"slides/{f}.pdf", "a"); pg = next(x for x in t.split("\f") if "通期業績" in x and "映画営業" in x and "実績" in x)
    act = lambda v: re.search(rf"{v:,.0f}\s+([\d,]{{5,}})", pg)
    for L, v in ((OW, W_[4 * 2026 + 3]), (OS, S_[4 * 2026 + 3])):
        m = act(v)
        if m: L.append((day(d), 2027, num(m[1])))
print("1. MY OWN READING OF THE SAVED PAPERS")
F = {4 * int(r["fy_end_feb"]) + int(r["quarter"]) - 1: r for r in paper}; same = lambda A, k: (sum(r[k] != "" and i in A and A[i] == float(r[k]) for i, r in F.items()), [(i // 4, i % 4 + 1) for i, r in F.items() if (float(r[k]) if r[k] else None) != A.get(i)])
print("   running totals equal / differing: whole line", same(W_, "dist_cum"), "| cinema part", same(D_, "cine_cum"), "| last year regrouped", same(WP, "dist_prev_cum"))
print("   results dates differing from Toho's own news list:", [i for i, r in F.items() if REL[i] != day(r["release_date"])])
ot = rows(H / "data/outlook.csv"); mine = {(a, b): c for a, b, c in OW}; his = {(day(r["release_date"]), int(r["fy_end_feb"])): float(r["dist"]) for r in ot if r["dist"]}
print("   line outlooks:", len(mine), "mine,", len(his), "theirs, differing:", [str(k) for k in set(mine) | set(his) if mine.get(k) != his.get(k)], "| segment outlooks read:", len(OS))
OG = sorted((day(r["release_date"]), int(r["fy_end_feb"]), float(r["total"])) for r in ot if r["total"])
bad = 0
for r in ot:
    if r["read_from"] == "early notice": continue
    k = [i for i in REL if REL[i] == day(r["release_date"])]
    p1 = text(V / f"tanshin/{k[0] // 4}-{k[0] % 4 + 1}.pdf", "a").split("\f")[0]
    if f"{float(r['total']):,.0f}" not in p1 and f"{float(r['total']):,.0f}" not in text(V / f"tanshin/{k[0] // 4}-{k[0] % 4 + 1}.pdf", "b"): bad += 1
print("   group outlooks not found in their own paper:", bad, "of", len(ot))
T, ND, growth = {}, {}, {}
for p in sorted(N.glob("*.pdf")):
    m, d = p.stem.split("_"); y, mo = map(int, m.split("-")); t = text(p, "a")
    if open(p, "rb").read(4) != b"%PDF": ND[m] = day(d); continue                  # a dead link saved as a web page
    if len(t.strip()) < 50: t = text(p, "b")
    a = re.search(r"([\d,]{7,})\s*(百万)?\s*円\s*\(前年(?:同月)?比\s*([\d,.]+)\s*%", t)
    if a and (a[2] or num(a[1]) > 1e8): T[m] = num(a[1]) / (1 if a[2] else 1e6); growth[m] = float(a[3].replace(",", "")) 
    elif a is None and (a := re.search(r"([\d,]{5,})\s*百万円\s*\(前年(?:同月)?比\s*([\d,.]+)\s*%", t)): T[m] = num(a[1]); growth[m] = float(a[2])
    ND[m] = day(d)
tk = {r["month"]: r for r in rows(H / "data/takings.csv")}
listed = {}
for o in news:
    m = re.match(r"(\d{4})年(\d+)月\s*(?:映画営業部門|東宝グループ映画配給部門)", nk(o["title"]).strip())
    if m: listed.setdefault(f"{m[1]}-{int(m[2]):02d}", day(o["date"]))
print("   notices read by script:", len(T), "| takings differing by more than 1 million yen:", [m for m in T if abs(T[m] - float(tk[m]["value_myen"])) > 1.01], "| not read:", [m for m in ND if m not in T])
def later(m):                                    # months my script could not read in their own notice: is the value printed in a later notice's table?
    v = float(tk[m]["value_myen"]); return any(d2 > m and p.stem[:7] > m and (f"{v * 1e6:,.0f}" in text(p, "a") or f"{int(v):,}" in text(p, "a")) for p in sorted(N.glob("*.pdf")) if open(p, "rb").read(4) == b"%PDF" for d2 in [p.stem[:7]])
nr = [m for m in ND if m not in T]; print("   of those not read, value found in a later notice's table:", sum(later(m) for m in nr), "of", len(nr), "| missing:", [m for m in nr if not later(m)])
print("   notice dates differing from Toho's news list:", [m for m in listed if m in tk and day(tk[m]["notice_date"]) != listed[m]], "of", len(listed))
chk = [m for m in growth if (b := f"{int(m[:4]) - 1}{m[4:]}") in T and abs(T[m] / T[b] * 100 - growth[m]) > .6]
print("   printed growth against last year's own notice, differing:", chk)
first = text(N / "2013-01_2013-02-13.pdf", "a"); alln = {num(x) / 1e6 for x in re.findall(r"\d{1,3}(?:,\d{3}){3}", first)}; old = {m: float(r["value_myen"]) for m, r in tk.items() if m < "2013-01"}
print("   2011-2012 months printed in the notice of 13 February 2013:", sum(any(abs(v - x) < .001 for x in alln) for v in old.values()), "of", len(old), "| each year adds up to a printed total:", [any(abs(sum(v for m, v in old.items() if m[:4] == y) - x) < .01 for x in alln) for y in ("2011", "2012")])
for m, r in tk.items():
    if m not in T: T[m] = float(r["value_myen"])
    ND[m] = listed.get(m, day(r["notice_date"]))
for m in old: ND[m] = day("2013-02-13")
# ------------------------------------------------------------------ 2. rebuild
def ms(i):
    y, q = divmod(i, 4); s = dt.date(y - 1, 3, 1).toordinal(); a = (y - 1) * 12 + 2 + 3 * q; return [f"{(a + k) // 12}-{(a + k) % 12 + 1:02d}" for k in range(3)]
def dq(C): return {i: C[i] - (C[i - 1] if i % 4 else 0) for i in C if not i % 4 or i - 1 in C}
tax = lambda m: 1.05 if m <= "2014-03" else 1.08 if m <= "2019-09" else 1.10
W, D, S = dq(W_), dq(D_), dq(S_); G = dq({4 * int(r["fy_end_feb"]) + int(r["quarter"]) - 1: float(r["group_revenue_to_date"]) for r in rows(V / "review_group.csv")})
Z = 4 * 2026; NW = {i - 4: v for i, v in dq(WP).items()}
SP = {i - 4: v for i, v in dq({i: S_[i] / (1 + SG[i] / 100) for i in range(Z, Z + 4)}).items()}                # last year's segment on the new basis, from the printed growth
def base(i, A, new, cine=None):
    """figures as they could be compared when quarter i is forecast"""
    if i < Z: return dict(A)
    known = [j for j in range(Z - 4, min(i, Z + 4) - 4)]; part = lambda X, j: X[j] - (cine.get(j, 0) if cine else 0)
    k = sum(part(new, j) for j in known) / sum(part(A, j) for j in known) if known else 1; kk = sum(new[j] for j in known) / sum(A[j] for j in known) if known else 1
    out = {}
    for j, v in A.items(): out[j] = v if j >= Z else new[j] if j in known else (cine[j] + k * (v - cine[j]) if cine and j in cine else kk * v)
    return out
net = lambda i, tx=True, n=3: sum(T[m] / (tax(m) if tx else 1) for m in ms(i)[:n]) * 3 / n
CN = {r["month"]: (float(r["value_myen"]), float(r["printed_growth_pct"])) for r in rows(H / "data/cinemas.csv")}
CNL = {r["month"]: r["notice_date"] for r in rows(H / "data/cinemas.csv")}
def cin(i):
    x = [CN[m][0] / tax(m) if m in CN else CN[f"{int(m[:4]) + 1}{m[4:]}"][0] / (CN[f"{int(m[:4]) + 1}{m[4:]}"][1] / 100) / tax(m) for m in ms(i)]; return sum(x)
cg = lambda i: sum(CN[m][0] / tax(m) for m in ms(i)) / sum(CN[m][0] / (CN[m][1] / 100) / tax(f"{int(m[:4]) - 1}{m[4:]}") for m in ms(i))
price = lambda i: av([(1800 if m < "2019-06" else 1900 if m < "2023-06" else 2000 if m < "2026-07" else 2100) / tax(m) for m in ms(i)])
gaps = {}
def forecast(i, main=True):
    cut = REL[i] - dt.timedelta(5); w = base(i, W, NW, D); r = w if main else D; s = base(i, S, SP); q = i % 4; fy = i // 4; b = range(i - 4, i); f = {}
    assert all(ND[m] <= cut for j in range(i - 4, i + 1) for m in ms(j)) and all(REL[j] <= cut for j in b)
    Q = {j: w[j] - D[j] for j in w if j in D}
    # ours
    rate = lambda js, X, tx=True: sum(X[j] for j in js) / sum(net(j, tx) for j in js)
    two = lambda js, tx=True, n=3: net(i, tx, n) * rate(js, D, tx) + av([Q[j] for j in js])
    if main: f["M"] = two(b); f["B1"] = net(i) * rate(b, w); f["S1"] = two([i - 1]); f["S3"] = two([i - 4]); f["S2"] = (f["M"] + f["B1"]) / 2; f["B4"] = two(b, False); f["B5"] = two(b, True, 2)
    else: f["M"] = net(i) * rate(b, D); f["B1"] = f["M"]
    f["B2"] = net(i) * rate([i - 4], r); f["B3"] = net(i) * rate([i - 1], r); f["B6"] = (f["B2"] + f["B3"]) / 2
    # simple ones of the frozen list that matter most
    R = {}; v = lambda js: av([r[j] for j in js if j in r])
    def put(n, fn):
        try: R[n] = fn()
        except (KeyError, IndexError, ZeroDivisionError, statistics_error): R[n] = None
    L = [o for o in sorted(OW) if o[1] == fy and o[0] <= cut]; LS = [o for o in sorted(OS) if o[1] == fy and o[0] <= cut]; LG = [o for o in OG if o[1] == fy and o[0] <= cut]
    yr = lambda A, y: sum(A[j] for j in range(4 * y, 4 * y + 4)); scale = 1 if main else (yr(D, fy - 1) / yr(w, fy - 1) if all(j in D for j in range(4 * fy - 4, 4 * fy)) else None)
    left = range(i, 4 * fy + 4); done = lambda A: sum(A[j] for j in range(4 * fy, i))
    split = lambda tot, n, A=None: (tot - done(r)) * sum(r[i - 4 * k] for k in range(1, n + 1)) / sum(r[j - 4 * k] for j in left for k in range(1, n + 1))
    put("L", lambda: r[i - 1]); put("Y", lambda: r[i - 4]); put("LY", lambda: (r[i - 1] + r[i - 4]) / 2)
    for n in (2, 3): put(f"Y{n}", lambda: v([i - 4 * k for k in range(1, n + 1)]))
    for n in (3, 4, 6, 8): put(f"A{n}", lambda: v(range(i - n, i)))
    put("O1", lambda: split(L[-1][2] * scale, 1)); put("O2", lambda: (L[-1][2] * scale - done(r)) / len(left)); put("O3", lambda: split(L[-1][2] * scale, 2)); put("O3b", lambda: split(L[-1][2] * scale, 3))
    put("O7", lambda: L[-1][2] * scale * av([r[i - 4 * k] / yr(r, fy - k) for k in (1, 2, 3)])); put("O4", lambda: r[i - 4] * L[-1][2] * scale / yr(r, fy - 1))
    put("C1", lambda: r[i - 4] * cg(i)); put("C2", lambda: r[i - 4] * (1 + cg(i)) / 2); put("Y3+p", lambda: av([r[i - 4 * k] * price(i) / price(i - 4 * k) for k in (1, 2, 3)]))
    for a, c in [(a, c) for a in ("O1", "O3", "O4", "O7", "C2") for c in ("L", "Y", "LY", "Y2", "Y3", "A3", "A4", "A6", "A8")]: put(f"{a}&{c}", lambda: (R[a] + R[c]) / 2 if R[a] is not None and R[c] is not None else [][0])
    named = list(R)
    # my added ones, review_candidates.md
    if main:
        part = lambda A, tot, n: (tot - done(A)) * sum(w[i - 4 * k] for k in range(1, n + 1)) / sum(A[j - 4 * k] for j in left for k in range(1, n + 1))
        gshare = lambda: yr(w, fy - 1) / yr(G, fy - 1); raised = lambda: LG[-1][2] - [o for o in LG if o[0] <= L[-1][0]][-1][2]
        for n in (1, 2, 3): put(f"SO{n}", lambda: part(s, LS[-1][2], n) if i != Z else R[{1: "O1", 2: "O3", 3: "O3b"}[n]]); put(f"GO{n}", lambda: part(G, LG[-1][2], n))
        put("SS3", lambda: (LS[-1][2] * yr(w, fy - 1) / yr(s, fy - 1) if i != Z else L[-1][2]) * av([r[i - 4 * k] / yr(r, fy - k) for k in (1, 2, 3)]))
        put("RW", lambda: split(L[-1][2] + raised() * gshare(), 2)); put("RF", lambda: split(L[-1][2] + raised(), 2))
        half = {4 * int(r["fy_end_feb"]) + 1: (float(r["new"]), float(r["old"])) for r in rows(H / "data/review_half.csv")}                             # early notices of 7 October 2014 and 27 September 2016: new and old half-year group outlook
        put("RH", lambda: R["O3"] * ((half[i][0] - G[i - 1]) / (half[i][1] - G[i - 1]) if i in half else 1))
        same_ = [j for j in range(i - 4, 4 * 2010 - 1, -4) if j in w]
        put("Y4", lambda: v(same_[:4])); put("Y5", lambda: v(same_[:5])); put("YA", lambda: v(same_)); put("YM3", lambda: st.median(w[j] for j in same_[:3])); put("YM5", lambda: st.median(w[j] for j in same_[:5]))
        put("YX3", lambda: v([j for j in same_ if not "2020-03" <= ms(j)[0] <= "2022-01"][:3]))
        season = lambda: sum(w[j] for j in same_) / sum(yr(w, j // 4) for j in same_ if j // 4 < fy) * 4 if q >= 0 else 1
        put("A4SA", lambda: R["A4"] * season()); put("A8SA", lambda: R["A8"] * season())
        dm = lambda js: av([D[j] for j in js if j in D]); qm = lambda js: av([Q[j] for j in js if j in Q]); sq = lambda n: [i - 4 * k for k in range(1, n + 1)]
        put("DY3+QA4", lambda: dm(sq(3)) + qm(b)); put("DY3+QY2", lambda: dm(sq(3)) + qm(sq(2))); put("DY3+QY3", lambda: dm(sq(3)) + qm(sq(3))); put("DY2+QA4", lambda: dm(sq(2)) + qm(b)); put("DLY+QA4", lambda: (D[i - 1] + D[i - 4]) / 2 + qm(b))
        put("DO+QA4", lambda: (L[-1][2] - done(w) - qm(b) * len(left)) * sum(D[j] for j in sq(2) if j in D) / sum(D[j - 4 * k] for j in left for k in (1, 2) if j - 4 * k in D and i - 4 * k in D) + qm(b))
        put("DC1+QA4", lambda: D[i - 4] * cg(i) + qm(b)); put("DC1+QY3", lambda: D[i - 4] * cg(i) + qm(sq(3))); put("C1Q", lambda: D[i - 4] * (1 + cg(i)) / 2 + qm(b))
        put("DCR+QA4", lambda: sum(D[j] for j in b) / sum(cin(j) for j in b) * cin(i) + qm(b))
        for n, c in (("T1", "O3 Y3 A8"), ("T2", "O1 Y2 A8"), ("T3", "O3 Y3 C1"), ("T4", "O2 Y3 C1")): put(n, lambda: av([R[x] for x in c.split()]))
        put("M3", lambda: st.median([R["O3"], R["Y3"], R["A8"]]))
    solo = [n for n in R if n not in named]
    for n in [n for n in R if R[n] is None]: gaps.setdefault((main, n), []).append(i); R[n] = R["Y"]
    if main:
        for a in solo:
            for c in ("Y", "Y2", "Y3", "A8", "LY", "O3", "C1"): R[f"{a}&{c}"] = (R[a] + R[c]) / 2
        for c in ("O1", "O2", "O3", "Y3", "A8"): R[f"C1&{c}"] = (R["C1"] + R[c]) / 2
    return f, R, [n for n in R if n not in named]
statistics_error = st.StatisticsError
IDX = [i for i in range(4 * 2013 + 3, 4 * 2027 + 2) if not any("2020-01" <= m <= "2023-12" for m in ms(i))]
late = [m for i in IDX for m in ms(i) if day(CNL[m]) > REL[i] - dt.timedelta(5)]
print("\n2. REBUILD: counted quarters", len(IDX), "| cinema notices printed after a cut-off:", late, "| all film notices, base papers in print by every cut-off: yes (checked inside)")
def grade(n, w, l, a, h): return "too few" if n < 12 else "worth building" if w >= .7 * n and l >= 5 and a < h else "build with caution" if a <= .9 * h and w >= .5 * n else "skip"
RK = ["too few", "skip", "build with caution", "worth building"]
def word(n, w, l, a, h):
    g = grade(n, w, l, a, h); return "build with caution" if g == "worth building" and grade(n, w - 1, l - 1, a, h) != g else g
def setup(main):
    X = []
    for i in IDX: f, R, add = forecast(i, main); X.append(dict(i=i, a=(W if main else D)[i], f={**f, **R}, ours=list(f), riv=[n for n in R if n not in add], add=add))
    return X
MAIN, SEC = setup(True), setup(False)
def misses(X, m):
    z = av([x["a"] for x in X]); return lambda x, n: abs(x["f"][n] - x["a"]) / (x["a"] if m == "own" else z) * 100
def vs(X, e, h, a="M"): return len(X), sum(e(x, a) < e(x, h) for x in X), sum(e(x, a) < e(x, h) for x in X[-8:]), av([e(x, a) for x in X]), av([e(x, h) for x in X])
show = lambda t: "won %d of %d, last 8 %d, ours %.2f, theirs %.2f" % (t[1], t[0], t[2], t[3], t[4])
for tag, X in (("MAIN LINE", MAIN), ("SECOND LINE", SEC)):
    print("  ", tag)
    for m in ("own", "avg"):
        e = misses(X, m); A = lambda n: av([e(x, n) for x in X]); h = min(X[0]["riv"], key=A); t = vs(X, e, h)
        print(f"   {m}: hardest named {h}: {show(t)} -> {word(*t)} | last 8 misses %.2f against %.2f | ours %s" % (av([e(x, 'M') for x in X[-8:]]), av([e(x, h) for x in X[-8:]]), {n: round(A(n), 2) for n in X[0]["ours"]}))
        print("        next hardest:", {n: round(A(n), 2) for n in sorted(X[0]["riv"], key=A)[1:9]})
# quarter by quarter against the first output
out = (H / "out_first.txt").read_text(encoding="utf-8"); L = re.findall(r"^  (\d{4}-\d\d)\.\.\d{4}-\d\d\s+counted\s+\S+\s+\S+\s+\d+\s+([+-][\d.]+)\s+([+-][\d.]+)\s+([+-][\d.]+)\s+([W-])", out, re.M); bad = {}
for X, part in ((MAIN, L[:38]), (SEC, L[38:])):
    for x, l in zip(X, part):
        for n, v in zip(("M", "B1", "O3&Y3" if X is MAIN else "Y3+p"), l[1:4]):
            if ms(x["i"])[0] != l[0] or abs((x["f"][n] / x["a"] - 1) * 100 - float(v)) > .051: bad.setdefault((X is MAIN, n), []).append(l[0])
print("   signed misses printed quarter by quarter in out_first.txt:", len(L), "lines, differing from mine:", bad or "none")
print("\n3. ADDED SIMPLE FORECASTS (main line; list committed before scoring)")
print("   took year ago for want of a value:", {k[1]: len(v) for k, v in gaps.items() if k[0]})
for m in ("own", "avg"):
    e = misses(MAIN, m); A = lambda n: av([e(x, n) for x in MAIN]); add = sorted(MAIN[0]["add"], key=A); al = MAIN[0]["riv"] + MAIN[0]["add"]
    print(f"   {m}: {len(add)} added; hardest ten:"); [print(f"      {n:14s} {A(n):6.2f}  {show(vs(MAIN, e, n))} -> {word(*vs(MAIN, e, n))}") for n in add[:10]]
    print("      each added one alone:", {n: round(A(n), 1) for n in MAIN[0]["add"] if "&" not in n})
    w = [word(*vs(MAIN, e, n)) for n in al]; print("      words against all", len(al), ":", {k: w.count(k) for k in RK if k in w}, "| fewest wins:", min((vs(MAIN, e, n)[1], n) for n in al), "| fewest wins in the last 8:", min((vs(MAIN, e, n)[2], n) for n in al))
    for a in ("M", "B1", "B2", "B3"): h = min(al, key=A); print(f"      {a} against the hardest of all, {h}: {show(vs(MAIN, e, h, a))} -> {word(*vs(MAIN, e, h, a))}")
print("\n4. WITHOUT QUARTERS, hardest of all (named and added) chosen again")
seen = range(4 * 2025, 4 * 2025 + 4); sets = {"without March 2024-February 2025 (revenue seen)": [x for x in MAIN if x["i"] not in seen], "without June-November 2025": [x for x in MAIN if x["i"] not in (Z + 1, Z + 2)], "without the regrouped year": [x for x in MAIN if not Z <= x["i"] < Z + 4], "2013-19": MAIN[:28], "2024-26": MAIN[28:]}
for k, X in sets.items():
    for m in ("own", "avg"): e = misses(X, m); h = min(MAIN[0]["riv"] + MAIN[0]["add"], key=lambda n: av([e(x, n) for x in X])); print(f"   {k:50s} {m} {h}: {show(vs(X, e, h))} -> {word(*vs(X, e, h))} | against O3&Y3: {show(vs(X, e, 'O3&Y3'))}")
for m in ("own", "avg"):
    c = {}
    for x in MAIN: X = [y for y in MAIN if y is not x]; e = misses(X, m); h = min(MAIN[0]["riv"] + MAIN[0]["add"], key=lambda n: av([e(y, n) for y in X])); g = grade(*vs(X, e, h)); c[g] = c.get(g, 0) + 1
    print("   each quarter left out in turn,", m, c)
e = misses(MAIN, "own"); print("   neighbours, never the verdict: average of the rest and of the share over n quarters:", end=" ")
for n in (2, 3, 4, 6, 8):
    z = []
    for x in MAIN:
        i = x["i"]; w = base(i, W, NW, D); b = [j for j in range(i - n, i) if j in D and all(m in T for m in ms(j))]; z.append(abs(net(i) * sum(D[j] for j in b) / sum(net(j) for j in b) + av([w[j] - D[j] for j in b]) - x["a"]) / x["a"] * 100)
    print(f"{n}: {av(z):.1f}", end="  ")
print("\n\n5. THE CINEMA PART")
rt = {i: D[i] / net(i) for i in IDX}; a, b = [rt[i] for i in IDX[:28]], [rt[i] for i in IDX[28:]]
print("   Toho's share of the net takings (cinema part / takings), highest over lowest: 2013-19 %.3f, 2024-26 %.3f; spread around its own average %.1f%% and %.1f%%" % (max(a) / min(a), max(b) / min(b), st.pstdev(a) / av(a) * 100, st.pstdev(b) / av(b) * 100))
print("   share of group revenue, years to February:", {y: f"{100 * D_[4 * y + 3] / yg:.1f}" for y in range(2013, 2027) if 4 * y + 3 in D_ for yg in [sum(G[j] for j in range(4 * y, 4 * y + 4))]})
qs = [100 * D[i] / G[i] for i in IDX]; print("   by counted quarter: middle %.1f%%, at least 15%% in %d of 38 and in %d of the last 8; last four quarters together %.1f%%" % (st.median(qs), sum(x >= 15 for x in qs), sum(x >= 15 for x in qs[-8:]), 100 * sum(D[i] for i in IDX[-4:]) / sum(G[i] for i in IDX[-4:])))
print("   whole line, share of group revenue in the last four quarters: %.1f%%" % (100 * sum(W[i] for i in IDX[-4:]) / sum(G[i] for i in IDX[-4:])))
o = [(x["f"]["M"] - x["a"]) / x["a"] * 100 for x in SEC]; print("   within 5%%: %d, within 10%%: %d, worst %.1f%%, signed average %+.1f" % (sum(abs(v) <= 5 for v in o), sum(abs(v) <= 10 for v in o), max(map(abs, o)), av(o)))
z = []
for i in IDX[:28]: r0 = av([D[j] / net(j) for j in range(IDX[0] - 4, IDX[0])]); z.append(abs(net(i) * r0 - D[i]) / D[i] * 100)
print("   one share fixed on the four quarters to November 2012 and never touched again: average miss %.1f%% in 2013-19 (our formula: %.1f%%)" % (av(z), av([abs(v) for v in o[:28]])))
print("\n6. DO OUR EXTRA STEPS EARN THEIR PLACE? (second grade, does not change the verdict)")
for m in ("own", "avg"):
    e = misses(MAIN, m); print("  ", m, {n: (lambda t: f"won {t[1]}, last 8 {t[2]}, {t[3]:.1f} against {t[4]:.1f}: {word(*t)}")(vs(MAIN, e, n)) for n in ("B4", "B1", "B6")})
print("   in quarters with 10% tax throughout the base, the tested formula and the one without the tax step are equal:", all(abs(x["f"]["M"] - x["f"]["B4"]) < 1e-6 for x in MAIN[28:]))
print("\n7. HARDEST OVERALL BY STRETCH (own / average)")
for h in ("O3&Y3", "SO3", "SO3&C1", "C1&O2"):
    for t, X in (("2013-19", MAIN[:28]), ("2024-26", MAIN[28:]), ("last 8", MAIN[-8:])):
        e, z_ = misses(MAIN, "own"), misses(MAIN, "avg"); a, b = vs(X, e, h), vs(X, z_, h); print(f"   {h:7s} {t:8s} won {a[1]} of {a[0]} | ours {a[3]:.1f}, theirs {a[4]:.1f} | ours {b[3]:.1f}, theirs {b[4]:.1f}")

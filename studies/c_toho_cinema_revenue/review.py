"""review.py: independent rebuild of the Toho cinema revenue score. Written from frozen_choices.json; imports nothing from the study.
Reads every notice and results paper again from the PDFs in data/ (own patterns), compares with the study's local tables, scores the frozen
forecasts it needs and the list in review_candidates.md. Prints scores, dates and checks, no takings amounts. Usage: python review.py > out_review.txt"""
import csv, datetime as dt, json, pathlib, re, statistics as st, subprocess, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
day = dt.date.fromisoformat; num = lambda s: float(s.replace(",", "")); mean = lambda *a: sum(a) / len(a)
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
def raw(p, plumb=False):
    if not plumb:
        t = subprocess.run(["pdftotext", "-enc", "UTF-8", str(p), "-"], capture_output=True).stdout.decode("utf8", "replace")
        if len(t.strip()) > 80: return t
    import pdfplumber
    with pdfplumber.open(p) as d: return "\n".join(x.extract_text() or "" for x in d.pages[:6])
flat = lambda t: re.sub(r"\s+", "", unicodedata.normalize("NFKC", t))
Q = lambda i: [(i // 4 - 1) * 12 + 2 + 3 * (i % 4) + k for k in range(3)]                 # month numbers, year*12+month-1
lab = lambda m: f"{m // 12}-{m % 12 + 1:02d}"; nm = lambda i: f"{lab(Q(i)[0])}..{lab(Q(i)[2])}"
# ------------------------------------------------------------------ 1. notices
news = {}
for y in range(2013, 2027):
    for r in json.load(open(D / f"news/{y}.json", encoding="utf-8")): news.setdefault(r["url"], (r["date"][:10], r["title"]))
T, TD, bad, ndate, rev_in_notice = {}, {}, [], [], []
for r in rows(H / "notices.csv"):
    if r["kind"] != "cinemas": continue
    p = D / "cinemas" / f"{r['month']}_{r['notice_date']}.pdf"; m = int(r["month"][:4]) * 12 + int(r["month"][5:]) - 1; got = None
    for pl in (False, True):
        t = flat(raw(p, pl)); body = t[t.find("訂正後>"):] if "訂正後>" in t else t
        x = re.findall(r"([\d,]{5,})(円|百万円)(?:[*◆].{0,45}?)?(?:\((?:前年比|前年同月比)[\d.,]+%\))?\((?:前年比|前年同月比)([\d.,]+)%\)", body)
        if x: got = x; break
    if not got: bad.append(r["month"]); continue
    val = lambda a: (num(a[0]) / (1e6 if a[1] == "円" else 1), num(a[2]) / 100)
    first = val(got[0]); grp = first
    if "直営館合計" in body and "グループ館総合計" in body:                                    # two totals: TOHO Cinemas alone, then the group
        grp = val(got[1]); TD[m] = True
    d = day(r["notice_date"]); T.setdefault(m, []).append((d, *grp, *first))
    if news.get(r["url"], ("?",))[0] != r["notice_date"]: ndate.append((r["month"], r["notice_date"], news.get(r["url"], ("?",))[0]))
    pd = [dt.date(*map(int, x)) for x in re.findall(r"(\d{4})年(\d+)月(\d+)日", t)]; pr = min(pd, key=lambda x: abs((x - d).days)) if pd else None
    if pr and pr != d: ndate.append((r["month"], "printed", str(pr), "list", str(d)))
    if re.search(r"営業収入|売上高", t): rev_in_notice.append(r["month"])
print("1. NOTICES read", sum(map(len, T.values())), "months", len(T), "not read", bad)
print("   notice date against news list / date printed on the page, differences:", ndate or "none")
print("   notices that mention operating revenue (営業収入, 売上高):", rev_in_notice or "none")
print("   notices with two totals (TOHO Cinemas alone and the group):", lab(min(TD)), "to", lab(max(TD)), len(TD))
mine = {(lab(m), str(v[0])): v for m in T for v in T[m]}; diff = []
for r in rows(D / "takings.csv"):
    v = mine.get((r["month"], r["notice_date"]))
    if not v or abs(v[3] - float(r["value_myen"])) > .6 or abs(v[4] * 100 - float(r["printed_growth_pct"])) > .06: diff.append(r["month"])
print("   study's table against my reading of the FIRST total in each notice, differences:", diff or "none")
print("   study's table uses TOHO Cinemas alone where the group total is also printed:", len(TD), "months; the group total is larger by", "%.1f%% to %.1f%%" % (min((v[0][1] / v[0][3] - 1) * 100 for m, v in T.items() if m in TD), max((v[0][1] / v[0][3] - 1) * 100 for m, v in T.items() if m in TD)))
# ------------------------------------------------------------------ 2. results papers
CUM, REL, GRP, OUT, H1, NAT, DL, PG, LO = {}, {}, {}, [], [], {}, {}, {}, {}
rel = {(int(r["fy_end_feb"]), int(r["quarter"])): r["release_date"] for r in rows(H / "papers.csv") if r["kind"] == "tanshin"}; pdate = []
for (fy, q), d in sorted(rel.items()):
    p = D / "tanshin" / f"{fy}-{q}.pdf"; t = flat(raw(p))
    if "映画興行事業" not in t: t = flat(raw(p, True))
    x = re.search(r"(平成)?(\d{2,4})年(\d+)月(\d+)日(?!.{0,3}[~)])", t[:700]); pr = None
    for x in re.finditer(r"(平成)?(\d{2,4})年(\d+)月(\d+)日", t[:900]):
        y = int(x[2]) + (1988 if int(x[2]) < 100 else 0)
        if (y * 12 + int(x[3])) - (fy * 12 + 2 - 12 + 3 * q) in (1, 2) and int(x[4]) < 21: pr = str(dt.date(y, int(x[3]), int(x[4]))); break
    if d and pr and d != pr: pdate.append((fy, q, d, pr))
    i = 4 * fy + q - 1; REL[i] = day(d or pr)
    a = re.search(r"映画興行事業の?(?:[-ー―‐－]\d*[-ー―‐－])?営業収入は、?([\d,]{5,})百万円", t); CUM[i] = num(a[1]) if a else None
    a = re.search(r"映画営業事業の?(?:[-ー―‐－]\d*[-ー―‐－])?営業収入は、?([\d,]{5,})百万円", t); DL[i] = num(a[1]) if a else None
    first = unicodedata.normalize("NFKC", subprocess.run(["pdftotext", "-layout", "-l", "1", "-enc", "UTF-8", str(p), "-"], capture_output=True).stdout.decode("utf8", "replace")); PG[i] = first
    a = re.search(r"映画興行事業の?(?:[-ー―‐－]\d*[-ー―‐－])?(?:営業)?収入は、?([\d,]{5,})百万円(?:\([^)]*\))?を見込", t); LO[(fy + (q == 4), q % 4)] = num(a[1]) if a else None
    a = re.search(r"興行収入は.{0,14}?(\d{4})億(?:(\d)千)?(?:(\d)百)?", t) if q == 4 else None
    if a: NAT[fy - 1] = int(a[1]) + int(a[2] or 0) / 10 + int(a[3] or 0) / 100
    H2 = {(2012, 4): 95000., (2013, 4): 96000., (2014, 4): 99500., (2015, 4): 110500., (2015, 1): 99500., (2013, 1): 95000., (2016, 1): 114300., (2017, 1): 111210., (2018, 1): 135000.}               # read by eye: these tables come out in a mixed order
    k = t.find("連結業績予想(", 300); seg = t[k:k + 800]
    h = re.search(r"第2四半期\(累計\)(\d{2,3},\d{3})", seg) if k > 0 else None
    if h or (fy, q) in H2: H1.append((REL[i], fy + (q == 4), H2.get((fy, q)) or num(h[1])))
for r in rows(D / "review_group.csv"): GRP[4 * int(r["fy_end_feb"]) + int(r["quarter"]) - 1] = float(r["group_revenue_to_date"])       # typed by the reviewer from page 1 of each paper
nog = [(i // 4, i % 4 + 1) for i in GRP if f"{GRP[i]:,.0f}" not in PG[i] or (i + 4 in PG and f"{GRP[i]:,.0f}" not in PG[i + 4])]
bad = [k for k in CUM if CUM[k] is None]
NAT[2011] = NAT[2012] / 1.077                                                                    # from the growth printed for 2012
print("\n2. PAPERS read", len(CUM), "cinema line not found:", bad, "| typed group total not on page 1 of its own paper and of the next year's:", nog or "none")
print("   results date in papers.csv against the date printed on page 1, differences:", pdate or "none")
diff = [(r["fy_end_feb"], r["quarter"]) for r in rows(D / "figures.csv") if CUM[4 * int(r["fy_end_feb"]) + int(r["quarter"]) - 1] != float(r["cinema_cum"])]
print("   study's cinema totals against my reading, differences:", diff or "none")
diff = [(r["fy_end_feb"], r["after_quarter"]) for r in rows(D / "outlook.csv") if r["read_from"] != "slides" and (float(r["cinema"]) if r["cinema"] else None) != LO.get((int(r["fy_end_feb"]), int(r["after_quarter"])))]
print("   study's yearly outlook for the cinema line against my reading, differences:", diff or "none", "| papers that print one:", sum(v is not None for v in LO.values()))
for r in rows(D / "outlook.csv"):
    OUT.append((day(r["release_date"]), int(r["fy_end_feb"]), *[float(r[c]) if r[c] else None for c in ("cinema", "dist", "total")]))
OUT += [(day("2014-10-07"), 2015, None, None, 197000.0)]; H1 += [(day("2014-10-07"), 2015, 108150.0), (day("2016-09-27"), 2017, 114900.0)]          # the second notice changes the first half only
OUT.sort(key=lambda o: o[:2]); H1.sort(); print("   first-half group outlooks found:", [(str(a), b) for a, b, _ in H1]); print("   national box office years found:", sorted(NAT))
dif = lambda C, i: None if C.get(i) is None else C[i] if i % 4 == 0 else None if C.get(i - 1) is None else C[i] - C[i - 1]
R = {i: dif(CUM, i) for i in CUM if dif(CUM, i)}; G = {i: dif(GRP, i) for i in GRP if dif(GRP, i)}; DR = {i: dif(DL, i) for i in DL if dif(DL, i)}
# ------------------------------------------------------------------ 3. forecasts
VAT = lambda m: 1.05 if m < 2014 * 12 + 3 else 1.08 if m < 2019 * 12 + 9 else 1.10
PR = lambda m: (1800 if m < 2019 * 12 + 5 else 1900 if m < 2023 * 12 + 5 else 2000 if m < 2026 * 12 + 6 else 2100) / VAT(m)
pq = lambda i: mean(*map(PR, Q(i)))
def newest(m, cut): v = [x for x in T.get(m, []) if x[0] <= cut]; return max(v) if v else None
def signal(i, cut, net=True, w=1, n=3):                                                     # w=1 group total, w=3 the first total printed
    s = b = 0
    for m in Q(i)[:n]:
        x = newest(m, cut)
        if not x: return None
        s += x[w] / (VAT(m) if net else 1); b += x[w] / x[w + 1] / (VAT(m - 12) if net else 1)
    return s, b
def forecasts(i, cut):
    f, y, fy = {}, i - 4, i // 4; g = R.__getitem__
    def put(n, fn):
        try: v = fn()
        except (KeyError, TypeError, IndexError, ZeroDivisionError): v = None
        f[n] = v
    for tag, w in (("", 3), ("grp", 1)):
        s = signal(i, cut, w=w); z = signal(i - 1, cut, w=w); u = signal(i, cut, False, w); v = signal(i - 1, cut, False, w); new = lab(Q(i)[0]) == "2015-06"
        f["M" + tag] = g(y) * s[0] / s[1]; f["B1" + tag] = g(y) * u[0] / u[1]
        f["S1" + tag] = g(i - 1) * s[0] / z[0] if z and not new else f["M" + tag]; f["B2" + tag] = g(i - 1) * u[0] / v[0] if v and not new else f["B1" + tag]
    L, Y = g(i - 1), g(y); O = [o for o in OUT if o[1] == fy and o[0] <= cut]; C = [o for o in O if o[2]]; K = [o for o in O if o[4]]; S = [o for o in O if o[3]]; F1 = [h for h in H1 if h[1] == fy and h[0] <= cut]
    left = range(i, 4 * fy + 4); done = lambda X: sum(X[j] for j in range(4 * fy, i)); year = lambda k, X=R: sum(X[4 * k + j] for j in range(4))
    share = lambda n: mean(*[g(i - 4 * j) / year(fy - j) for j in range(1, n + 1)])
    put("L", lambda: L); put("Y", lambda: Y); put("LY", lambda: mean(L, Y)); put("Y2", lambda: mean(Y, g(i - 8))); put("Y3", lambda: mean(Y, g(i - 8), g(i - 12)))
    for n in (3, 4, 6): put(f"A{n}", lambda: mean(*[g(i - j) for j in range(1, n + 1)]))
    put("YG", lambda: Y * L / g(i - 5)); put("YGh", lambda: Y * (1 + L / g(i - 5)) / 2); put("YT", lambda: Y * sum(g(i - j) for j in range(1, 5)) / sum(g(i - j) for j in range(5, 9)))
    for n in (2, 3): put(f"LS{n}", lambda: L * mean(*[g(i - 4 * j) / g(i - 4 * j - 1) for j in range(1, n + 1)]))
    put("A4S", lambda: f["A4"] * 4 * share(2)); put("YA4", lambda: mean(Y, f["A4"])); put("Y2A4", lambda: mean(f["Y2"], f["A4"])); put("Y2LS2", lambda: mean(f["Y2"], f["LS2"]))
    put("O1", lambda: (C[-1][2] - done(R)) * Y / sum(g(j - 4) for j in left)); put("O2", lambda: (C[-1][2] - done(R)) / len(left))
    put("O3", lambda: (C[-1][2] - done(R)) * (Y + g(i - 8)) / sum(g(j - 4) + g(j - 8) for j in left)); put("O4", lambda: Y * C[-1][2] / year(fy - 1))
    put("O5", lambda: (C[0][2] - done(R)) * Y / sum(g(j - 4) for j in left)); put("O6", lambda: (C[-1][2] * K[-1][4] / [k for k in K if k[0] <= C[-1][0]][-1][4] - done(R)) * Y / sum(g(j - 4) for j in left))
    put("O1Y", lambda: mean(f["O1"], Y)); put("O1LS2", lambda: mean(f["O1"], f["LS2"])); put("O1A4", lambda: mean(f["O1"], f["A4"])); put("O4LY", lambda: mean(f["O4"], f["LY"]))
    p = pq(i); past4 = mean(*[pq(j) for j in range(i - 4, i)])
    put("Y+p", lambda: Y * p / pq(y)); put("LY+p", lambda: mean(L * p / pq(i - 1), Y * p / pq(y))); put("Y2+p", lambda: mean(Y * p / pq(y), g(i - 8) * p / pq(i - 8)))
    put("A4+p", lambda: f["A4"] * p / past4); put("A4S+p", lambda: f["A4S"] * p / past4); put("O1+p", lambda: f["O1"] * p / pq(y)); put("LS2+p", lambda: f["LS2"] * p / pq(i - 1))
    old = [n for n in f if n[0] not in "MBS"]
    # ---- the reviewer's list (review_candidates.md)
    put("OS2", lambda: C[-1][2] * share(2)); put("OS3", lambda: C[-1][2] * share(3)); put("OS2LY", lambda: mean(f["OS2"], f["LY"])); put("OS2A4S", lambda: mean(f["OS2"], f["A4S"]))
    put("O1O4", lambda: mean(f["O1"], f["O4"])); put("O1LY", lambda: mean(f["O1"], f["LY"]))
    put("GY", lambda: Y * K[-1][4] / year(fy - 1, G)); put("GR", lambda: Y * (K[-1][4] - done(G)) / sum(G[j - 4] for j in left))
    put("H1", lambda: Y * (F1[-1][2] - (G[i - 1] if i % 4 else 0)) / (G[y] if i % 4 else G[y] + G[y + 1]) if F1 and i % 4 < 2 else f["GR"])
    put("H1b", lambda: f["H1"] if F1 and i % 4 == 1 else f["O4LY"])
    put("SL", lambda: Y * S[-1][3] / year(fy - 1, DR)); put("SLh", lambda: mean(f["SL"], Y))
    pre = 4 * 2020 + i % 4; put("P19", lambda: g(pre) if i > 4 * 2024 + 3 else Y); put("YP19", lambda: mean(f["P19"], Y))
    put("Y4", lambda: mean(*[g(i - 4 * j) for j in range(1, 5)])); put("Y2LY", lambda: mean(f["Y2"], f["LY"])); put("YG2", lambda: Y * mean(L / g(i - 5), g(i - 2) / g(i - 6))); put("YTh", lambda: mean(Y, f["YT"]))
    put("MIX", lambda: mean(L, Y, f["Y2"], f["A4"])); put("O4Y2A4", lambda: mean(f["O4"], f["Y2"], f["A4S"])); put("ALL", lambda: mean(*[f[n] if f[n] else Y for n in old])); put("MED", lambda: st.median([f[n] if f[n] else Y for n in old]))
    put("O4LY+p", lambda: mean(f["O4"] * p / pq(y), f["LY+p"])); put("OS2+p", lambda: f["OS2"] * p / mean(*[pq(j) for j in range(4 * fy - 8, 4 * fy)])); put("Y2A4+p", lambda: mean(f["Y2+p"], f["A4+p"]))
    put("YP19+p", lambda: mean(f["P19"] * p / pq(pre if i > 4 * 2024 + 3 else y), f["Y+p"]))
    c = max(k for k in range(2008, 2027) if REL.get(4 * (k + 1) + 3, dt.date.max) <= cut); put("NB", lambda: Y * mean(NAT[c], NAT[c - 1], NAT[c - 2]) / NAT[c])
    gap = [n for n in f if f[n] is None]
    for n in gap: f[n] = Y
    return f, gap, old
Z, gaps = [], {}
for i in sorted(R):
    if i - 4 not in R or i - 1 not in R: continue
    cut = REL[i] - dt.timedelta(days=5)
    if not signal(i, cut): continue
    f, gap, old = forecasts(i, cut); ms = Q(i); inn = [2020 * 12 <= m < 2024 * 12 for m in ms]
    Z.append(dict(i=i, a=R[i], f=f, kind="in" if all(inn) else "edge" if any(inn) else "ok", base=any(2020 * 12 <= m - 12 < 2024 * 12 for m in ms), third=max(newest(m, cut)[0] for m in ms), y=ms[0] // 12, gap=gap))
C = [z for z in Z if z["kind"] == "ok"]; OWN = [n for n in Z[0]["f"] if n[0] in "MBS" and n not in ("SL", "SLh", "MIX", "MED")]; NEW = [n for n in Z[0]["f"] if n not in OWN + old]
for z in C:
    for n in z["gap"]: gaps[n] = gaps.get(n, 0) + 1
e = lambda z, n: abs(z["f"][n] / z["a"] - 1) * 100; av = lambda S, n: st.mean(e(z, n) for z in S); W = lambda S, a, b: sum(e(z, a) < e(z, b) - 1e-9 for z in S)
def grade(S, a, b, flip=0, wins=None):
    n, w, l = len(S), W(S, a, b) + flip, W(S[-8:], a, b) + flip
    return "too few" if n < 12 else "worth building" if w / n >= .7 and l >= 5 and av(S, a) < av(S, b) else "build with caution" if av(S, a) <= .9 * av(S, b) and w / n >= .5 else "skip"
def show(tag, S, a="M", b=None, pool=None):
    b = b or min(pool or old + NEW, key=lambda n: av(S, n)); print(f"   {tag:58s} n {len(S):2d}  {a} {av(S, a):5.2f}  {b:7s} {av(S, b):5.2f}  won {W(S, a, b):2d} ({100 * W(S, a, b) / len(S):.0f}%), last eight {W(S[-8:], a, b)}: {grade(S, a, b)}"); return b
print("\n3. MAIN SCORE rebuilt (frozen formula, frozen list; SC, D1, D2 and A6+p not rebuilt, all weaker)")
hard = show("38 counted quarters", C, pool=old)
print("   ten closest of the frozen list:", ", ".join(f"{n} {av(C, n):.2f}" for n in sorted(old, key=lambda n: av(C, n))[:10]))
print("   lead from third notice to results, days:", min((REL[z['i']] - z['third']).days for z in C), "to", max((REL[z['i']] - z['third']).days for z in C), "| days left at the cut-off, least:", min((REL[z['i']] - z['third']).days - 5 for z in C))
print("   the same with the group total in place of TOHO Cinemas alone (Dec 2012 to Nov 2013): M %.2f, last-quarter form B2 %.2f (as frozen: %.2f, %.2f)" % (av(C, "Mgrp"), av(C, "B2grp"), av(C, "M"), av(C, "B2")))
print("\n4. FORECASTS THE LIST LACKED (review_candidates.md, committed first)   miss: 38 / 2013-19 / 2024-26 / last 8; our wins of 38, last 8; word if it were the rival")
a, b = [z for z in C if z["y"] < 2020], [z for z in C if z["y"] > 2023]
for n in sorted(NEW, key=lambda n: av(C, n)): print(f"   {n:8s} {av(C, n):6.2f} {av(a, n):6.2f} {av(b, n):6.2f} {av(C[-8:], n):6.2f}   {W(C, 'M', n):2d} {W(C[-8:], 'M', n)}  {grade(C, 'M', n)}{'   fell back to Y in ' + str(gaps[n]) if n in gaps else ''}")
best = show("38 counted, hardest of both lists", C); print("   one win flipped:", grade(C, "M", best, -1), "| words over all", len(old + NEW), "forecasts without takings:", {x: sum(grade(C, "M", n) == x for n in old + NEW) for x in {grade(C, "M", n) for n in old + NEW}})
print("   fewest wins against any of them:", min((W(C, "M", n), n) for n in old + NEW), "| fewest in the last eight:", min((W(C[-8:], "M", n), n) for n in old + NEW))
for n in ("A4S", "A4S+p"): print(f"   if {n} were the rival: won {W(C, 'M', n)} of 38, last eight {W(C[-8:], 'M', n)}: {grade(C, 'M', n)} | the last-quarter form against it: {W(C, 'B2', n)}, last eight {W(C[-8:], 'B2', n)}: {grade(C, 'B2', n)}")
import itertools
pr = min(itertools.combinations(old + NEW, 2), key=lambda p: st.mean(abs(mean(z["f"][p[0]], z["f"][p[1]]) / z["a"] - 1) for z in C)); em = lambda z: abs(mean(z["f"][pr[0]], z["f"][pr[1]]) / z["a"] - 1) * 100
print(f"   stress test, best average of two picked with hindsight: {pr} {st.mean(map(em, C)):.2f}, our wins {sum(e(z, 'M') < em(z) for z in C)}, last eight {sum(e(z, 'M') < em(z) for z in C[-8:])}")
print("\n5. STRICTER COUNTING (hardest forecast chosen again each time)")
strict = [z for z in C if not z["base"]]
show("no own or year-ago month in 2020-2023", strict); show("with the two straddling quarters", [z for z in Z if z["kind"] != "in"]); show("every quarter with notices, pandemic included", Z)
show("2013-2019 alone", a); show("from March 2024 alone", b); show("from March 2025 alone", [z for z in b if z["i"] > 4 * 2025 + 3])
top = sorted(C, key=lambda z: e(z, best) - e(z, "M"))[-2:]; show("without our two best quarters (" + ", ".join(nm(z["i"]) for z in top) + ")", [z for z in C if z not in top], b=best)
w = {grade([z for z in C if z is not x], "M", min(old + NEW, key=lambda n: av([z for z in C if z is not x], n))) for x in C}; print("   any one quarter left out:", w)
lose = [nm(z["i"]) for z in C if e(z, "M") >= e(z, best)]; print("   quarters lost against", best + ":", ", ".join(lose))
r8 = [z for z in C if 4 * 2025 <= z["i"] <= 4 * 2025 + 3]; print("   March 2024 to February 2025, signed miss of M:", " ".join(f"{(z['f']['M'] / z['a'] - 1) * 100:+.1f}" for z in r8), "| of the last-quarter form B2:", " ".join(f"{(z['f']['B2'] / z['a'] - 1) * 100:+.1f}" for z in r8))
print("\n6. WHICH FORM TO USE (second grade; forms that use the notices)")
for n in ("M", "B1", "S1", "B2", "S1grp", "B2grp"): print(f"   {n:6s} miss {av(C, n):.2f} / 2013-19 {av(a, n):.2f} / 2024-26 {av(b, n):.2f} / last 8 {av(C[-8:], n):.2f} | worst {max(e(z, n) for z in C):.1f} | wins against {best} {W(C, n, best)}, last eight {W(C[-8:], n, best)}")
print("   M against B2:", W(C, "M", "B2"), "of 38, last eight", W(C[-8:], "M", "B2"), "->", grade(C, "M", "B2"), "| 2013-19:", W(a, "M", "B2"), "of", len(a), "| without Mar 2024-Feb 2025: M %.2f B2 %.2f" % tuple(av([z for z in C if z not in r8], n) for n in ("M", "B2")))
print("\n7. HOW MUCH IS BOOKKEEPING")
rt = {z["i"]: z["a"] / signal(z["i"], REL[z["i"]])[0] for z in Z}; ch = [abs(rt[z["i"]] / rt[z["i"] - 1] - 1) * 100 for z in C if z["i"] - 1 in rt]
print("   revenue is not in the notices; revenue / takings without tax: %.2f to %.2f; middle change from one quarter to the next %.1f%%, revenue itself %.1f%%" % (min(rt[z["i"]] for z in C), max(rt[z["i"]] for z in C), st.median(ch), st.median(abs(z["a"] / R[z["i"] - 1] - 1) * 100 for z in C)))
gm = [R[z["i"]] / R[z["i"] - 4] - 1 for z in C]; gs = [signal(z["i"], REL[z["i"]])[0] / signal(z["i"], REL[z["i"]])[1] - 1 for z in C]; print("   share of the ups and downs on the year explained by takings growth (squared correlation): %.3f" % st.correlation(gm, gs) ** 2)
live = [newest(m, dt.date(2027, 1, 9)) for m in Q(4 * 2027 + 2)]; old1 = min(T[2026 * 12 + 9])
print("   live quarter, September to November 2026: with October as first printed instead of corrected, takings come out %.1f%% too high" % ((sum(x[1] for x in live) - live[1][1] + old1[1]) / sum(x[1] for x in live) * 100 - 100))

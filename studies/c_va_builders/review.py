"""Independent review of c_va_builders. Written from the wording of frozen_choices.json; imports nothing from score.py or make_va.py.
Loans are read again from the raw files. Run: python -X utf8 review.py > out_review.txt"""
import csv, datetime as dt, email.utils as eu, math, pathlib, re, warnings
import openpyxl, pdfplumber
warnings.filterwarnings("ignore"); H = pathlib.Path(__file__).parent; S = H.parent
T = lambda f: list(csv.DictReader(open(f, encoding="utf8"))); D = dt.date.fromisoformat
BS = ("NVR", "MHO", "CCS", "PHM", "DHI", "TMHC")
def arm(n):
    n = re.sub(r"\s+", " ", n.upper()).strip()
    for k, s in (("NVR", "NVR MORTGAGE"), ("MHO", "MI FINANCIAL"), ("MHO", "M/I FINANCIAL"), ("CCS", "INSPIRE HOME LOANS"), ("PHM", "PULTE MORTGAGE"), ("DHI", "DHI MORTGAGE"), ("TMHC", "TAYLOR MORRISON HOME FUNDING")):
        if n.startswith(s): return k, n
    return None, n
# ---------- 1. loans, from the raw files
raw, listed = {}, {}
for f in sorted((H / "data/va").iterdir()):
    d = dict.fromkeys(BS, None); names = []
    if f.suffix == ".xlsx":
        wb = openpyxl.load_workbook(f, data_only=True); ws = [w for w in wb if w.sheet_state == "visible" and w.title.strip() == "Purchase"]; assert len(ws) == 1
        R = [r for r in ws[0].iter_rows(values_only=True)]; h = next(r for r in R if any(str(c).strip().startswith("Loans Guaranteed") for c in r)); c = [str(x).strip() for x in h]
        ln, lc = c.index("Lender Name"), c.index("Loans Guaranteed"); rows = [(str(r[ln]), int(r[lc])) for r in R if r[ln] and isinstance(r[lc], (int, float))]
    else:
        rows = []
        with pdfplumber.open(f) as p:
            for pg in p.pages:
                W = pg.extract_words()
                for a in W:
                    if a["text"].upper() not in ("NVR", "MI", "M/I", "INSPIRE", "PULTE", "DHI", "TAYLOR"): continue
                    L = [w["text"] for w in sorted((w for w in W if abs(w["top"] + w["bottom"] - a["top"] - a["bottom"]) < 5), key=lambda w: w["x0"])]
                    i = next(i for i, x in enumerate(L) if x == a["text"]); j = next(j for j, x in enumerate(L) if "$" in x or "%" in x)
                    rows.append((" ".join(L[i:j]), int(L[j - 1].replace(",", ""))))      # the count is the last number before the first % or $
    for n, v in rows:
        k, n = arm(n)
        if k: d[k] = (d[k] or 0) + v; names.append((n, v))
    raw[f.stem] = d; listed[f.stem] = names
diff = [(r["period"], b) for r in T(H / "va_counts.csv") for b in BS if (int(r[b]) if r[b] else None) != raw[r["period"]][b]]
print(f"1. Loans: {len(raw)} files read again, {sum(v is not None for d in raw.values() for v in d.values())} counts; different from va_counts.csv: {diff}")
print("   smaller NVR name (NVR Mortgage Finance) by file, to 2017:", {p: sum(v for n, v in listed[p] if n.startswith("NVR MORTGAGE FINANCE")) for p in listed if p < "2018"})
wb = openpyxl.load_workbook(H / "data/check/2017_total.xlsx", data_only=True); tot = {}
for r in wb["Purchase"].iter_rows(values_only=True):
    if r[0]:
        k, n = arm(str(r[0]))
        if k: tot[k] = tot.get(k, 0) + int(r[2])
FY17 = ("2016Q4", "2017Q1", "2017Q2", "2017Q3")
print("   year to September 2017: the department's own year file less the four quarter files:", {b: tot[b] - sum(raw[q][b] or 0 for q in FY17) for b in ("NVR", "MHO", "PHM", "DHI")})
posted = {}
for r in T(H / "requests_log.csv"):
    if r["saved_as"].startswith("data/va/"): posted[pathlib.Path(r["saved_as"]).stem] = eu.parsedate_to_datetime(r["last_modified"]).date()
# ---------- 2. inputs
n = lambda q: int(q[:4]) * 4 + int(q[-1]) - 1; q_ = lambda i: f"{i // 4}Q{i % 4 + 1}"
Y, BL, RES = {}, {}, {}
for r in T(H / "closings.csv"): k = r["builder"], n(r["quarter"]); Y[k] = int(r["closings"]); RES[k] = D(r["release_date"]); BL[k] = float(r["backlog_end"]) if r["backlog_end"] else None
import html
bad = []
for f in sorted((S / "c_dr_horton/data/releases").glob("dhi_*exhibit991.htm")):
    d = f.name[4:14]
    if d < "2016" or "2020-02" < d < "2023": continue
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", open(f, encoding="utf8", errors="replace").read()))); k = [k for k in Y if k[0] == "DHI" and (RES[k] == D(d) or (d == "2018-11-08" and k[1] == n("2018Q3")))][0]
    if not re.search(rf"[Hh]omes closed [^.]{{0,60}}{Y[k]:,} homes", t) or (BL[k] and f"{int(BL[k]):,}" not in t): bad.append(d)
print("2. D.R. Horton: closings (in a sentence) and backlog found in each saved release, except:", bad)
G = {(r["builder"], n(r["for_quarter"]), r["kind"]): (float(r["low"]), float(r["high"])) for r in T(H / "guidance.csv")}
CEN = {(n(r["quarter"]), int(r["months_in_print"])): (float(r["completions_k"]), D(r["release_date"])) for r in T(S / "c_nvr/census.csv")}
def two(q): return [f"{q[:4]}-{3 * int(q[-1]) - 2 + k:02d}" for k in range(3)]
def ln(b, i, short, L):
    q = q_(i)
    if q in L and not (short and all(m in L for m in two(q))): return (L[q][b], [q]) if not short else (None, [])
    m = two(q)[:2 if short else 3]
    return (sum(L[x][b] for x in m), m) if all(x in L and L[x][b] is not None for x in m) else (None, [])
def fc(b, i, lag=.2, lag2=.3, drift=.05, sg=.03, su=.07, shift=None, base="four", L=raw, free=False, uselast=False, w=None, cen=CEN):
    c = lambda k: Y.get((b, i - k))
    if any(c(k) is None for k in range(1, 6)) or (i < n("2020Q1") and b not in ("NVR", "DHI")): return None
    o = {"last quarter": c(1), "year ago": c(4), "growth": c(4) * c(1) / c(5), "half and half": (c(4) + c(1)) / 2}
    x, y, z = BL.get((b, i - 1)), BL.get((b, i - 5)), BL.get((b, i - 2))
    o["backlog, year-ago share"] = x * c(4) / y if x and y else o["growth"]; o["backlog, last share"] = x * c(1) / z if x and z else o["growth"]
    o["backlog and growth"] = (o["backlog, year-ago share"] + o["growth"]) / 2; g = None
    if (b, i, "q") in G: g = G[b, i, "q"]
    elif (b, i, "conv") in G and x: g = tuple(x * s for s in G[b, i, "conv"])
    elif (b, i, "fy") in G and i % 4 == (2 if b == "DHI" else 3): d = c(1) + c(2) + c(3); g = tuple(s - d for s in G[b, i, "fy"])
    B = o["start"] = sum(g) / 2 if g else o["backlog and growth"]
    if g: o["guidance middle"], o["guidance top"] = sum(g) / 2, g[1]
    o["start, yearly forecast spread"] = B
    if (b, i, "fy") in G and not g:
        k = (i - (3 if b == "DHI" else 4)) % 4; left = [Y.get((b, i - 4 + j)) for j in range(4 - k)]; done = sum(c(j) for j in range(1, k + 1))      # k quarters of the business year are done
        if all(left): o["start, yearly forecast spread"] = (sum(G[b, i, "fy"]) / 2 - done) * c(4) / sum(left)
    r = RES.get((b, i)); ok = {}
    def loans(short):
        a = [ln(b, i - k, short, L) for k in range(5)]
        if any(v[0] is None for v in a): return None
        fs = [m for v in a for m in v[1]]; fl = [m for k in range(1, 5) for m in ln(b, i - k, False, L)[1]]
        good = r is not None and (r - max(posted[m] for m in fs + fl)).days >= 5
        la = lag2 if short else lag; v, s = a[0][0], sum(t[0] for t in a[1:])
        E = sum((1 - la) * c(k) + la * c(k + 1) for k in range(1, 5))
        if base == "four": im = (v * E / s - la * c(1)) / (1 - la); s2 = 1 / v + 1 / s
        else: im = c(4) * v / a[4][0]; s2 = 1 / v + 1 / a[4][0]
        return im, s2 / (1 - la) ** 2 + drift ** 2, good, v / a[4][0] - 1
    F, P = loans(False), loans(True)
    if F is None: return None
    u, ok, m = (F, F[2], 3)
    u = F
    if not F[2] and P and P[2]: u, ok, m = P, True, 2
    if free: ok = r is not None
    sp = sg if g else su; ww = sp ** 2 / (sp ** 2 + u[1]) if w is None else w
    mix = lambda t, w=ww: B * (t / B) ** w
    k = 2 if (i, 2) in cen and (i - 4, 2) in cen else 1; cg = cen[i, k][0] / cen[i - 4, k][0]
    o["national growth"] = c(4) * cg; o["national in the formula"] = mix(c(4) * cg); o["(control) year ago in the formula"] = mix(c(4))
    return dict(b=b, i=i, y=Y.get((b, i)), o=o, f=mix(u[0]), im=u[0], w=ww, g=bool(g), ok=ok, m=m, natok=r and (r - CEN[i, k][1]).days >= 5, lg=u[3])
def pool(**k):
    R = [x for i in range(n("2017Q1"), n("2026Q3") + 1) for b in BS if not n("2020Q1") <= i <= n("2023Q4") for x in [fc(b, i, **k)] if x and x["y"]]
    return [r for r in R if r["ok"]], [r for r in R if not r["ok"]]
e = lambda p, r: abs(p / r["y"] - 1); mean = lambda v: sum(v) / len(v)
def hard(R): ks = [k for k in R[0]["o"] if k[0] != "(" and all(k in r["o"] for r in R)]; return min(ks, key=lambda k: mean([e(r["o"][k], r) for r in R]))
def line(t, R, h=None):
    h = h or hard(R); a, b = mean([e(r["f"], r) for r in R]), mean([e(r["o"][h], r) for r in R]); s = mean([e(r["o"]["start"], r) for r in R])
    ds = sorted({r["i"] for r in R}); L8 = [r for r in R if r["i"] in ds[-8:]]; w = lambda Q, h: sum(e(r["f"], r) < e(r["o"][h], r) for r in Q)
    da = [mean([e(r["f"], r) for r in R if r["i"] == d]) for d in ds]; db = [mean([e(r["o"][h], r) for r in R if r["i"] == d]) for d in ds]
    v = "SKIP" if not ((a <= .9 * b and w(R, h) >= len(R) / 2 and mean(da) <= .9 * mean(db)) or (w(R, h) >= .7 * len(R) and a < b)) else "** better than skip **"
    print(f"   {t:47s} n {len(R):2d} ours {a:.2%} | {h:23s} {b:.2%} won {w(R, h):2d} last8 {w(L8, h)}/{len(L8)} | start {s:.2%} won {w(R, 'start'):2d} | by date {mean(da):.2%} v {mean(db):.2%} won {sum(x < y for x, y in zip(da, db))}/{len(ds)}, last8 {sum(x < y for x, y in zip(da[-8:], db[-8:]))} {v}")
C, X = pool()
print("\n3. The score, rebuilt"); line("counted", C); line("counted, against the starting point", C, "start"); line("with guidance", [r for r in C if r["g"]]); line("without guidance", [r for r in C if not r["g"]])
line("left out (late files)", X); line("counted and left out", C + X)
for k in sorted((k for k in C[0]["o"] if all(k in r["o"] for r in C)), key=lambda k: mean([e(r["o"][k], r) for r in C])): print(f"      {k:36s} {mean([e(r['o'][k], r) for r in C]):.2%}")
F = {(r["builder"], r["quarter"]): r for r in T(H / "forecasts.csv")}
print("   forecasts more than 1 home from forecasts.csv:", [(r["b"], q_(r["i"])) for r in C + X if abs(r["f"] - float(F[r["b"], q_(r["i"])]["MAIN"])) > 1], "| counted flags differ:", sum((F[r["b"], q_(r["i"])]["counted"] == "1") != r["ok"] for r in C + X))
print("   national figure at least 5 days before results:", all(r["natok"] for r in C))
print("\n4. One change at a time (all chosen after the score)")
line("no shrinkage: loans alone", pool(w=1)[0]); 
for w in (.05, .1, .15, .3, .5): line(f"fixed weight {w}", pool(w=w)[0])
for a in (0, .1, .3, .4): line(f"shift of the loan month {a} (two months {min(a + .1, .5):.1f})", pool(lag=a, lag2=min(a + .1, .5))[0])
line("base: same quarter a year ago", pool(base="year")[0])
for d in (0, .1): line(f"drift allowance {d}", pool(drift=d)[0])
for s, t in ((.02, .05), (.05, .1)): line(f"spread of the start {s} and {t}", pool(sg=s, su=t)[0])
for b in BS: line("without " + b, [r for r in C if r["b"] != b])
for d in sorted({r["i"] for r in C}): line("without " + q_(d), [r for r in C if r["i"] != d])
line("D.R. Horton only", [r for r in C if r["b"] == "DHI"]); line("without NVR and M/I", [r for r in C if r["b"] not in ("NVR", "MHO")])
line("three full months only", [r for r in C if r["m"] == 3])
print("\n5. If every file had been on time (all three months, every quarter)")
P0 = dict(posted); posted.update({k: dt.date(2000, 1, 1) for k in posted}); A, _ = pool(); line("all quarters, three months", A); line("2024 to 2026 only", [r for r in A if r["i"] >= n("2024Q1")]); line("2024 only", [r for r in A if n("2024Q1") <= r["i"] <= n("2024Q4")]); posted.update(P0)
print("\n5b. Two changes at once: the best of a small table (information; picked after the score)")
grid = [(mean([e(r["f"], r) for r in P]), hard(P), P, t) for ba in ("four", "year") for dr in (.05, .1, .15) for sg_, su_ in ((.03, .07), (.02, .05)) for t in [f"base {ba}, drift {dr}, spreads {sg_} {su_}"] for P in [pool(base=ba, drift=dr, sg=sg_, su=su_)[0]]]
for a, h, P, t in sorted(grid, key=lambda g: g[0])[:4]: line(t, P)
print("\n6. NVR's smaller name is not in the five oldest files (top 300 lenders only)")
import copy
L2 = copy.deepcopy(raw)
for p in L2:
    if p < "2020": L2[p]["NVR"] = sum(v for m, v in listed[p] if "FINANCE" not in m)
line("before 2020 the main NVR name only", pool(L=L2)[0]); L3 = copy.deepcopy(raw)
for p in ("2015Q4", "2016Q1", "2016Q2", "2016Q3", "2016Q4"): L3[p]["NVR"] += 24
line("24 loans a quarter added to those files", pool(L=L3)[0])
print("\n7. What the hardest rival owes to the national count"); line("against year ago in the same formula, no count", C, "(control) year ago in the formula")
ns = {}; exec(open(S / "c_nvr/make_census.py", encoding="utf8").read().split("rows = []")[0], ns); TB = {}      # only the table reader of the older study
for r in T(S / "c_nvr/census.csv"):
    if "2016" <= r["quarter"] < "2020" or r["quarter"] >= "2024":
        with pdfplumber.open(S / "c_nvr/data/nrc" / r["file"]) as p: TB[n(r["quarter"]), int(r["months_in_print"])] = ns["table"](p.pages[int(r["page_5b"]) - 1], "5b"), float(r["completions_k"])
net = lambda t, y, m: t[y, m][1] - t[y, m][11]                      # one-family homes, US less West
gg, off = {}, []
for (i, k), (t, ck) in TB.items():
    y, m = i // 4, i % 4 * 3 + 1
    if abs(sum(net(t, y, m + j) for j in range(k)) - ck) > .06: off.append(q_(i))
    if (i - 4, k) in TB: old = TB[i - 4, k][0]; gg[i, k] = sum(net(t, y, m + j) for j in range(k)) / sum(net(t if (y - 1, m + j) in t else old, y - 1, m + j) for j in range(k))
kk = lambda i: 2 if (i, 2) in CEN and (i - 4, 2) in CEN else 1; ds = sorted({r["i"] for r in C})
print("   census.csv against the saved releases, sums that differ:", off); print("   yearly growth, first prints on both sides (tester) / year-ago last month as reprinted in the new release:"); print("     ", " ".join(f"{q_(i)}:{CEN[i, kk(i)][0] / CEN[i - 4, kk(i)][0] - 1:+.1%}/{gg[i, kk(i)] - 1:+.1%}" for i in ds))
def again(r): t = r["o"]["year ago"] * gg[r["i"], kk(r["i"])]; B = r["o"]["start"]; return {**r, "o": {**r["o"], "national in the formula": B * (t / B) ** r["w"], "national growth": t}}
line("rival with the reprinted year-ago month", [again(r) for r in C], "national in the formula")
print("\n8. Paired test on dates (one number per date: our miss less the rival's)")
for h in ("national in the formula", "start"):
    ds = sorted({r["i"] for r in C}); v = [mean([e(r["f"], r) - e(r["o"][h], r) for r in C if r["i"] == d]) for d in ds]; m = mean(v); sd = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)); print(f"   against {h}: mean {m:+.2%}, t {m / sd * math.sqrt(len(v)):.1f} on {len(v)} dates")
print("\n9. D.R. Horton cut its July to September 2017 forecast in mid-September (call of 9 November 2017: about 85% of backlog); the test used 88% to 90%")
G["DHI", n("2017Q3"), "conv"] = (.85, .85); C9, X9 = pool(); r = next(r for r in C9 if r["b"] == "DHI" and r["i"] == n("2017Q3")); print(f"   D.R. Horton 2017Q3: homes {r['y']}, start {r['o']['start']:.0f}, ours {r['f']:.0f}")
line("counted, newest forecast used", C9); line("with guidance, newest forecast used", [r for r in C9 if r["g"]]); line("D.R. Horton only, newest forecast used", [r for r in C9 if r["b"] == "DHI"]); line("2017 to 2019, newest forecast used", [r for r in C9 if r["i"] < n("2020Q1")]); line("counted and left out, newest forecast used", C9 + X9)
print("\n10. Other claims in results.md, counted quarters")
hg = [r["y"] / Y[r["b"], r["i"] - 4] - 1 for r in C]; a, b = mean([r["lg"] for r in C]), mean(hg); cv = sum((r["lg"] - a) * (h - b) for r, h in zip(C, hg)); print(f"   loans grew faster than homes {sum(r['lg'] > h for r, h in zip(C, hg))} of {len(C)}; correlation {cv / math.sqrt(sum((r['lg'] - a) ** 2 for r in C) * sum((h - b) ** 2 for h in hg)):.2f}; right side of the start {sum((r['im'] > r['o']['start']) == (r['y'] > r['o']['start']) for r in C)}; average weight {mean([r['w'] for r in C]):.2f}; two months used {sum(r['m'] == 2 for r in C)}; homes above the guidance middle {sum(r['y'] > r['o']['start'] for r in C if r['g'])}")

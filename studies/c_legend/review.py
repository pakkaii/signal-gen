"""Independent review of the Legend Holdings study: own rebuild from the input tables (score.py is not imported), source checks against the saved papers, other rivals, the two 2016-17 choices.
review.py > out_review.txt   Needs the tables in this folder, the ECB file, the title lists and the saved papers in data/ (local only)."""
import csv, datetime as dt, glob, html, io, itertools, json, re, statistics as st, zipfile
from pathlib import Path
H = Path(__file__).resolve().parent; D = dt.date.fromisoformat; ONE = dt.timedelta(1)
rd = lambda f: list(csv.DictReader(open(H / f, encoding="utf-8")))
LV = {r["quarter"]: r for r in rd("lenovo.csv")}; LG = {r["paper"]: r for r in rd("revenue.csv")}; g = lambda p, c: float(LG[p][c]); usd = lambda q: float(LV[q]["revenue_usd_m"])
fx = {}
for r in csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(glob.glob(str(H / "data/eurofxref-hist*.zip"))[0]).open("eurofxref-hist.csv"))):
    if r["CNY"] not in ("N/A", "") and r["USD"] not in ("N/A", ""): d = D(r["Date"]); fx[d] = float(r["CNY"]) / float(r["USD"])
def rate(y, a, b): return st.fmean(v for d, v in fx.items() if d.year == y and a <= d.month <= b)
Q = lambda y, q: f"{y}Q{q}"; RQ = {}
def rq(y, q):
    if (y, q) not in RQ: RQ[y, q] = rate(y, 3 * q - 2, 3 * q)
    return RQ[y, q]
yq = lambda y, q: usd(Q(y, q)) * rq(y, q)
# a half is (year, 1 or 2)
qs = lambda h: (1, 2) if h[1] == 1 else (3, 4)
Y = lambda h: sum(yq(h[0], q) for q in qs(h)); U = lambda h: sum(usd(Q(h[0], q)) for q in qs(h)); RH = lambda h: rate(h[0], 6 * h[1] - 5, 6 * h[1])
nm = lambda h: f"{h[0]}H{h[1]}"; pap = lambda h: f"FY{h[0]}" if h[1] == 2 else f"{h[0]}H1"
new = lambda h: f"{h[0]}H1" if h[1] == 2 else f"FY{h[0] - 1}"          # Legend's newest paper before the results of h
def books(p): y = int(re.search(r"20\d\d", p)[0]); return Y((y, 1)) + (Y((y, 2)) if p[0] == "F" else 0)
def act(h, c): return g(pap(h), c) - (g(f"{h[0]}H1", c) if h[1] == 2 else 0)
fday = lambda h: D(LV[Q(*(h[0], 2 * h[1]))]["release"]) + ONE; rday = lambda h: D(LG[pap(h)]["release"])
REST = {}                                                               # what-if values for the year-ago rest, by half forecast
def yago(h):                                                            # (Lenovo, rest) of the same half a year ago as in print on the forecast date
    y = h[0]; p = f"FY{y - 1}"
    if h[1] == 2: a, b = g(p, "lenovo") - g(f"{y}H1", "lenovo_prior"), g(p, "total") - g(f"{y}H1", "total_prior"); return a, b - a
    q = f"{y - 1}H1"; r = g(q, "total") - g(q, "lenovo")
    if g(p, "new_disc"): o = f"FY{y - 2}"; r *= (g(p, "total_prior") - g(p, "lenovo_prior")) / (g(o, "total") - g(o, "lenovo"))
    return g(q, "lenovo"), REST.get(h, r)
def before(h):
    y = h[0]
    if h[1] == 2: p = f"{y}H1"; return g(p, "lenovo"), g(p, "total") - g(p, "lenovo")
    a, b = yago(h); p = f"FY{y - 1}"; return g(p, "lenovo") - a, g(p, "total") - g(p, "lenovo") - b
def grow(h):
    y = h[0]; p = new(h)
    if h[1] == 2 or g(p, "new_disc"): return g(p, "total") / g(p, "total_prior")
    q = f"{y - 1}H1"; return (g(p, "total") - g(q, "total")) / (g(p, "total_prior") - g(q, "total_prior"))
MAIN = ["form", "F_restlast", "F_yaratio", "F_plain"]; RIV = ["S_yearago", "S_last", "S_growth", "S_fx", "S_lusd", "S_lcny", "S_early", "S_ratio"]
def fc(h):
    a = (h[0] - 1, h[1]); n = new(h); r = g(n, "lenovo") / books(n); la, ra = yago(h); lb, rb = before(h); L = Y(h); e = qs(h)[0]; t = la + ra; s = g(n, "total") / books(n)
    f = dict(actual=act(h, "total"), actual_lenovo=act(h, "lenovo"), actual_rest=act(h, "total") - act(h, "lenovo"), ratio_used=r, lenovo_part=r * L, rest_part=ra, rest_last=rb, lead=(rday(h) - fday(h)).days,
        form=r * L + ra, F_restlast=r * L + rb, F_yaratio=la / Y(a) * L + ra, F_plain=L + ra,
        S_yearago=t, S_last=lb + rb, S_growth=t * grow(h), S_fx=t * RH(h) / RH(a), S_lusd=t * U(h) / U(a), S_lcny=t * L / Y(a), S_early=t * yq(h[0], e) / yq(h[0] - 1, e), S_ratio=L * s)
    f.update(X_mean=(f["S_ratio"] + f["S_lcny"]) / 2, X_avgrest=r * L + (ra + rb) / 2, X_share_last=L * (lb + rb) / Y((h[0], 1) if h[1] == 2 else (h[0] - 1, 2)), X_restgrow=r * L + ra * (g(n, "total") - g(n, "lenovo")) / (g(n, "total_prior") - g(n, "lenovo_prior")), X_restshare=r * L + ra * L / Y(a))
    return f
XR = ["X_mean", "X_avgrest", "X_share_last", "X_restgrow", "X_restshare"]
HS = [(y, k) for y in range(2015, 2027) for k in (1, 2)][1:-1]; P = {h: fc(h) for h in HS}; EXC = {(2016, 2)}
m = lambda c, h, P=P, k=1.: abs(P[h][c] * k / P[h]["actual"] - 1) * 100
out = [h for h in HS if h not in EXC and not 2020 <= h[0] <= 2023]; ok = [h for h in HS if h not in EXC]
V = {"counted": out, "2015 to 2019": [h for h in out if h[0] < 2020], "2024 on": [h for h in out if h[0] > 2023], "last 8": ok[-8:], "last 8 counted": out[-8:], "2020-23": [h for h in ok if h not in out], "first halves": [h for h in out if h[1] == 1], "second halves": [h for h in out if h[1] == 2], "without 2026H1": out[:-1]}
def rec(f, s, k, P=P, sh=1.): return sum(m(f, h, P, sh) < m(s, h, P) for h in k), len(k), st.fmean(m(f, h, P, sh) for h in k), st.fmean(m(s, h, P) for h in k)
show = lambda r: "{}/{} {:.3f} v {:.3f}".format(*r)
print("== 1. REBUILD")
n = bad = 0; big = 0.
for r in rd("periods.csv"):
    h = (int(r["half"][:4]), int(r["half"][5])); assert D(r["forecast"]) == fday(h) and D(r["results"]) == rday(h) and (r["excluded"] == "True") == (h in EXC)
    for c, v in r.items():
        if c in P[h]: n += 1; d = abs(P[h][c] - float(v)) / max(1, abs(float(v))); big = max(big, d); bad += d > 1e-6
print(f"periods.csv: {n} values rebuilt, {bad} differ, largest relative gap {big:.1e}; forecast dates, result dates and exclusions agree in all {len(HS)} halves")
T = (H / "out_first.txt").read_text(encoding="utf-8").split("######## ")[1]; cn = cb = 0; cur = None; lab = {"counted (outside 2020-23)": "counted", "2015 to 2019": "2015 to 2019", "2024 on": "2024 on", "last 8": "last 8", "last 8 counted": "last 8 counted", "2020-23": "2020-23", "first halves, counted": "first halves", "second halves, counted": "second halves"}
for l in T.splitlines():
    if l.startswith("== against"): cur = l.split()[-1]; continue
    k = l[:28].strip()
    if cur and k in lab and "/" in l:
        for f, x in zip(MAIN, re.findall(r"(\d+)/(\d+)\s+([\d.]+) v\s+([\d.]+)", l[28:])):
            w = rec(f, cur, V[lab[k]]); cn += 4; cb += sum((w[0] != int(x[0]), w[1] != int(x[1]), abs(w[2] - float(x[2])) > .0051, abs(w[3] - float(x[3])) > .0051))
print(f"score rows of out_first.txt (first prints): {cn} values compared, {cb} differ")
hard = min(RIV, key=lambda s: rec("form", s, out)[3]); print("hardest on the counted halves:", hard)
print("no look ahead: every input printed on or before the forecast date:", all(D(LG[new(h)]["release"]) < fday(h) and all(D(LV[Q(y, q)]["release"]) < fday(h) for y in (h[0], h[0] - 1) for q in qs(h)) and fday(h) < rday(h) for h in HS), "; months behind the ratio end before the half forecast begins")
print("\n== 2. EVERY ROW, MAIN FORM AGAINST THE EIGHT NAMED RIVALS AND FIVE OF MY OWN (X_, made after the score, information only)")
for k in ("counted", "2015 to 2019", "2024 on", "last 8", "2020-23", "without 2026H1"):
    b = min(RIV, key=lambda s: rec("form", s, V[k])[3]); print(f"{k:16} form {rec('form', b, V[k])[2]:.2f} | lowest named: {b} {show(rec('form', b, V[k]))} | " + ", ".join(f"{s} {rec('form', s, V[k])[0]}/{len(V[k])} v {rec('form', s, V[k])[3]:.2f}" for s in ["S_ratio", "S_lcny", "F_restlast"] + XR))
print("\n== 3. ONE HALF AT A TIME")
L1 = {nm(x): rec("form", hard, [h for h in out if h != x]) for x in out}; print("leaving one out: won", sorted({v[0] for v in L1.values()}), "of 12; miss ratio", *(f"{f((v[2] / v[3], k) for k, v in L1.items())}" for f in (min, max)))
print("smallest number of losses that must turn into wins for half of 13:", 7 - rec("form", hard, out)[0], "; shift of all forecasts:", {f"{s:+.1f}%": show(rec("form", hard, out, sh=1 + s / 100)) for s in (-1, .5, 1, 1.5, 2)})
two = [(a, b) for a, b in itertools.combinations(out, 2) if (lambda r: r[0] * 2 >= r[1] and r[2] <= .9 * r[3])(rec("form", hard, [h for h in out if h not in (a, b)]))]; print("pairs whose removal would give half won and a 10% smaller miss (only 11 left):", [(nm(a), nm(b)) for a, b in two])
print("signed miss, main form:", {nm(h): round((P[h]["form"] / P[h]["actual"] - 1) * 100, 1) for h in out})
print("\n== 4. JULY TO DECEMBER 2016 AND JANUARY TO JUNE 2017")
prop16h1, prop16 = 4462.698, 12207.136                                  # property segment, sales to outside customers, August 2016 paper (page 52); discontinued operations, March 2017 paper
raw = g("2016H1", "total") - g("2016H1", "lenovo"); true = g("2017H1", "total_prior") - g("2017H1", "lenovo_prior")
print("property's part of the rest: 2015", round(10284.277 / (g("FY2015", "total") - g("FY2015", "lenovo")), 2), ", January to June 2016", round(prop16h1 / raw, 2), "(first is what the fixed cut used, second was in print in August 2016)")
B = {"as fixed": None, "no cut": raw, "less the property segment printed in August 2016": raw - prop16h1, "as restated in August 2017 (too late)": true}
whole = g("FY2016", "total") + prop16 - g("2016H1", "total"); print("group with property, year 2016:", round(g("FY2016", "total") + prop16, 3), "; second half:", round(whole, 1), "; its rest", round(whole - act((2016, 2), "lenovo"), 1), "; without property", round(g("FY2016", "total") - g("2017H1", "total_prior") - act((2016, 2), "lenovo"), 1))
for t, b in B.items():
    REST.clear()
    if b is not None: REST[2017, 1] = b
    P2 = {h: fc(h) for h in HS}; print(f"{'':50} side version 'rest at last half' with this base: {show(rec('F_restlast', 'S_ratio', out, P2))}, last 8 {show(rec('F_restlast', 'S_ratio', V['last 8'], P2))}"); R = [f"{t:50} rest {P2[2017, 1]['rest_part']:.0f}, miss {(P2[2017, 1]['form'] / P2[2017, 1]['actual'] - 1) * 100:+.2f}%"]
    for e, a in (("2016H2 out", None), ("in, as subtracted", P[2016, 2]["actual"]), ("in, property in both", whole)):
        k = sorted(out + [(2016, 2)]) if a else out; P3 = {h: dict(v) for h, v in P2.items()}
        if a: P3[2016, 2]["actual"] = a
        s = min(RIV, key=lambda s: rec("form", s, k, P3)[3]); w = rec("form", s, k, P3); R.append(f"{e}: {s} {show(w)} {'SKIP' if not (w[0] * 2 >= w[1] and w[2] <= .9 * w[3]) else 'NOT SKIP'}")
    print(" | ".join(R))
REST.clear()
print("\n== 5. LENOVO, RATES, NEXT HALF")
FYT = {int(a): float(b) for a, b in re.findall(r"(20\d\d): ([\d.]+)", re.search(r"FYT = \{(.*?)\}", (H / "checks.py").read_text(encoding="utf-8"))[1])}
print("four quarters less year total typed in checks.py, US$ m, largest:", max(abs(sum(usd(q) for q in (Q(y - 1, 2), Q(y - 1, 3), Q(y - 1, 4), Q(y, 1))) - t) for y, t in FYT.items()))
print("Lenovo line in Legend's papers over dollars x ECB rate:", {p: round(g(p, "lenovo") / books(p), 4) for p in LG if p != "FY2014"})
r = g("2026H1", "lenovo") / books("2026H1"); a, b = yago((2026, 2)); print("next half: July to September", round(r * yq(2026, 3) / 1000, 1), "bn; per US$1bn", round(r * rq(2026, 4), 2), "bn, rates to", max(fx), "; rest a year ago", round(b / 1000, 1), "bn")
nine = 221094.367; w = 2 * (nine - g("2015H1", "total")); print("nine-month paper of 2015: twice the third quarter", round((w / P[2015, 2]["actual"] - 1) * 100, 2), "%")
pr = [(p, q) for p in LG for q in LG if (p[:2] == q[:2] == "FY" and int(p[2:]) == int(q[2:]) + 1) or (p[4:] == q[4:] == "H1" and int(p[:4]) == int(q[:4]) + 1)]; print("year-ago columns against first prints:", len(pr), "pairs; differ:", [(p, c) for p, q in pr for c in ("total", "lenovo") if abs(g(p, c + "_prior") - g(q, c)) > .0006])
print("Joyvio (17,414) and Levima (5,483) in the rest of the group, January to June 2026:", round((17413.849 + 5483.309) / P[2026, 1]["actual_rest"], 2)); print("January-to-March values in whole US$ millions (worked out from rounded figures):", sum(usd(q) == round(usd(q)) for q in LV if q[4:] == "Q1"), "of", sum(q[4:] == "Q1" for q in LV))
print("\n== 6. SAVED DOCUMENTS")
import pypdfium2 as pdfium
num = lambda s: [int(x.replace(",", "")) / 1000 for x in re.findall(r"\d{1,3}(?:,\d{3})+", s)]
docs = {("https://www1.hkexnews.hk" + r["link"]): r for r in rd("documents.csv")}; cnt = miss = 0
for p, r in LG.items():
    f = H / "data" / docs[r["link"]]["file"]; pg = [int(x) for x in r["pages"].split(", ")]; d = pdfium.PdfDocument(f); tx = [" ".join(d[i - 1].get_textpage().get_text_range().split()) for i in pg]
    t = num(re.search(r"Total revenue (?:\d{1,2} )?((?:[\d,]{7,} ?)+)", tx[0])[1])
    if p == "FY2014": got = [t[2], t[1], num(re.search(r"Sales to external customers ([\d,]+)", tx[1])[1])[0], num(re.search(r"IT 211,635,843 93.7% ([\d,]+)", tx[2])[1])[0]]
    else: got = t[:2] + [num(re.search(r"external customers ([\d,]+)", x)[1])[0] for x in tx[1:]]
    want = [g(p, c) for c in ("total", "total_prior", "lenovo", "lenovo_prior")]; z = [abs(a - b) > .0006 for a, b in zip(got, want)]; cnt += 4; miss += sum(z)
    if any(z): print("differs", p, got, want)
print(f"revenue.csv against my own reading of the {len(LG)} papers: {cnt} values, {miss} differ")
def titles(f): return {("https://www1.hkexnews.hk" + x["FILE_LINK"]): (x["DATE_TIME"], html.unescape(x["TITLE"])) for x in json.loads(json.load(open(H / "data" / f, encoding="utf-8"))["result"])}
TL, TV = titles("list_legend.json"), titles("list_lenovo.json"); iso = lambda s: (f"{s[6:10]}-{s[3:5]}-{s[:2]}", s[11:]); c = b = 0
for r in LG.values(): c += 1; b += iso(TL[r["link"]][0]) != (r["release"], r["time_hk"])
for r in LV.values(): c += 1; b += iso(TV[r["notice_link"]][0]) != (r["release"], r["time_hk"])
gap = []; 
for r in rd("timing.csv"):
    x = iso(TL[r["legend_notice_of_it"]][0]); c += 1; b += x != (r["lenovo_date"], r["legend_notice_of_it_time_hk"]); mn = lambda s: int(s[:2]) * 60 + int(s[3:]); gap.append(mn(x[1]) - mn(r["lenovo_time_hk"]))
print(f"dates and times against the exchange's title lists: {c} checked, {b} differ; Legend's own notice of Lenovo's results {min(gap)} to {max(gap)} minutes after Lenovo's")
ld = sorted(P[h]["lead"] for h in out); print("lead, counted:", ld, "middle", st.median(ld), "; first halves", sorted(P[h]["lead"] for h in out if h[1] == 1), "; second", sorted(P[h]["lead"] for h in out if h[1] == 2))
print("papers with the words 'discontinued operation' in the income statement text:", [p for p, r in LG.items() if p != "FY2014" and re.search(r"from discontinued operations", (H / "data/txt" / f"results_{Path(docs[r['link']]['file']).stem}.txt").read_text(encoding="utf-8"), re.I)])
tx = " ".join(" ".join(p.get_textpage().get_text_range() for p in pdfium.PdfDocument(glob.glob(str(H / "data/lenovo_notice/*.pdf"))[0])).split()); print("Lenovo's dollars in the one saved notice (August 2026):", re.search(r"Revenue ([\d,]+ [\d,]+)", tx)[1], "against", usd("2026Q2"), usd("2025Q2"))
t16 = " ".join(pdfium.PdfDocument(H / "data" / docs[LG["FY2016"]["link"]]["file"])[1].get_textpage().get_text_range().split()); print("page 2 of the paper for 2016:", re.search(r"Revenue [\d,]+ [\d,]+", t16)[0], "; Discontinued operations", re.search(r"Discontinued operations ([\d,]+)", t16)[1])
al = [f for f in glob.glob(str(H / "data/txt/alerts_*.txt")) if re.search("revenue", open(f, encoding="utf-8").read(), re.I)]; print("profit alerts:", len(glob.glob(str(H / "data/alerts/*.pdf"))), ", with the word revenue:", len(al))
sub = [t for d, t in TL.values() if re.search(r"(Report for the|Quarter Report).*", t) and re.search("Joyvio|Levima", t)]; print("notices on HKEXnews of quarterly reports of Joyvio and Levima:", len(sub))

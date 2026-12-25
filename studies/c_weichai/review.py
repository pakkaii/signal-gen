"""Independent review of the Weichai Power study: own rebuild from the input tables (score.py is not imported), source checks, harder rivals.
review.py > out_review.txt   Needs the tables in this folder, the ECB file and the saved papers in data/ (local only)."""
import csv, glob, io, json, re, statistics as st, zipfile, datetime as dt
from pathlib import Path
H = Path(__file__).resolve().parent
rd = lambda f: list(csv.DictReader(open(H / f, encoding="utf-8")))
D = dt.date.fromisoformat
kion = {r["quarter"]: r for r in rd("kion.csv")}; seg = {r["period"]: r for r in rd("segment.csv")}; grp = {r["period"]: r for r in rd("group.csv")}; gd = rd("guidance.csv")
kv = {q: float(r["revenue"]) for q, r in kion.items()}
fx = {"CNY": {}, "USD": {}}
z = zipfile.ZipFile(glob.glob(str(H / "data/eurofxref-hist*.zip"))[0])
for r in csv.DictReader(io.TextIOWrapper(z.open("eurofxref-hist.csv"))):
    for c in fx:
        if r[c] not in ("N/A", ""): fx[c].setdefault((int(r["Date"][:4]), int(r["Date"][5:7])), []).append(float(r[c]))
def avg(c, y, a, b): return st.fmean([x for m in range(a, b + 1) for x in fx[c].get((y, m), [])])
# a half is (year, 1 or 2)
prev = lambda h: (h[0], 1) if h[1] == 2 else (h[0] - 1, 2)
ya = lambda h: (h[0] - 1, h[1])
nm = lambda h: f"{h[0]}H{h[1]}"
E = lambda h: kv[f"{h[0]}Q{2 * h[1] - 1}"] + kv[f"{h[0]}Q{2 * h[1]}"]
R6 = lambda h, c="CNY": avg(c, h[0], 6 * h[1] - 5, 6 * h[1])
RY = lambda y: avg("CNY", y, 1, 12)
paper = lambda h: f"{h[0]}H1" if h[1] == 1 else f"FY{h[0]}"
printed = lambda h: float(seg[paper(h)]["value"])
S = lambda h: printed(h) - (printed((h[0], 1)) if h[1] == 2 and h[0] > 2014 else 0)
def book(h):                                   # KION in yuan on the basis of the paper that covers h
    if h == (2014, 2): return E(h) * R6(h)
    return E(h) * R6(h) if h[1] == 1 else (E((h[0], 1)) + E(h)) * RY(h[0])
ratio = lambda h: printed(h) / book(h)
fday = lambda h: D(kion[f"{h[0]}Q{2 * h[1]}"]["release"]); rday = lambda h: D(seg[paper(h)]["release"])
DEM = 1796 / 12
def dm(h): return 0 if h < (2016, 2) else 2 if h == (2016, 2) else 6
def gapE(b, h): return DEM * (dm(h) - dm(b)) / R6(h, "USD")   # Dematic months missing from base half b, EUR million
def base(b, h):
    s = E(b) * R6(b) * ratio((2014, 2)) if b == (2014, 1) else S(b)
    return s + gapE(b, h) * R6(h)
def qg(h):                                     # KION growth in the early quarter
    k = 1 if h[1] == 1 else 3; q, p = f"{h[0]}Q{k}", f"{h[0] - 1}Q{k}"
    b = float(kion[q]["prior"]) if kion[q]["prior"] else kv[p]; y = h[0]
    miss = 3 if (y == 2017) else 0             # Q1 and Q3 2017 against Q1 and Q3 2016
    return kv[q] / (b + DEM * miss / avg("USD", y, 3 * k - 2, 3 * k))
def newest(kind, h, strict=True):
    g = [r for r in gd if r["kind"] == kind and int(r["year"]) == h[0] and D(r["date"]) < fday(h)]
    return max(g, key=lambda r: r["date"]) if g else None
def h1share(y):                                # last year's first-half share for year y, like for like
    b1, b2 = (y - 1, 1), (y - 1, 2); a = E(b1) + DEM * (dm((y, 1)) - dm(b1)) / R6((y, 1), "USD"); b = E(b2) + DEM * (dm((y, 1)) - dm(b2)) / R6((y, 1), "USD"); return a / (a + b)
def gmid(h):                                   # guidance (low, middle, high) turned into the half, EUR million
    g = newest("kion", h)
    if not g: return None
    lo, hi = float(g["low"]), float(g["high"]); add = DEM * 2 / avg("USD", 2016, 7, 12) if g["excludes_dematic"] == "1" and h[1] == 2 else 0
    return [(x + add - E((h[0], 1))) if h[1] == 2 else x * h1share(h[0]) for x in (lo, (lo + hi) / 2, hi)]
def guide(h):
    g = gmid(h)
    if g: return g[1] * R6(h) * ratio(prev(h))
    b = newest("weichai_kion", h)
    if b: m = float(b["low"]); return m - S(prev(h)) if h[1] == 2 else m * h1share(h[0])
RIV = ["S_last", "S_yearago", "S_growth", "S_fx", "S_kq", "S_kqfx", "S_guid"]
def fA(h):
    p, y = prev(h), ya(h); f = {"actual": S(h)}; assert rday(p) <= fday(h) < rday(h)
    f["form"] = ratio(p) * book(h) - (printed(p) if h[1] == 2 else 0)
    f["F_half"] = E(h) * R6(h) * S(p) / (E(p) * R6(p)); f["F_yearago"] = E(h) * R6(h) * (S(y) / (E(y) * R6(y)) if y > (2014, 1) else ratio((2014, 2))); f["F_plain"] = book(h) - (book(p) if h[1] == 2 else 0)
    f["S_last"] = base(p, h); f["S_yearago"] = base(y, h); pp = ya(p)
    f["S_growth"] = f["S_yearago"] * (base(p, h) / base(pp, h) if h > (2015, 1) else 1)
    k = R6(h) / R6(y); f["S_fx"] = f["S_yearago"] * k; f["S_kq"] = f["S_yearago"] * qg(h); f["S_kqfx"] = f["S_kq"] * k; f["S_guid"] = guide(h); return f
HS = [(y, k) for y in range(2015, 2027) for k in (1, 2) if (y, k) <= (2026, 1)]
A = {h: fA(h) for h in HS}
OUT = [h for h in HS if not 2020 <= h[0] <= 2023]; L8 = HS[-8:]; L8O = OUT[-8:]
err = lambda T, h, c: abs(T[h][c] / T[h]["actual"] - 1) * 100
def rec(T, hs, f, r):
    hs = [h for h in hs if T[h].get(r) is not None]
    return sum(err(T, h, f) < err(T, h, r) for h in hs), len(hs), st.fmean(err(T, h, f) for h in hs), st.fmean(err(T, h, r) for h in hs)
show = lambda x: f"{x[0]}/{x[1]}, {x[2]:.2f} v {x[3]:.2f}"
print("1. REBUILD, FIGURE A")
mine = rd("periods_a.csv"); bad = tot = 0
for r in mine:
    h = (int(r["half"][:4]), int(r["half"][5])); 
    for c in ["actual", "form", "F_half", "F_yearago", "F_plain"] + RIV:
        a, b = A[h][c], r[c]; tot += 1
        if (a is None) != (b == "") or (a is not None and abs(a / float(b) - 1) > 1e-5): bad += 1; print("  differs", r["half"], c, a, b)
    if (rday(h) - fday(h)).days != int(r["lead"]): print("  lead differs", h)
print(f"  {tot} values compared with periods_a.csv: {bad} differ")
print(f"  {'rival':10} {'all 23':>24} {'outside 2020-23':>24} {'last 8':>24} {'last 8 outside':>24}")
for r in RIV: print(f"  {r:10}" + "".join(f"{show(rec(A, x, 'form', r)):>25}" if any(A[h][r] is not None for h in x) else "" for x in (HS, OUT, L8, L8O)))
for f in ("F_half", "F_yearago", "F_plain"): print(f"  {f:10}" + "".join(f"{show(rec(A, x, f, 'S_kqfx')):>25}" for x in (HS, OUT, L8, L8O)), "(side form against S_kqfx)")
ld = [(rday(h) - fday(h)).days for h in HS]; lo = [(rday(h) - fday(h)).days for h in OUT]; print("  lead, days: all", min(ld), st.median(ld), max(ld), "| counted", min(lo), st.median(lo), max(lo))
print("\n2. REBUILD, FIGURE B (group revenue, for information)")
G = lambda h: float(grp[f"{h[0]}H1"]["value"]) if h[1] == 1 else float(grp[f"FY{h[0]}"]["value"]) - float(grp[f"{h[0]}H1"]["value"])
B = {}
for h in HS[1:]:
    y = ya(h); k = 1 if h[1] == 1 else 3; q, qy = f"{h[0]}Q{k}", f"{h[0] - 1}Q{k}"; m = (3 * k - 2, 3 * k); r = ratio(prev(h)); v, pv = float(grp[q]["value"]), float(grp[q]["prior"])
    assert D(grp[q]["release"]) <= fday(h)
    kn = kv[q] * avg("CNY", h[0], *m) * r; ko = (float(kion[q]["prior"]) if kion[q]["prior"] else kv[qy]) * avg("CNY", h[0] - 1, *m) * r
    f = {"actual": G(h), "B_form": A[h]["form"] + (G(y) - S(y)) * (v - kn) / (pv - ko), "B_last": G(prev(h)), "B_yearago": G(y), "B_double": 2 * v, "B_extend": G(y) * v / pv, "B_quarterplus": v + G(y) - (float(grp[qy]["value"]))}
    z2 = prev(ya(h)); f["B_growth"] = G(y) * (G(prev(h)) / G(z2) if z2 >= (2014, 2) else 1)
    g = newest("weichai_group", h); mm = (float(g["low"]) + float(g["high"])) / 2; f["B_budget"] = mm - G(prev(h)) if h[1] == 2 else mm * G(y) / (G(y) + G((y[0], 2))); B[h] = f
bad = tot = 0
for r in rd("periods_b.csv"):
    h = (int(r["half"][:4]), int(r["half"][5]))
    for c, a in B[h].items(): tot += 1; bad += abs(a / float(r[c]) - 1) > 1e-5
print(f"  {tot} values compared with periods_b.csv: {bad} differ")
OB = [h for h in OUT if h in B]
for r in [c for c in B[(2020, 1)] if c.startswith("B_") and c != "B_form"]: print(f"  {r:14}" + "".join(f"{show(rec(B, x, 'B_form', r)):>26}" for x in (list(B), OB, L8)))

print("\n3. SOURCES ON DISK")
LOGI, comp = {}, {}
for f in sorted(glob.glob(str(H / "data/txt/results_*.txt"))):
    t = open(f, encoding="utf-8").read().split("\n"); head = " ".join(t[:60]).upper(); y = int(re.search(r"(?:30 JUNE|31 DECEMBER) (20\d\d)", head)[1]); per = f"{y}H1" if "30 JUNE" in head else f"FY{y}"
    rows = [[float(x.replace(",", "")) / 1e6 for x in re.findall(r"\d{1,3}(?:,\d{3})+\.\d\d", l)] for l in t if l.startswith("Sale to external customers")]
    LOGI[per] = rows[0][-2]; comp[per] = rows[1][-2] if len(rows) > 1 else None
same = [p for p in seg if abs(LOGI[p] - float(seg[p]["value"])) < .006]; print(f"  segment, first print: {len(same)} of {len(seg)} values in segment.csv equal my own reading of the papers")
before = lambda p: f"FY{int(p[2:]) - 1}" if p.startswith("FY") else f"{int(p[:4]) - 1}H1"
chk = [(p, comp[p] - float(seg[before(p)]["value"])) for p in seg if before(p) in seg and comp[p]]
print(f"  same figure as printed a year later: {len(chk)} pairs, largest change RMB {max(abs(d) for _, d in chk):.2f}m, so no restatement of the logistics line and no mixed bases in print")
L = json.load(open(H / "data/list_en.json", encoding="utf-8"))["result"]; L = json.loads(L) if isinstance(L, str) else L; link = {x["FILE_LINK"]: x["DATE_TIME"] for x in L}
ok = 0
for p, r in seg.items():
    d = link[r["link"].replace("https://www1.hkexnews.hk", "")]; ok += d == dt.datetime.strptime(r["release"] + " " + r["time_hk"], "%Y-%m-%d %H:%M").strftime("%d/%m/%Y %H:%M")
print(f"  Weichai's release date and time against the exchange's own list: {ok} of {len(seg)} agree")
READ = {"2018Q1": 1843, "2018Q2": 2031, "2018Q3": 1896, "2018Q4": 2225, "2023Q1": 2781, "2023Q2": 2836, "2023Q3": 2730, "2023Q4": 3086, "2024Q1": 2859, "2024Q2": 2877, "2024Q3": 2699, "2024Q4": 3068, "2025Q1": 2788, "2025Q2": 2708}    # read by the reviewer on KION's slides (Quartr 2342408, 407464, 2041545)
print("  KION quarters read on its slides:", len(READ), "| off by more than rounding:", [q for q, v in READ.items() if abs(kv[q] - v) > .51] or "none"); print("  KION years (annual report 2018): " + ", ".join(f"{y} table {sum(kv[f'{y}Q{i}'] for i in range(1, 5)):.1f} report {v}" for y, v in ((2016, 5587.2), (2017, 7653.6), (2018, 7995.7))))
KAV = {2015: 6.9767, 2020: 7.8729, 2021: 7.6304, 2022: 7.0796, 2023: 7.6584, 2024: 7.7849, 2025: 8.1193}
print("  yearly euro/yuan average, ours (ECB) against KION's annual reports (Bloomberg): " + ", ".join(f"{y} {RY(y):.4f}/{v}" for y, v in KAV.items()))

print("\n4. HARDER SIMPLE FORECASTS, ADDED AFTER THE FACT (none uses KION's figure for the half; all public before KION's results day)")
def early(h): return (E(ya(h)) + gapE(ya(h), h)) * qg(h)                                           # year ago x growth of the early quarter, EUR
def nine(h):                                                                                      # July to December only: nine months x last year's full year over nine months, less the first half
    if h[1] == 1: return early(h)
    y = h[0]; n = lambda a: sum(kv[f"{a}Q{i}"] for i in (1, 2, 3)); add = {2016: (0, 2), 2017: (9, 10)}.get(y, (0, 0)); u = R6(h, "USD")
    return n(y) * (E((y - 1, 1)) + E((y - 1, 2)) + DEM * add[1] / u) / (n(y - 1) + DEM * add[0] / u) - E((y, 1))
def share2(h):                                                                                    # the early quarter over its average share of the half in the last two years
    k = 1 if h[1] == 1 else 3; sh = []
    for i in (1, 2):
        y = h[0] - i
        if y < 2014 or (y, h[1]) == (2016, 2): continue
        sh.append(kv[f"{y}Q{k}"] / E((y, h[1])))
    q = kv[f"{h[0]}Q{k}"]; return q / st.fmean(sh) + (DEM * 2 / R6(h, "USD") if h == (2016, 2) else 0)
def clamp(h):
    e, g = early(h), gmid(h); return min(max(e, g[0]), g[2]) if g else e
def mix(h):
    g = gmid(h); return (early(h) + g[1]) / 2 if g else early(h)
def half(e): return lambda h: e(h) * R6(h) * ratio(prev(h))
def pap(e): return lambda h: e(h) * R6(h) * ratio(prev(h)) if h[1] == 1 else (E((h[0], 1)) + e(h)) * RY(h[0]) * ratio(prev(h)) - printed(prev(h))
NEW = {"early growth, newest ratio": half(early), "early growth, by paper": pap(early), "nine months, newest ratio": half(nine), "nine months, by paper": pap(nine), "two-year share, newest ratio": half(share2), "two-year share, by paper": pap(share2),
       "growth inside range, ratio": half(clamp), "growth inside range, by paper": pap(clamp), "growth+guidance mean, ratio": half(mix), "growth+guidance mean, paper": pap(mix), "guidance only, by paper": lambda h: pap(lambda x: gmid(x)[1])(h) if gmid(h) else None}
def bar(r):
    w, n, a, b = rec(A, OUT, "form", r); full = all(A[h][r] is not None for h in L8); w8, n8, a8, b8 = rec(A, L8 if full else L8O, "form", r)
    return "too few" if n < 12 else "worth building" if w / n >= .7 and w8 >= 5 and a < b else "caution" if a <= .9 * b and w / n >= .5 else "skip"
print(f"  {'':30}{'outside 2020-23':>22}{'last 8':>22}{'2024 on':>22}  bar")
for k, f in NEW.items():
    for h in HS: A[h][k] = f(h)
for k in ["S_kqfx", "S_guid"] + list(NEW): print(f"  {k:30}" + "".join(f"{show(rec(A, x, 'form', k)):>22}" for x in (OUT, L8, OUT[-5:])) + "  " + bar(k))

print("\n5. THE ODD HALF, JULY TO DECEMBER 2018"); h = (2018, 2)
print(f"  forecast {A[h]['form']:,.0f}, actual {S(h):,.0f}, {(A[h]['form'] / S(h) - 1) * 100:+.1f}%; as a full year {ratio((2018, 1)) * book(h):,.0f} against {printed(h):,.0f}, {(ratio((2018, 1)) * book(h) / printed(h) - 1) * 100:+.1f}%, a gap of RMB {ratio((2018, 1)) * book(h) - printed(h):,.0f}m; effect of the rule change on the whole group, as printed: 1,934.6m")
for t, hs in (("without 2018H2", [x for x in OUT if x != h]), ("without 2018H2 and 2019H1/H2 (ratio still settling)", [x for x in OUT if x not in (h, (2019, 1), (2019, 2))])): print(f"  {t}: " + show(rec(A, hs, "form", "S_kqfx")))
print("\n6. HOW CLOSE THE PASS IS"); m = sorted((err(A, x, "S_kqfx") - err(A, x, "form"), nm(x)) for x in OUT); print("  margins, points: " + ", ".join(f"{n} {v:+.2f}" for v, n in m))
print("  last 8, margins: " + ", ".join(f"{nm(x)} {err(A, x, 'S_kqfx') - err(A, x, 'form'):+.2f}" for x in L8))
print("  signed misses of the main form, counted halves (%): " + ", ".join(f"{nm(x)} {(A[x]['form'] / A[x]['actual'] - 1) * 100:+.2f}" for x in OUT))
print("  the ratio-free sum (F_plain) against the main form: closer in", sum(err(A, x, "F_plain") < err(A, x, "form") for x in OUT), "of", len(OUT))
print("\n7. LEFT OUT, OR SHIFTED (main form against S_kqfx)")
for t, hs in (("without the two part-seen halves", [x for x in OUT if x not in ((2025, 1), (2026, 1))]), ("without the three Dematic halves", [x for x in OUT if x not in ((2016, 2), (2017, 1), (2017, 2))]), ("2024 on, against guidance", None)):
    q = rec(A, hs, "form", "S_kqfx") if hs else rec(A, OUT[-5:], "form", "S_guid"); print(f"  {t}: {show(q)} = {q[0] / q[1]:.0%}")
for d in (-1, -.5, .5, 1):
    for h in HS: A[h]["shift"] = A[h]["form"] * (1 + d / 100)
    print(f"  forecast {d:+}%: {show(rec(A, OUT, 'shift', 'S_kqfx'))}; last 8 {show(rec(A, L8, 'shift', 'S_kqfx'))}")
print(f"  January to June 2023, the closest loss: ours {err(A, (2023, 1), 'form'):.4f}%, rival {err(A, (2023, 1), 'S_kqfx'):.4f}%")
X = [x for x in OUT if x != (2018, 2)]; print(f"  no ratio (F_plain) against main form, without 2018H2: {st.fmean(err(A, x, 'F_plain') for x in X):.2f} v {st.fmean(err(A, x, 'form') for x in X):.2f}")

"""make_inputs.py: reads Toho's saved papers and notices (folders of the earlier Toho studies) -> data/figures.csv, takings.csv, cinemas.csv, outlook.csv (kept local).
Prints only checks, never an amount, and never puts takings beside revenue."""
import csv, pathlib, re, sys, unicodedata
from masked import text, plumb
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; V = H.parent / "c_toho_cinema_revenue"; N = H.parent / "c_toho_films/data/distribution"; D = H / "data"
num = lambda s: float(s.replace(",", "")); nf = lambda s: unicodedata.normalize("NFKC", s); flat = lambda s: re.sub(r"\s+", "", nf(s))
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
def save(f, head, rows): csv.writer(open(D / f, "w", newline="", encoding="utf-8")).writerows([head] + rows)
# ---- results papers
old = {(int(r["fy_end_feb"]), int(r["quarter"])): r for r in rd(V / "data/figures.csv")}; F = {}
def rate(s):
    m = re.search(r"([\d.,]+)%(増|減)", s or ""); return None if not m else num(m[1]) * (-1 if m[2] == "減" else 1)
for k, r in sorted(old.items()):
    p = V / "data/tanshin" / f"{k[0]}-{k[1]}.pdf"; t = flat(text(p))
    if "映画営業事業" not in t: t = flat(plumb(p))
    w = re.search(r"映画営業事業の?(?:[-ー―]\d*[-ー―])?営業収(?:入|益)は、?([\d,]+)百万円(?:\((.{0,45}?)\))?(?!を見込)", t)
    c = re.search(r"(?:国内配給収入|映画館への(?:国内)?配給)が([\d,]+)百万円(?:\((.{0,45}?)\))?", t)
    b = re.search(r"変更後の区分に組み替えた前.{0,12}の営業収入は([\d,]+)百万円", t)
    F[k] = (w and num(w[1]), w and rate(w[2]), c and num(c[1]), c and rate(c[2]), b and num(b[1]))
    if not w or num(w[1]) != float(r["dist_cum"]): print("W differs from the cinema study's own reading:", k, "read" if w else "not read")
print("papers", len(F), "| cinema part not printed:", [k for k, v in F.items() if v[2] is None], "| last year regrouped printed:", [k for k, v in F.items() if v[4]])
for what, a, g in (("W", 0, 1), ("D", 2, 3)):
    ok, bad = 0, []
    for (y, q), v in F.items():
        b = F.get((y - 1, q))
        if v[a] is None or b is None or b[a] is None or v[g] is None: continue
        base = v[4] if a == 0 and v[4] else b[a]
        if abs((v[a] / base - 1) * 100 - v[g]) < .06: ok += 1
        else: bad.append((y, q, "last year / first print %.3f" % (v[a] / (1 + v[g] / 100) / base)))
    print(what, "printed growth fits last year's print:", ok, "| else", bad)
print("running totals that fall within a year:", [(k, a) for a in (0, 2) for k, v in F.items() if k[1] > 1 and v[a] and F.get((k[0], k[1] - 1)) and F[k[0], k[1] - 1][a] and v[a] <= F[k[0], k[1] - 1][a]])
save("figures.csv", ["fy_end_feb", "quarter", "release_date", "dist_cum", "cine_cum", "dist_prev_cum"], [[*k, old[k]["release_date"], v[0] or old[k]["dist_cum"], v[2] or "", v[4] or ""] for k, v in F.items()])
# ---- takings of the films
T = [[r["month"], float(r["value_myen"]), r["printed_growth_pct"], r["notice_date"], r["read_from"]] for r in rd(V / "data/dist.csv")]
have = {t[0]: t for t in T}
first = sorted(N.glob("2013-01_*.pdf"))[0]; page = nf(text(first))
rows = [[num(x) for x in re.findall(r"\d{1,3}(?:,\d{3}){2,3}", l)] for l in page.splitlines()]
(D / "notice_2013-01.txt").write_text(page, encoding="utf-8")
extra = D / "takings_2011_2012.csv"           # read from the page image, month by month, checked below
if extra.exists():
    e = {r["month"]: num(r["value_yen"]) / 1e6 for r in rd(extra)}; ondisk = {round(x / 1e6, 3) for l in rows for x in l}
    alltext = {round(num(x) / 1e6, 3) for x in re.findall(r"\d{1,3}(?:,\d{3}){2,3}", nf(plumb(first)))} | ondisk
    print("2011-12 months:", len(e), "| each value found in the notice's own text:", all(round(v, 3) in alltext for v in e.values()))
    for m, v in have.items():                   # growth printed in 2013 against the 2012 value
        y = f"{int(m[:4]) - 1}{m[4:]}"
        if y in e and abs(v[1] / e[y] * 100 - float(v[2])) > .6: print("  growth printed in 2013 does not fit:", m)
    T += [[m, round(v, 3), "", "2013-02-13", "three-year table of the notice of 13 February 2013"] for m, v in e.items()]
odd = []
for m, v in have.items():
    y = f"{int(m[:4]) - 1}{m[4:]}"
    if y in have and float(v[2]) == float(v[2]) and abs(v[1] / have[y][1] * 100 - float(v[2])) > .15: odd.append((m, "base in the growth rate / last year's notice %.3f" % (v[1] / (float(v[2]) / 100) / have[y][1])))
print("film notices", len(have), "| growth rate does not fit last year's notice:", odd)
save("takings.csv", ["month", "value_myen", "printed_growth_pct", "notice_date", "read_from"], sorted(T))
# ---- the cinemas' notice (for two simple forecasts), with the correction of 17 November 2026 left at its own reading: no scored quarter uses it
save("cinemas.csv", ["month", "value_myen", "printed_growth_pct", "notice_date"], [[r["month"], r["value_myen"], r["printed_growth_pct"], r["notice_date"]] for r in rd(V / "data/takings.csv")])
# ---- Toho's yearly outlook: line from the papers and slides, group total also from the early notices
O = [[r["release_date"], int(r["fy_end_feb"]), r["dist"], r["total"], r["read_from"]] for r in rd(V / "data/outlook.csv") if r["read_from"] != "slides"]
hand = D / "outlook_hand.csv"
for r in rd(hand) if hand.exists() else []:   # slides (line outlook for the year to February 2027) and the early notice of October 2014 (group only)
    same = [o for o in O if o[0] == r["release_date"] and o[1] == int(r["fy_end_feb"])]
    if same: same[0][2] = r["dist"] or same[0][2]; same[0][4] += " + " + r["read_from"]
    else: O.append([r["release_date"], int(r["fy_end_feb"]), r["dist"], r["total"], r["read_from"]])
O.sort(key=lambda o: (o[0], o[1]))
print("line outlooks per year:", {y: sum(1 for o in O if o[1] == y and o[2]) for y in sorted({o[1] for o in O})}, "| changed within the year:", [y for y in sorted({o[1] for o in O}) if len({float(o[2]) for o in O if o[1] == y and o[2]}) > 1])
save("outlook.csv", ["release_date", "fy_end_feb", "dist", "total", "read_from"], O)

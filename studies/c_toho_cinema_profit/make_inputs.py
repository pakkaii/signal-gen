"""make_inputs.py: reads the saved results papers of ../c_toho_cinema_revenue -> data/profit.csv, data/guide.csv (kept local).
Prints only checks (what was read; does it agree with the growth rate printed beside it). Never an amount."""
import csv, pathlib, re, sys, unicodedata
from masked import text, plumb
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; V = H.parent / "c_toho_cinema_revenue"; C = H / "data/text"; C.mkdir(parents=True, exist_ok=True)
num = lambda s: float(s.replace(",", ""))
def cached(p, how):
    f = C / f"{p.parent.name}_{p.stem}_{how.__name__}.txt"
    if not f.exists(): f.write_text(unicodedata.normalize("NFKC", how(p)), encoding="utf-8")
    return f.read_text(encoding="utf-8")
REL = {(int(r["fy_end_feb"]), int(r["quarter"])): r["release_date"] for r in csv.DictReader(open(V / "data/figures.csv", encoding="utf-8"))}
REV = {(int(r["fy_end_feb"]), int(r["quarter"])): float(r["cinema_cum"]) for r in csv.DictReader(open(V / "data/figures.csv", encoding="utf-8"))}
A = r"([\d,]{2,})百万円"; SEP = r"(?:の営業収入は|の?収入は|営業収入は)、?"
def said(t, what):          # (revenue, profit, words beside the profit)
    for m in re.finditer(what + r"の?(?:-\d*-)?(?:全体では、?)?(?:営業収入|収入|売上高)は、?" + A + r"(?:\(.{0,45}?\))?(?:、|で、|となり、)(営業利益|営業損益|営業損失)[-\d]*は、?" + r"(?:-\d+-)?([△-]?)" + A + r"(の損失|の営業損失)?(?:\((.{0,45}?)\))?", t):
        neg = m[3] != "" or m[5] or m[2] == "営業損失"
        return num(m[1]), -num(m[4]) if neg else num(m[4]), m[6] or ""
def rate(s):
    m = re.search(r"([\d.,]+)%(増|減)", s); return None if not m else num(m[1]) * (-1 if m[2] == "減" else 1)
PCT = r"(?:[△\-]?\s?[\d.,]+%?|―|—|-|ー)"
def heads(t):               # group profit so far, its printed rate
    i = max(t.find("連結業績("), t.find("連結経営成績(") if "連結経営成績(" in t[:3000] else -1)
    for l in t[i:i + 1500].splitlines():
        m = re.search(r"(?<![\d,])(\d{2,3},\d{3})\s+(" + PCT + r")\s+(\d{1,2},\d{3})\s+(" + PCT + r")", l)
        if m:
            g = re.sub(r"[\s%]", "", m[4]); return num(m[3]), (float(g.replace("△", "-").replace(",", "")) if re.search(r"\d", g) else None)
def outlook(t):             # group outlook of profit: half year, full year
    i = [m.start() for m in re.finditer(r"連結業績予想\s*\(", t) if m.start() > 800]
    if not i: return None, None
    h = y = None
    for l in t[i[0]:i[0] + 1300].splitlines():
        m = re.search(r"(?:^|\s)(第\s*2\s*四半期.*?|通\s*期|連結累計期間)?\s*(\d{2,3},\d{3})\s+(?:(?!\d+,\d{3})" + PCT + r"\s+)?(\d{1,2},\d{3})", l)
        if not m: continue
        if "通" in l[:12]: y = y or num(m[3])
        elif h is None and y is None: h = num(m[3])
    return h, y
F, guide, note = {}, [], []
for p in sorted((V / "data/tanshin").glob("*.pdf")):
    k = tuple(map(int, p.stem.split("-"))); t = cached(p, text); f = re.sub(r"\s+", "", t)
    if "映画興行事業" not in f: t = cached(p, plumb); f = re.sub(r"\s+", "", t)
    c, m = said(f, "映画興行事業"), said(f, "(?<![の])映画事業"); g, o = heads(t), outlook(t)
    if (not c or not g or not o[1]):
        t2 = cached(p, plumb); f2 = re.sub(r"\s+", "", t2); c = c or said(f2, "映画興行事業"); g = g or heads(t2); m = m or said(f2, "(?<![の])映画事業"); o = o if o[1] else outlook(t2)
    F[k] = (c, g, m); fy = k[0] + (k[1] == 4)
    if o[1] and REL.get(k): guide.append([REL[k], fy, o[0] or "", o[1], "", "results paper"])
    if not (c and g and m and o[1]): note.append((p.stem, "cinema" if not c else "", "group" if not g else "", "film" if not m else "", "outlook" if not o[1] else ""))
    if c and k in REV and c[0] != REV[k]: note.append((p.stem, "revenue differs from the revenue study"))
print("papers", len(F), "| not read:", note)
print("half-year outlook found in:", [(g[1], g[0]) for g in guide if g[2]])
for what, j in (("cinema", 0), ("film segment", 2), ("group", 1)):
    ok, bad = 0, []
    for (y, q), v in sorted(F.items()):
        b = F.get((y - 1, q))
        if not v[j] or not b or not b[j]: continue
        now, was, r = (v[j][1], b[j][1], rate(v[j][2])) if j != 1 else (v[j][0], b[j][0], v[j][1])
        if r is None: bad.append((y, q, "no rate")); continue
        if was > 0 and abs((now / was - 1) * 100 - r) <= .06 + 100 * .5 / was * 2: ok += 1
        else: bad.append((y, q, "last year's base / first print = %.3f" % (now / (1 + r / 100) / was)))
    print(what, "- rate printed agrees with last year's first print:", ok, "| else:", bad)
ann = {y: v for (y, q), v in F.items() if q == 4}
json_share = [(y, "%.2f" % (v[0][1] / v[1][0])) for y, v in ann.items() if v[0] and v[1]]
print("checks: cinema profit below film segment profit in", sum(v[0][1] < v[2][1] for v in F.values() if v[0] and v[2]), "of", sum(bool(v[0] and v[2]) for v in F.values()), "; film below group in", sum(v[2][1] < v[1][0] for v in F.values() if v[2] and v[1]), "; yearly cinema share of group between", min(s for _, s in json_share), "and", max(s for _, s in json_share))
print("yearly outlook / last year's group profit:", sorted("%.2f" % (g[3] / ann[g[1] - 1][1][0]) for g in guide if g[1] - 1 in ann and ann[g[1] - 1][1])[::7])
with open(H / "data/profit.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["fy_end_feb", "quarter", "cinema_cum", "group_cum", "film_cum"])
    for k, (c, g, m) in sorted(F.items()): w.writerow([*k, c[1] if c else "", g[0] if g else "", m[1] if m else ""])
hand = H / "data/guide_hand.csv"
if hand.exists(): guide += [[r[c] for c in ("release_date", "fy_end_feb", "group_half", "group_year", "film_year", "read_from")] for r in csv.DictReader(open(hand, encoding="utf-8"))]
with open(H / "data/guide.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["release_date", "fy_end_feb", "group_half", "group_year", "film_year", "read_from"]); w.writerows(sorted(guide, key=lambda g: g[0]))

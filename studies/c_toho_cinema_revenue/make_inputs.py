"""make_inputs.py: reads the saved papers -> data/takings.csv, data/figures.csv, data/outlook.csv (kept local).
Prints only checks: what was read, and whether it agrees with the growth rate printed beside it. Never an amount."""
import csv, pathlib, re, sys, unicodedata
from masked import text, plumb
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
num = lambda s: float(s.replace(",", ""))
flat = lambda f, get=text: re.sub(r"\s+", "", unicodedata.normalize("NFKC", get(f)))
# ---- monthly notices
def notice(p):
    if open(p, "rb").read(4) != b"%PDF": return None
    for get in (text, plumb):
        t = re.sub(r"[ \t]+", " ", unicodedata.normalize("NFKC", get(p)))
        a = re.search(r"(\d[\d,]*)\s*(円|百万円)\s*\((?:前年比|前年同月比)\s*([\d.,]+)\s*%\)", t)
        if a: v = num(a[1]); return (v / 1e6 if a[2] == "円" else v), num(a[3])
def takings():
    V, bad = [], []
    for r in csv.DictReader(open(H / "notices.csv", encoding="utf-8")):
        if r["kind"] != "cinemas": continue
        p = D / "cinemas" / f"{r['month']}_{r['notice_date']}.pdf"
        x = notice(p) if p.exists() else None
        if x is None: bad.append((r["month"], r["notice_date"], p.exists())); continue
        V.append([r["month"], round(x[0], 3), x[1], r["notice_date"], "correction" if "訂正" in r["title"] else "notice"])
    first = {v[0]: v for v in V if v[4] == "notice"}; odd = []
    for m, v in first.items():
        y = f"{int(m[:4]) - 1}{m[4:]}"
        if y in first and abs(v[1] / first[y][1] * 100 - v[2]) > 0.15: odd.append((m, round(v[1] / (v[2] / 100) / first[y][1], 3)))
    print("notices read", len(V), "not read", bad); print("base in the growth rate / last year's printed total, where it differs:", odd)
    print("months whose growth rate is outside 60-170%:", [v[0] for v in V if not 60 < v[2] < 170])
    csv.writer(open(D / "takings.csv", "w", newline="", encoding="utf-8")).writerows([["month", "value_myen", "printed_growth_pct", "notice_date", "read_from"]] + sorted(V))
# ---- results papers
AMT = r"([\d,]{4,})百万円"
def line(t, what):                     # (amount, printed growth or year-ago amount) in the results text; then the outlook sentence
    act = out = None
    for m in re.finditer(what + AMT + r"(?:\((.{0,40}?)\))?(.{0,8})", t):
        if "見込" in m[3]: out = out or num(m[1])
        elif act is None: act = (num(m[1]), m[2] or "")
    return act, out
def growth(s):
    m = re.search(r"([\d.]+)%(増|減|の増加|の減少)", s)
    return None if not m else float(m[1]) * (-1 if "減" in m[2] else 1)
def papers():
    F, O, odd, no = {}, [], [], []
    for r in csv.DictReader(open(H / "papers.csv", encoding="utf-8")):
        if r["kind"] != "tanshin": continue
        k = (int(r["fy_end_feb"]), int(r["quarter"])); p = D / "tanshin" / f"{k[0]}-{k[1]}.pdf"
        if not p.exists(): no.append(k); continue
        t = flat(p)
        if "映画興行事業" not in t: t = flat(p, plumb)
        c, co = line(t, r"映画興行事業の?(?:[-ー―]\d*[-ー―])?(?:営業収入|収入)は、?"); d, do = line(t, r"映画営業事業の?(?:[-ー―]\d*[-ー―])?(?:営業収入|収入)は、?")
        s = re.search(r"全国で(?:[△\d]+スクリーン[増減]の)?(\d{3})スクリーン", t) or re.search(r"スクリーン数は.{0,250}?(\d{3})スクリーン", t)
        i = t.find("連結業績予想(", 300); g = re.search(r"通期(\d{3},\d{3})", t[i:i + 700]) if i > 0 else None
        if not g:                                       # tables whose order pdftotext mixes up
            t2 = flat(p, plumb); i = t2.find("連結業績予想(", 300); g = re.search(r"通期(\d{3},\d{3})", t2[i:i + 700]) if i > 0 else None
        date = r["release_date"]
        if not date:
            m = re.search(r"(平成)?(\d+)年(\d+)月(\d+)日", t[:400]); date = f"{int(m[2]) + (1988 if m[1] or int(m[2]) < 100 else 0)}-{int(m[3]):02d}-{int(m[4]):02d}" if m else ""
        F[k] = (date, c, d, s and s[1]); fy = k[0] + (k[1] == 4)
        if co or g: O.append([date, fy, k[1] % 4, co or "", do or "", num(g[1]) if g else "", "results paper"])
        print(k, date, "cinema", "ok" if c else "NO", "dist", "ok" if d else "NO", "screens", "ok" if s else "NO", "outlook line", "yes" if co else "-", "dist", "yes" if do else "-", "total", "yes" if g else "NO")
    for what, j in (("cinema", 1), ("distribution", 2)):
        bad = []
        for (fy, q), v in F.items():
            a, b = v[j], F.get((fy - 1, q), (0, None, None, 0))[j]
            if a and b:
                g = growth(a[1])
                if g is None: bad.append((fy, q, "no rate printed"))
                elif abs((a[0] / b[0] - 1) * 100 - g) > 0.11: bad.append((fy, q, "differs, base ratio %.4f" % (a[0] / (1 + g / 100) / b[0])))
        print(what, "- printed growth against last year's first print:", bad)
    print("papers missing", no)
    w = csv.writer(open(D / "figures.csv", "w", newline="", encoding="utf-8")); w.writerow(["fy_end_feb", "quarter", "release_date", "cinema_cum", "dist_cum", "screens"])
    for k, v in sorted(F.items()):
        if v[1]: w.writerow([*k, v[0], v[1][0], v[2][0] if v[2] else "", v[3] or ""])
    hand = H / "data" / "outlook_slides.csv"          # line outlooks printed only in the slides, typed by hand: date, fy, after quarter, cinema, dist
    if hand.exists(): O += [[r["release_date"], r["fy_end_feb"], r["after_quarter"], r["cinema"], r["dist"], "", "slides"] for r in csv.DictReader(open(hand, encoding="utf-8"))]
    csv.writer(open(D / "outlook.csv", "w", newline="", encoding="utf-8")).writerows([["release_date", "fy_end_feb", "after_quarter", "cinema", "dist", "total", "read_from"]] + sorted(O, key=lambda o: o[0]))
if __name__ == "__main__": takings(); papers()

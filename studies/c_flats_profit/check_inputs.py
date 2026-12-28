"""Before the first score: are the table's gross profits those first printed? Gross margins and gross profits stated in the companies' own
results news (saved pages of the two revenue studies) against running totals of the table. Prints matches only, no figures."""
import csv, glob, html, pathlib, re
H = pathlib.Path(__file__).resolve().parent; S = H.parent
M = {(r["company"], r["quarter"]): (float(r["revenue"]), float(r["gross"]), r["results_date"]) for r in csv.DictReader(open(H / "data/money.csv"))}
def plain(p): return re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", open(p, encoding="utf8", errors="replace").read())))).replace("\u00a0", " ")
num = lambda s: float(s.replace(" ", "").replace(",", "."))
tot = ok = 0; bad = []; per = {}
for c, gs in (("atal", ("c_polish_flats/data/results_atal/*.html", "c_polish_flats/data/results_br/*atal*.html")), ("archicom", ("c_archicom/data/br/*.html",))):
    for g in gs:
        for p in sorted(glob.glob(str(S / g))):
            t = plain(p); ds = re.findall(r"20\d\d-\d\d-\d\d", t[:6000]) if "br" in g else []
            for m in re.finditer(r"(mar[żz]\w* brutto|zysk brutto ze sprzeda\w+)([^.%]{0,110}?)(\d+(?:[,.]\d+)?) ?(%|proc|mln)", t, re.I):
                v, dec, pct = num(m[3].replace(".", ",").replace(",", ".")), len(m[3].split(",")[1]) if "," in m[3] else 0, m[4] != "mln"
                hit = []
                for (cc, q), (r, gp, d) in M.items():
                    if cc != c: continue
                    y, k = int(q[:4]), int(q[-1])
                    for first in {1, k}:                       # running total of the year, or the quarter alone
                        qq = [(c, f"{y}Q{i}") for i in range(first, k + 1)]
                        if any(x not in M for x in qq): continue
                        a, b = sum(M[x][1] for x in qq), sum(M[x][0] for x in qq)
                        if abs((100 * a / b if pct else a) - v) <= .5 * 10 ** -dec + .06: hit.append((abs((__import__("datetime").date.fromisoformat(M[(c, q)][2]) - __import__("datetime").date.fromisoformat(ds[0])).days) if ds else 0, qq[-1][1], len(qq)))
                near = [h for h in hit if h[0] <= 45]; tot += 1; ok += bool(near)
                name = re.match(r"(a_\d+|br_\d+|atal-[\w-]{0,18})", pathlib.Path(p).name)[1]
                if near: per.setdefault(c, set()).add(min(near)[1])
                else: bad.append((name, ds[:1], re.sub(r"\d", "#", m[0])[:110]))
print(f"stated margins or profits: {tot}, matched by the table: {ok}")
for b in bad: print("  not matched:", *b)
for c in per: print(c, "periods matched:", sorted(per[c]))
p = H / "data/quartr_lokum.csv"                            # Lokum: typed by hand from Quartr's figures as filed (local)
if p.exists():
    ok1 = ok2 = 0; bad = []
    for r in csv.DictReader(open(p)):
        c, q = "lokum", r["quarter"]; g, v = float(r["gross"]), M[("lokum", r["quarter"])]
        ytd = sum(M[(c, f"{q[:4]}Q{i}")][1] for i in range(1, int(q[-1]) + 1))
        if abs(v[1] - g) < .0015: ok1 += 1
        elif abs(ytd - g) < .0015: ok2 += 1
        else: bad.append((q, "gross differs by", f"{abs(v[1] - g) / v[1]:.0%} of the quarter", "revenue equal" if abs(v[0] - float(r["revenue"])) < .0015 else "revenue differs"))
    print(f"lokum against Quartr: quarter equal {ok1}, running total equal {ok2}, other:", bad)

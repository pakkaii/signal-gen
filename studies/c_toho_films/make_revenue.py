"""make_revenue.py: first-printed monthly takings from Toho's notices -> data/revenue.csv, data/cinemas.csv (million yen, kept local).
With --check: prints only whether each notice was read and agrees with the growth rate it prints, never an amount."""
import csv, pathlib, re, sys, unicodedata
from masked import text, plumb
H = pathlib.Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
def read(p, kind):
    if open(p, "rb").read(4) != b"%PDF": return None          # a dead link answered with a web page
    for get in (text, plumb):
        t = re.sub(r"[ \t]+", " ", unicodedata.normalize("NFKC", get(p)))
        if kind == "distribution" and "映画興行部門" in t[:300]: return None      # the link leads to the cinemas' notice
        a = re.search(r"(\d[\d,]*)\s*(円|百万円)\s*\((?:前年比|前年同月比)\s*([\d.,]+)\s*%\)", t)
        if a: v = float(a[1].replace(",", "")); return (v / 1e6 if a[2] == "円" else v), float(a[3].replace(",", ""))
    return None
def from_next(kind, m):                      # a dead or unreadable notice: the month's row in the next month's notice
    y, a = int(m[:4]), int(m[5:]); q = sorted((H / "data" / kind).glob(f"{y + (a == 12)}-{a % 12 + 1:02d}_*.pdf"))
    for f in sorted((H / "data" / kind).glob(f"{y + 1}-*.pdf"))[:3] if y >= 2020 else []:       # one row per year, twelve months across
        w = re.search(rf"(?m)^{y}年((?: [\d,]+){{12,13}})\s*$", unicodedata.normalize("NFKC", plumb(f)))
        if w: return float(w[1].split()[a - 1].replace(",", "")) / 1e6, float("nan")
    if not q or a == 12: return None
    z = re.search(rf"(?m)^{a}月\s+([\d,]{{7,}})(?:\s+([\d.]+)%)?", unicodedata.normalize("NFKC", plumb(q[0])))
    return (float(z[1].replace(",", "")) / 1e6, float(z[2] or "nan")) if z else None
def main():
    for kind, out in (("distribution", "revenue.csv"), ("cinemas", "cinemas.csv")):
        V, bad = {}, []
        for r in csv.DictReader(open(H / "notices.csv", encoding="utf-8")):
            if r["kind"] != kind or "訂正" in r["title"]: continue
            p = H / "data" / kind / f"{r['month']}_{r['notice_date']}.pdf"
            if not p.exists(): continue
            x = read(p, kind); src = "notice"
            if x is None: x, src = from_next(kind, r["month"]), "next notice's table"
            if x is None: bad.append(r["month"]); continue
            V[r["month"]] = (x[0], x[1], r["notice_date"], r["url"], src)
        odd = []
        for m, (v, g, d, u, _) in V.items():
            y = f"{int(m[:4])-1}{m[4:]}"
            if y in V and abs(v / V[y][0] * 100 - g) > 0.15: odd.append(m)
        print(kind, "read", len(V), "not read", bad, "from the next notice", [m for m, v in V.items() if v[4] != "notice"], "growth rate does not match the notice of a year before:", odd)
        if "--check" not in sys.argv:
            csv.writer(open(H / "data" / out, "w", newline="", encoding="utf-8")).writerows([["month", "value_myen", "printed_growth_pct", "notice_date", "url", "read_from"]] + [[m, round(v[0], 3), v[1], v[2], v[3], v[4]] for m, v in sorted(V.items())])
if __name__ == "__main__": main()

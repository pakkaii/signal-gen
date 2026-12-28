"""data/guidance.csv from data/guidance_words.csv (typed from the guidance table of each saved release, kept local). Growth ranges are multiplied by last year's sales
as printed quarter by quarter. Each range is looked up again in the page it came from."""
import csv, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "c_enanta")); from text import body
D = pathlib.Path(__file__).resolve().parent / "data"; rd = lambda n: list(csv.DictReader(open(D / n, encoding="utf-8")))
S = {r["quarter"]: float(r["linzess_us_sales_musd"]) for r in rd("ironwood.csv")}; R = []
for r in rd("guidance_words.csv"):
    t = " ".join(body(D / f"{r['page']}.html")); lo, hi = r["rev_low"], r["rev_high"]
    seen = re.search(rf"\${lo}( million)?\s*(–|-|to)\s*\$?{hi}", t) or (lo == hi and lo in t); print(r["year"], r["given_on"], "revenue range found on the page" if seen else "NOT FOUND")
    if r["growth_low"]: b = sum(S[f"{int(r['year']) - 1}Q{k}"] for k in (1, 2, 3, 4)); a, z = (b * (1 + float(r[k]) / 100) for k in ("growth_low", "growth_high"))
    else: a, z = r["sales_low"], r["sales_high"]
    R.append([r["year"], r["given_on"], lo, hi, a if a == "" else round(float(a), 1), z if z == "" else round(float(z), 1), r["page"]])
with open(D / "guidance.csv", "w", newline="", encoding="utf-8") as h: w = csv.writer(h); w.writerow("year given_on revenue_low revenue_high sales_low sales_high page".split()); w.writerows(R)

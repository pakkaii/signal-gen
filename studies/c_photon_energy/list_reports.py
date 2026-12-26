"""Walks the company's own list of monthly reports ("Load more") and saves titles and links to data/list.csv."""
import csv, html, json, re, sys
from net import fetch, DATA
B = "https://ir.photonenergy.com"
def items(t):
    return [(html.unescape(a).strip(), html.unescape(h)) for a, h in
            re.findall(r'<p class="mb-0">\s*(.*?)\s*</p>.*?href="(/uploads/[^"]+\.pdf)"', t, re.S)]
t = (DATA / "site/ir_reports.html").read_text(encoding="utf8")
rows = [(html.unescape(a).strip(), html.unescape(h)) for a, h in          # page 1: titles with links under /monthly/
        re.findall(r'<p class="mb-0">\s*([^<]*?)\s*</p>(?:(?!<p class="mb-0">).)*?href="(/uploads/+reports/monthly/[^"]+\.pdf)"', t, re.S)]
for p in range(2, 40):
    s, h, b = fetch(f"{B}/investor-relations/load?load=reports&page={p}&category=monthlyReports", DATA / f"site/m{p:02d}.html")
    if s != 200:
        print("stop", p, s); sys.exit(1)
    new = [r for r in items(json.loads(b)["html"]) if r not in rows]
    if not new:
        print("last page", p - 1); break
    rows += new
with open(DATA / "list.csv", "w", newline="", encoding="utf8") as f:
    csv.writer(f).writerows([("title", "href")] + rows)
print(len(rows))

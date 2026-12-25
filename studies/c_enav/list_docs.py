"""Names and addresses of ENAV's result documents for 2016 to 2019, from the saved list pages (no document opened)."""
import html, re, sys, urllib.parse as up
sys.stdout.reconfigure(encoding="utf-8")
def docs():
    out = []
    for f in ("2016", "2017", "2017_p1", "2018", "2018_p1", "2019", "2019_p1"):
        t = open(f"data/pages/enav_reports_{f}.html", encoding="utf-8").read()
        for m in re.finditer(r'href="([^"]*cdn-web[^"]*)"', t[t.find("news-filter-control"):]):
            u = html.unescape(m[1]); out.append((f[:4], up.unquote(u.split("?")[0]).split(").")[-1], u))
    return out
if __name__ == "__main__":
    for y, n, u in docs(): print(y, n)

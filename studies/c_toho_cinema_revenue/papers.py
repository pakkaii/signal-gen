"""papers.py: list of Toho's results papers (from its own results page) with dates from its own news lists -> papers.csv
kind: tanshin (results paper) or slides (explanation). No figure is read."""
import csv, html, json, pathlib, re, sys, unicodedata
H = pathlib.Path(__file__).resolve().parent
N = lambda s: re.sub(r"\s+", "", unicodedata.normalize("NFKC", html.unescape(re.sub("<[^>]+>", "", s))))
def era(t):                                     # "平成30年2月期" -> "2018年2月期"
    return re.sub(r"平成(\d+)年", lambda m: f"{int(m[1]) + 1988}年", t)
def key(t):
    m = re.search(r"(20\d\d)年2月期", t)
    if not m or "訂正" in t: return None
    q = re.search(r"第(\d)四半期", t); q = int(q[1]) if q else 4
    k = "slides" if "説明資料" in t and "ノート" not in t else "tanshin" if "決算短信" in t else None
    return (int(m[1]), q, k) if k else None
dates = {}
for y in range(2013, 2027):
    for r in json.load(open(H / f"data/news/{y}.json", encoding="utf-8")):
        k = key(era(N(r["title"])))
        if k: dates.setdefault(k, r["date"][:10])
out = {}
for u, x in re.findall(r'href="([^"]*\.pdf)"[^>]*>(.*?)</a>', open(H / "data/results_page.html", encoding="utf-8").read(), re.S):
    k = key(N(x))
    if k and k[0] >= 2010 and k not in out: out[k] = u
with open(H / "papers.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["fy_end_feb", "quarter", "kind", "release_date", "url"])
    for k in sorted(out): w.writerow([*k, dates.get(k, ""), out[k]])
print(len(out), "papers;", "no date:", [k for k in sorted(out) if k not in dates])

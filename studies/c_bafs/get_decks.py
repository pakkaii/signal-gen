"""get_decks.py: investor-day decks and newsletters named on the company's lists. The viewer page of each file names its place on the
file host; the folder learnt from one viewer page is reused for the same kind of file, and the viewer page is read when that fails."""
import glob, html, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
L = []
for f in sorted(glob.glob(str(DATA / "pres_20*.html"))) + [str(DATA / "calendar.html"), str(DATA / "news_latest.html")]:
    t = html.unescape(open(f, encoding="utf-8").read())
    for h in re.findall(r'href="([^"]*optiwise\.io/en/documents/[^"]*(?:oppday|newsletter)[^"]*\.pdf)"', t):
        n = h.split("/")[-1]; m = re.match(r"(20\d\d)\d{4}", n) or re.search(r"[1-4]q(20\d\d)", n); y = int(m[1])
        if y <= 2019 or y >= 2023: L.append((h, n, f))
L = list(dict((n, (h, n, f)) for h, n, f in L).values()); print(len(L), "files", flush=True)
folder = {}
for h, n, f in L:
    k = "news" if "newsletter" in n else "opp"; d = DATA / "decks" / n; ys = re.match(r"20\d\d", n) or re.search(r"pres_(20\d\d)", f); y = ys[0][-4:]
    s = 404
    if k in folder: s, _, b = fetch(folder[k].replace("YYYY", y) + n, d)
    if s == 404:
        s, _, b = fetch(h); u = re.search(r'pdf-viewer src="([^"]+)"', b.decode("utf-8", "replace"))
        if s == 200 and u: folder.setdefault(k, re.sub(r"/20\d\d/$", "/YYYY/", u[1].rsplit("/", 1)[0] + "/")); s, _, b = fetch(u[1], d); print(u[1])
    print(s, len(b), n, flush=True)
    if s not in (200, 404): sys.exit("stopped: " + str(s))

"""get_reports.py: every management report (MD&A) named on the company's yearly list pages. The viewer page of each file names
its place on the file host (/storage/82/mdna/<year>/<name>); that place is used, and the viewer page is read when it differs."""
import html, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
for y in range(2026, 2014, -1):
    t = html.unescape((DATA / f"fs_{y}.html").read_text(encoding="utf-8"))
    for h in dict.fromkeys(re.findall(r'href="([^"]*optiwise[^"]*mdna[^"]*\.pdf)"', t)):
        n = h.split("/")[-1]; m = re.search(r"(20\d\d)-en\.pdf$", n)
        if int(m[1]) != y: continue
        d = DATA / "mdna" / n
        s, _, b = fetch(f"https://hub.optiwise.io/storage/82/mdna/{y}/{n}", d)
        if s == 404:
            s, _, b = fetch(h); u = re.search(r'pdf-viewer src="([^"]+)"', b.decode("utf-8", "replace"))
            if u: s, _, b = fetch(u[1], d)
        print(s, len(b), n, flush=True)
        if s != 200: sys.exit("stopped: " + str(s))

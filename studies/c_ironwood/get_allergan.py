"""Allergan's results releases kept on AbbVie's news site; addresses found in the site's own archive list (find_allergan.py)."""
import re, glob, shutil, sys
from net import fetch, DATA, HERE
W = {"2017Q4": "2018-02-06", "2018Q1": "2018-04-30", "2018Q2": "2018-06-26", "2018Q4": "2019-01-07", "2019Q2": "2019-08-06", "2019Q3": "2019-11-05", "2019Q4": "2020-02-10"}
src = HERE.parent / "idea_scout/notes/round13/files/34_work/agn_4q18.html"
if not (DATA / "agn_2018Q4.html").exists(): shutil.copy(src, DATA / "agn_2018Q4.html")     # fetched by the scout today
L = set()
for f in glob.glob(str(DATA / "archive_*.html")): L |= set(re.findall(r"https://news\.abbvie\.com/\d{4}-\d\d-\d\d-Allergan-Reports[^\"'<> ?#]+", open(f, encoding="utf-8", errors="replace").read()))
for q, d in W.items():
    u = [x for x in L if "/" + d in x and "Quarter" in x or "/" + d in x and "Finish" in x]
    print(q, len(u), end=" ")
    s, h, b = fetch(sorted(u)[0], DATA / f"agn_{q}.html", log_as=f"https://news.abbvie.com/{d}-(Allergan results, saved as agn_{q})")
    print(s, len(b), b.lower().count(b"linzess"), flush=True)
    if s != 200: sys.exit("stopped")

"""Downloads the CAA's airline tables: yearly ZIPs 2007-2014, monthly Table 03 (All Services) CSV files 2015 on."""
import re, shutil, sys, pathlib
from net import fetch, DATA, HERE
sys.stdout.reconfigure(encoding="utf-8")
B = "https://www.caa.co.uk"; D = DATA / "caa"; D.mkdir(parents=True, exist_ok=True)
OLD = HERE.parent / "idea_scout" / "data"
for y in (2010, 2013, 2014):
    if not (D / f"{y}.zip").exists(): shutil.copy(OLD / "round8_check" / f"caa_{y}.zip", D / f"{y}.zip")
Z = "/Documents/Download/3946/89a4dcc0-87ca-4804-b5be-cec9ddea19cb/"
for y, n in ((2009, 2643), (2008, 2644), (2007, 2642), (2011, 2646), (2012, 2647)):      # links listed on the 1998-2014 page
    s, _, _ = fetch(B + Z + str(n), D / f"{y}.zip")
    if s != 200: sys.exit(f"stopped: {s}")
M = "january february march april may june july august september october november december".split()
P = "/data-and-analysis/uk-aviation-market/airlines/uk-airline-data/uk-airline-data-"
want = [(y, m) for y in range(2015, 2027) for m in (1, 2, 3, 10, 11, 12)] + [(y, m) for y in range(2015, 2027) for m in range(4, 10)]
want = [w for w in want if w <= (2026, 10)]
year = {}
for y, m in want:
    dest = D / f"{y}{m:02d}.csv"
    if dest.exists(): continue
    if y not in year:
        s, _, b = fetch(f"{B}{P}{y}/", D / f"y{y}.html")
        if s != 200: sys.exit(f"stopped: {s}")
        year[y] = b.decode("utf8")
    link = next((l for l in re.findall(r'href="([^"]+)"', year[y]) if l.startswith(P) and f"/{M[m-1]}-{y}" in l), None)
    if not link: print("no page listed", y, m); continue
    s, _, b = fetch(B + link, D / f"p{y}{m:02d}.html")
    if s != 200: sys.exit(f"stopped: {s}")
    hits = [(u, re.sub(r"<.*?>|\s+", " ", t)) for u, t in re.findall(r'(?s)href="([^"]*Documents/Download[^"]*)"[^>]*>(.*?)</a>', b.decode("utf8"))]
    c = [u for u, t in hits if re.search(r"0?3[ _]*All[ _]*Services", t, re.I) and "csv" in t.lower()]
    if len(c) != 1: print("table 3 csv not found", y, m, [t for _, t in hits][:3]); continue
    s, _, b = fetch(B + c[0], dest)
    if s != 200: sys.exit(f"stopped: {s}")
    print(y, m, len(b), flush=True)

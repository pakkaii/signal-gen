"""Downloads the company's own documents. get_docs.py notices | reports . Stops for good at the first answer that is not 200."""
import csv, re, subprocess, sys
from net import fetch, DATA
S = "https://www.dundeeprecious.com"
def get(u, dest):
    s, h, b = fetch(S + u if u.startswith("/") else u, dest)
    print(dest.name, s, len(b), flush=True)
    if s != 200: sys.exit("stopped: answer " + str(s))
    if dest.suffix == ".pdf": subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(dest), str(dest.with_suffix(".txt"))])
if sys.argv[1] == "notices":
    for r in csv.DictReader(open("data/links.csv", encoding="utf8")):
        t = r["title"]
        if not re.search(r"production result|preliminary|gold production guidance|gold production;|quarter of production|record (year of )?gold production|first quarter operational|equivalent production", t, re.I) or re.search(r"financial (and operating )?results;|free cash|economic assessment", t, re.I): continue
        k = re.sub(r"[^a-z0-9]+", "-", r["page"].rstrip("/").split("/")[-1].lower())[-70:]
        if r["pdf"].startswith("/site") and "quarter-results.pdf" not in r["pdf"]:     # one notice links to the results by mistake: its page is read instead
             get(r["pdf"], DATA / "notices" / (k + ".pdf"))
        else: get(r["page"], DATA / "notices" / (k + ".html"))
else:
    s = open("data/pre/dpm_fin.html", encoding="utf8").read()
    for u in dict.fromkeys(re.findall(r'href="(/site/assets/files/\d+/[^"]+\.pdf)"', s)):
        if re.search(r"annual|_ar_|dundee-ar", u) and "2023_annual" not in u and "2019-annual" not in u: continue      # quarterly reports hold the same tables; two years have no fourth-quarter report
        get(u, DATA / "reports" / ("_".join(u.split("/")[-2:])))

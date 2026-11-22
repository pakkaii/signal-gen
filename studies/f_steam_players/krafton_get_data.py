"""Download Krafton's own earnings press releases from its press room (press.krafton.com).

Source rules checked 22 Nov 2026:
- robots.txt: Crawl-Delay 5; only /Files/File, /Files/Download and two /User paths are disallowed.
- Terms page: no clause on automated access.
- The main site www.krafton.com answers HTTP 403 to this script (even robots.txt), so it is NOT used.
The press room builds its result lists with a background (AJAX) call; the list endpoint
/Search/PressReleases only answers when the request carries the standard
"X-Requested-With: XMLHttpRequest" header. That header is sent; the User-Agent stays the
honest "research-script/1.0". One request at a time, 6 seconds apart.
Rerunnable: files already in data/krafton/ are not fetched again.
"""
import os, re, time, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "krafton")
os.makedirs(OUT, exist_ok=True)
HOST = "https://press.krafton.com"
UA = "research-script/1.0"
DELAY = 6
_last = [0.0]

def fetch(url, ajax=False):
    wait = DELAY - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    headers = {"User-Agent": UA}
    if ajax:
        headers["X-Requested-With"] = "XMLHttpRequest"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
    finally:
        _last[0] = time.time()
    return body

TERMS = ["quarter", "revenue", "sales", "results", "earnings", "annual", "half", "operating profit"]
KEEP = re.compile(r"QUARTER|REVENUE|SALES|RESULT|EARNING|ANNUAL|HALF|RECORD|1Q|2Q|3Q|4Q|Q[1-4]|PROFIT|BILLION", re.I)
LANG = re.compile(r"^/(de|en-GB|en-US|es|es-419|fr|pt|pt-BR|tr|ja|ko|zh[^/]*)/", re.I)

slugs = set()
for term in TERMS:
    for page in (1, 2, 3):
        fn = os.path.join(OUT, "list_%s_p%d.html" % (term.replace(" ", "_"), page))
        if not os.path.exists(fn):
            url = "%s/Search/PressReleases?searchText=%s&page=%d" % (HOST, urllib.parse.quote(term), page)
            body = fetch(url, ajax=True)
            open(fn, "wb").write(body)
        text = open(fn, encoding="utf-8", errors="replace").read()
        found = [h for h in re.findall(r'href="(/[^"#?]+)"', text) if not LANG.match(h)]
        if not found:
            break
        slugs.update(found)

# Releases the site search did not return (found through a web search or by the title pattern).
# The first- and second-quarter 2026 releases are not in the press room (HTTP 404 on 22 Nov 2026).
EXTRA = ["/KRAFTON-INC-REPORTS-A-STRONG-4503-BILLION-KRW-3471-MILLION-USD-IN-SALE"]
slugs.update(EXTRA)
wanted = sorted(s for s in slugs if KEEP.search(s) and "KRAFTON" in s.upper() and not s.startswith("/ru/"))
print(len(slugs), "release links seen;", len(wanted), "look like results releases")
for s in wanted:
    fn = os.path.join(OUT, "pr_" + re.sub(r"[^A-Za-z0-9-]", "_", s.strip("/")) + ".html")
    if not os.path.exists(fn):
        try:
            body = fetch(HOST + s)
        except Exception as e:
            print("FAILED", s, e)
            continue
        open(fn, "wb").write(body)
    print(s)

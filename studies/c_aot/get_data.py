"""get_data.py: downloads the company's results presentations, quarter-end traffic PDFs and yearly traffic workbooks named on
its own two list pages. Stops at the first refusal."""
import re, html, sys, pathlib, urllib.parse as u
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
def links(f):
    t = html.unescape((DATA / f).read_text(encoding="utf-8", errors="replace")); s = []
    for h in re.findall(r'href=["\']([^"\']+)["\']', t):
        if "redirect=" in h: h = u.unquote(h.split("redirect=")[1])
        h = h.replace("http://aot.", "https://aot.")
        if "aot.listedcompany.com/misc" in h and h not in s: s.append(h)
    return s
def get(url, dest):
    s, _, b = fetch(u.quote(url, safe=":/?="), DATA / dest)
    print(s, len(b), dest, flush=True)
    if s in (401, 403, 429, 503) or str(s).startswith("ERR"): sys.exit("stopped: " + str(s))
if __name__ == "__main__":
    for h in links("inv_corporate_presentation.html"):
        n = h.split("/")[-1].split("?")[0]; m = re.match(r"(\d{8})-", n)
        if m and re.search("corp", n, re.I) and ("20120100" < m[1] < "20200301" or m[1] > "20220201"): get(h, "pres/" + n.replace(" ", "_"))
    for h in links("inv_analyst_meeting.html") + [x for x in links("inv_corporate_presentation.html") if re.search("am6m|cfo6m", x)]:
        get(h, "am/" + h.split("/")[-1].replace(" ", "_"))
    want = []
    for h in links("inv_transport_archive.html"):
        n = h.split("/")[-1].split("?")[0]
        if re.search("lcc", n, re.I): continue
        if n.endswith(".pdf"):
            d = re.match(r"(\d{8})", n)[1]
            if d[4:6] in ("01", "04", "07", "10") and (d < "20200201" or d > "20220101"): want.append((h, "traffic/" + n))
        elif re.search(r"(FY201[1-4]|FY_2011|fiscal-20(1[5-9]|2[02345]))", n): want.append((h, "books/" + n))
    for h, d in want: get(h, d)

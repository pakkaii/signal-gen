"""List of Archicom's current reports (ESPI) from the company-reports page of www.gpw.pl, by the page's own search form.
One request at a time (net.py); any answer other than 200 ends the run."""
import html, re, sys
from net import DATA, fetch
U = ("https://www.gpw.pl/ajaxindex.php?action=GPWEspiReportUnion&start=ajaxSearch&page=komunikaty&format=html&lang=PL&letter="
     "&offset={}&limit=100&categoryRaports%5B%5D=ESPI&typeRaports%5B%5D=RB&searchText=ARCHICOM&date=")
def items():
    out = {}
    for f in sorted((DATA / "gpw").glob("list_*.html")):
        for li in f.read_text(encoding="utf8", errors="replace").split("<li")[1:]:
            d = re.search(r'class="date">\s*(\d\d)-(\d\d)-(\d{4}) (\d\d:\d\d:\d\d)[^<]*\|\s*([^<|]*)</span>', li); g = re.search(r"geru_id=(\d+)", li)
            p = re.search(r"<p>(.*?)</p>", li, re.S)
            if d and g: out[int(g.group(1))] = (f"{d.group(3)}-{d.group(2)}-{d.group(1)}", d.group(4), d.group(5).strip(), re.sub(r"\s+", " ", html.unescape(p.group(1))).strip() if p else "")
    return sorted((v, k) for k, v in out.items())
if __name__ == "__main__":
    for off in range(0, 1000, 100):
        s, h, b = fetch(U.format(off), DATA / "gpw" / f"list_{off}.html")
        n = b.count(b"geru_id=")
        print(off, s, n, flush=True)
        if s != 200: sys.exit("STOP")
        if n < 100: break

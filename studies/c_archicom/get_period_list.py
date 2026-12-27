"""Archicom's quarterly, half-yearly and yearly reports as listed on www.gpw.pl; then each report's page (key figures).
get_period_list.py list | pages [years]"""
import re, sys, time
from net import DATA, fetch
T = "".join(f"&typeRaports%5B%5D={x}" for x in "PQOR")
U = ("https://www.gpw.pl/ajaxindex.php?action=GPWEspiReportUnion&start=ajaxSearch&page=komunikaty&format=html&lang=PL&letter="
     "&offset={}&limit=100&categoryRaports%5B%5D=ESPI" + T + "&searchText=ARCHICOM&date=")
def items():
    out = {}
    for f in sorted((DATA / "gpw").glob("plist_*.html")):
        for li in f.read_text(encoding="utf8", errors="replace").split("<li")[1:]:
            d = re.search(r'class="date">\s*(\d\d)-(\d\d)-(\d{4})([^<]*)</span>', li); g = re.search(r"geru_id=(\d+)", li); p = re.search(r"<p>(.*?)</p>", li, re.S)
            if d and g: out[int(g.group(1))] = (f"{d.group(3)}-{d.group(2)}-{d.group(1)}", re.sub(r"\s+", " ", d.group(4)), re.sub(r"\s+", " ", p.group(1)).strip()[:80] if p else "")
    return sorted((v, k) for k, v in out.items())
if __name__ == "__main__":
    if sys.argv[1] == "list":
        for off in (0, 100):
            s, h, b = fetch(U.format(off), DATA / "gpw" / f"plist_{off}.html"); print(off, s, len(b), flush=True)
            if s != 200: sys.exit("STOP")
            if b.count(b"geru_id=") < 200: break
            time.sleep(1.5)
        for x in items(): print(x)
    else:
        for (d, t, n), k in items():
            if len(sys.argv) > 2 and d[:4] not in sys.argv[2:]: continue      # only reports published in these years
            s, h, b = fetch(f"https://www.gpw.pl/komunikat?geru_id={k}", DATA / "gpw" / f"p_{d}_{k}.html")
            print(d, k, s, len(b), t, flush=True)
            if s != 200 and isinstance(s, int): sys.exit("STOP")
            time.sleep(1.5)

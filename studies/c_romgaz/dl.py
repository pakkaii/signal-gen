"""Downloads files from Romgaz's own lists of reports (addresses taken from the two saved list pages, never guessed).
Usage: dl.py key [key ...]   keys are defined in FILES. Stops for good at the first answer that is not 200."""
import html, re, sys, net, pathlib, urllib.parse
IDX = pathlib.Path(__file__).resolve().parent / "data"
def links():
    out = {}
    for f in ("rg_interim.html", "rg_annual.html", "gmsl.html"):
        for m in re.finditer(r'(?s)<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', (IDX / f).read_text(encoding="utf8")):
            out[urllib.parse.unquote(html.unescape(m.group(1))).split("/")[-1]] = "https://www.romgaz.ro" + html.unescape(m.group(1))
    return out
FILES = dict(l.rstrip("\n").split("\t") for l in open(IDX.parent / "files.tsv", encoding="utf8") if "\t" in l)
if __name__ == "__main__":
    L = links()
    for k in sys.argv[1:]:
        u = L[FILES[k]]
        s, h, b = net.fetch(u, IDX / (k + ".pdf"))
        print(k, s, len(b), b[:5])
        if s != 200: sys.exit("stopped: refusal or error")

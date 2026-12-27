"""Items of saved biznesradar list pages: date, kind, link, lead line. Only hand-over items are shown with digits;
results items show the date only, so that no revenue is seen before the freeze."""
import re, sys, html, pathlib
D = pathlib.Path(__file__).resolve().parent / "data" / "lists"
clean = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
def items(t):
    out = {}
    for f in sorted(D.glob(t + "_*.html")):
        s = f.read_text(encoding="utf8", errors="replace")
        for m in re.finditer(r'<a [^>]*href="(?:https://www\.biznesradar\.pl)?(/a/(\d+),[^"]+)"[^>]*>(.*?)</a>(.*?)(20\d\d-\d\d-\d\d \d\d:\d\d:\d\d)', s, re.S):
            body = m.group(4)
            if len(body) > 6000: continue
            out[int(m.group(2))] = (m.group(5), m.group(1), clean(m.group(3)), clean(body))
    return sorted((v[0], v[1], v[2], v[3]) for v in out.values())
HAND = re.compile(r"przekaz|rozpozna|uzna |wyda[łn]|dane sprzeda", re.I)
RES = re.compile(r"zysk|strat|wynik|przych", re.I)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    for d, u, t, b in items(sys.argv[1]):
        x = t + " | " + b
        k = "HAND" if HAND.search(x) else "RES" if RES.search(x) else "SALE" if re.search(r"sprzeda|zakontrakt|umów", x) else "-"
        money = re.compile(r"\d[\d ,\.]*(?= ?(mln|mld|tys\. zł|zł))")
        x = money.sub("#", x)
        if k == "RES": x = re.sub(r"\d", "9", t)
        if len(sys.argv) > 2 and k not in sys.argv[2].split(","): continue
        print(d[:10], k, u.split(",")[0], x[:420])

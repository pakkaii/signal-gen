"""Items of saved biznesradar.pl list pages of Murapol: date, number, title and lead line with the digits masked until the rules are fixed.
showlist.py [regex]   MASK=0 shows digits"""
import html, os, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent / "data" / "lists"
clean = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
def items(d=D):
    out = {}
    for f in sorted(d.glob("MUR_*.html")):
        s = f.read_text(encoding="utf8", errors="replace")
        for m in re.finditer(r'<a [^>]*href="(?:https://www\.biznesradar\.pl)?(/a/(\d+),[^"]+)"[^>]*>(.*?)</a>(.*?)(20\d\d-\d\d-\d\d \d\d:\d\d:\d\d)', s, re.S):
            if len(m.group(4)) < 6000: out[int(m.group(2))] = (m.group(5), int(m.group(2)), clean(m.group(3)), clean(m.group(4)))
    return sorted(out.values())
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); rx = re.compile(sys.argv[1] if len(sys.argv) > 1 else ".", re.I)
    for d, i, t, b in items():
        x = t + " | " + b
        if rx.search(x): print(d[:16], i, (x if os.environ.get("MASK") == "0" else re.sub(r"\d", "9", x))[:int(os.environ.get("W", "260"))])

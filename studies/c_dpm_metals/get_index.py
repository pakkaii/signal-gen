"""Release lists of the company's own site (years 2023 to 2026 and archive pages not saved by the idea check)."""
import sys
from net import fetch, DATA
B = "https://www.dundeeprecious.com/news-media/news-releases/"
for p in ["archive/page12", "archive/page2", "archive/page3", "2023", "2024", "2025", "2026"]:
    s, h, b = fetch(B + p, DATA / "arch" / (p.replace("/", "_") + ".html"))
    print(p, s, len(b), flush=True)
    if s != 200: sys.exit("stopped: answer " + str(s))
import re                                                  # later pages of the year lists, until a page brings nothing new
for y in ("2023", "2024", "2025", "2026"):
    known = set(re.findall(r'href="(/news-media/news-releases/[^"]{25,})"', (DATA / "arch" / (y + ".html")).read_text("utf8")))
    for n in range(2, 9):
        s, h, b = fetch(B + f"{y}/page{n}", DATA / "arch" / f"{y}_page{n}.html")
        if s != 200: print(y, n, "stopped: answer", s); break
        new = set(re.findall(r'href="(/news-media/news-releases/[^"]{25,})"', b.decode("utf8", "replace"))) - known
        print(y, n, len(new), flush=True)
        if not new: break
        known |= new

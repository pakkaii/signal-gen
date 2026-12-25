"""Downloads ENAV's own reports for 2016 to 2019 (personal, non-commercial use: owner's ruling of 25 December 2026). Files stay in data/. get_docs.py PATTERN"""
import re, sys, net
from list_docs import docs
for y, n, u in docs():
    if not re.search(sys.argv[1], n) or re.search("Sosten|Sustain|NON-FIN", n): continue
    d = net.DATA / "enav" / (y + "_" + re.sub(r"[^A-Za-z0-9.]+", "_", n)); d = d if d.suffix.lower() == ".pdf" else d.with_suffix(".pdf")
    if n == "SAVE THE DATE EN.pdf": d = d.with_name(d.stem + "_" + re.sub(r"\W+", "_", u.split("content/")[1])[8:40] + ".pdf")
    s, h, b = net.fetch(u, d); print(s, len(b), d.name, flush=True)
    if s in (401, 403, 418, 429): sys.exit("refused: stop")

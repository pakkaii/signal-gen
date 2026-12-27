"""AESO's yearly loss factors by plant and its quarterly correction (Rider E), from the links on its loss factors pages. One at a time; stops at the first answer that is not 200."""
import re
from net import fetch, DATA
L = []
for p in ("aeso_prev_lf", "aeso_lf"):
    L += re.findall(r'href="([^"]*\.pdf)"', open(DATA / f"site/{p}.html", encoding="utf8").read())
L = [x for x in dict.fromkeys(L) if re.search(r"20(18|19|24|25|26)", x) and re.search(r"Loss-Factors-Effective|Rider-E|Adjustments-to-2024", x) and "20(27)" not in x and not re.search(r"2018-Q[12]|2027|2020-Q|2021|AESO-Planned", x)]
for x in L:
    u = x if x.startswith("http") else "https://www.aeso.ca/" + x.lstrip("/"); f = DATA / "loss" / x.rsplit("/", 1)[1]
    s, h, b = fetch(u, f); print(f.name, s, len(b), next((v for k, v in h.items() if k.lower() == "last-modified"), ""), flush=True)
    if s != 200: break

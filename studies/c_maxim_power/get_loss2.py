"""The 2023 list and fourth-quarter 2023 correction, and the second-quarter 2018 correction: needed only for rivals that lean on 2023Q4 and 2018Q2."""
import re
from net import fetch, DATA
t = "".join(open(DATA / f"site/{p}.html", encoding="utf8").read() for p in ("aeso_prev_lf", "aeso_lf"))
L = [x for x in dict.fromkeys(re.findall(r'href="([^"]*\.pdf)"', t)) if re.search(r"2023-Loss-Factors-Effective|2023.Q4.Rider-E|2018-Q2-Rider-E", x)]
for x in L[:5]:
    s, h, b = fetch(x if x.startswith("http") else "https://www.aeso.ca/" + x.lstrip("/"), DATA / "loss" / x.rsplit("/", 1)[1]); print(x, s, len(b), flush=True)
    if s != 200: break

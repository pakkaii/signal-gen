"""The 2025 and 2026 reports no longer hold the chart. Saves the slides that the same report pages link to. Stops at the first refusal."""
import html, re, sys
from net import fetch, DATA
B = "https://www.bonava.com"
for per in sys.argv[1:]:
    t = (DATA / "pages" / f"{per}.html").read_text(encoding="utf-8")
    L = [html.unescape(x) for x in dict.fromkeys(re.findall(r'href="([^"]+\.pdf[^"]*)"', t))]
    L = [x for x in L if x.startswith("/") and ("present" in x.lower() or re.search(r"bonava_20\d\d_q\d", x))]
    if not L: print(per, "no slides linked"); continue
    s, h, b = fetch(B + L[0], DATA / "slides" / f"{per}.pdf", log_as=B + "/sites/bonava-d10/files/pr/" + f"[slides {per}]")
    print(per, s, len(b), flush=True)
    if s != 200: sys.exit("STOP")

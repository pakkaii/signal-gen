"""The company's own quarterly reports of 2018 and 2019 (owner's ruling of 2 January 2027: private use, kept local). Addresses came from a web search, none was guessed;
the company's reports page lists 2022 onwards only. Stops for good at the first refusal."""
import sys
from net import fetch, DATA
B = "https://arendalsfoss-site.files.svdcdn.com/production/website/documents/AFK-Kvartalsrapport-"
for n in ("Q2-18", "Q3-2018", "Q1-2019", "Q2-2019", "Q3-2019"):
    s, h, b = fetch(B + n + ".pdf", DATA / "pap" / (n + ".pdf")); print(n, s, len(b), b[:5], flush=True)
    if s != 200 or b[:4] != b"%PDF": sys.exit("stopped")

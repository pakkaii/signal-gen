"""get_docs.py results|briefing FILE...: downloads named PDFs from Yamato's document library into data/docs."""
import sys
from net import fetch, DATA
for f in sys.argv[2:]:
    s, h, b = fetch(f"https://www.yamato-hd.co.jp/investors/library/{sys.argv[1]}/pdf/{f}", DATA / "docs" / f)
    print(f, s, len(b), flush=True)
    if s in (401, 403, 418, 429): sys.exit("STOP: refusal")

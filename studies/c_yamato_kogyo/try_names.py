"""try_names.py NAME...: asks the company's own host whether a file exists (HEAD only, 10 s apart)."""
import sys
from net import fetch
for n in sys.argv[1:]:
    s, h, b = fetch(f"https://www.yamatokogyo.co.jp/yamato/pdf/{n}.pdf", head=True)
    h = {k.lower(): v for k, v in h.items()}
    print(n, s, h.get("content-length", ""), h.get("content-type", ""), h.get("last-modified", ""), flush=True)
    if s in (403, 429, 503) or str(s).startswith("ERR"): print("STOP"); break

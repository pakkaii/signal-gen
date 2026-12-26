"""Existence checks only (HEAD): url list on the command line; stops after 5 misses."""
import sys
from net import fetch
miss = 0
for u in sys.argv[1:]:
    s, h, _ = fetch("https://www.quinenco.cl/wp-content/uploads/" + u, head=True)
    h = {k.lower(): v for k, v in h.items()}
    print(s, u, h.get("last-modified"), h.get("content-length"), flush=True)
    miss += s != 200
    if miss >= 5 or s in (403, 429, 503):
        print("stop"); break

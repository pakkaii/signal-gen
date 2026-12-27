"""get_pages.py LIST FOLDER: pages named in a text file, one after another, 10 s apart; stops at the first refusal."""
import sys, re
from net import fetch, DATA
for u in open(sys.argv[1], encoding="utf8").read().split():
    n = re.sub(r"[^a-z0-9-]+", "_", u.lower().split("//")[1].split("/", 1)[1].strip("/"))[:110]
    s, h, b = fetch(u, DATA / sys.argv[2] / (n + ".html"))
    if s == 404: print("404", u); continue
    if s != 200: print("STOP", s, u); break
print("done")

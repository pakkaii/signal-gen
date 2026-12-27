"""Pages of Lokum's own notices (tag sprz etc.) or periodic reports (tag per): one after another, stop at a refusal."""
import subprocess, sys
from net import fetch, DATA
tag, sub = sys.argv[1], sys.argv[2]
r = subprocess.run([sys.executable, "-X", "utf8", "lk_index.py", tag], capture_output=True, encoding="utf8").stdout
for line in r.splitlines():
    p = [x.strip() for x in line.split(" | ")]
    if len(sys.argv) > 3 and not any(k in line for k in sys.argv[3].split(",")): continue
    u = p[-1]
    s, h, b = fetch(u, DATA / sub / (p[0] + "_" + u.rstrip("/").split("/")[-1][:80] + ".html"))
    if s != 200: print("STOP", s, u); break
print("done")

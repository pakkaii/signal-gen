"""ls.py PATH: list one folder of the state's open store (saved under data/idx, fetched once)."""
import re, sys
from net import fetch, DATA
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
def ls(path):
    s, h, b = fetch("https://echanges.dila.gouv.fr/OPENDATA/AMF/" + path, DATA / "idx" / (path.replace("/", "_") + ".html"))
    return re.findall(r'href="([^"?]+)">.*?</a>\s+(\S+ \S+)\s+(\S+)', b.decode("latin-1")) if s == 200 else s
if __name__ == "__main__":
    r = ls(sys.argv[1]); print(len(r) if isinstance(r, list) else r); print(r[:12], r[-6:])

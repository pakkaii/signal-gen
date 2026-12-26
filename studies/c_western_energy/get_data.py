"""Downloads the Alberta drilling lists (ST49) that are not yet in data/aer. One host, 10 s apart (net.py)."""
import sys
from net import fetch, DATA
B = "https://www.aer.ca"
FILES = {"2022.zip": "/data/wells/spud2022.zip", "2023.zip": "/data/wells/spud2023.zip",
         "2026-08.zip": "/2026-09/spud2026-08.zip"}
FILES.update({f"2026-{m:02d}.zip": f"/prd/data/wells/spud2026-{m:02d}.zip" for m in (1, 2, 3, 4, 5, 6, 7, 10)})
for name, path in FILES.items():
    s, h, b = fetch(B + path, DATA / "aer" / name)
    print(name, s, len(b), b[:2], flush=True)
    if s != 200 or b[:2] != b"PK":
        sys.exit("stopped at " + name)

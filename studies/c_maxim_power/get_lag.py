"""How late are the meter rows? December 2026 to the 15th, then single later days, until an empty answer. Run on 27 December 2026."""
import gzip
from net import fetch, DATA
from get_meter import VOL
for a, z in (("12012026", "12152026"), ("12182026", "12182026"), ("12212026", "12212026")):
    s, h, b = fetch(VOL.format(a, z)); print(a, z, s, len(b), flush=True)
    if s != 200 or len(b) < 1000: break
    if a == "12012026": (DATA / "aeso/vol_2026_12.csv.gz").write_bytes(gzip.compress(b, 6))

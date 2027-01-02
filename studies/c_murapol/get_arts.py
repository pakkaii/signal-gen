"""biznesradar.pl articles by number (no title in the address): get_arts.py N [N ...]. 10 s apart through the shared lock; any answer other than 200 ends it."""
import sys, time
from net import fetch, DATA
for i in sys.argv[1:]:
    s, h, b = fetch(f"https://www.biznesradar.pl/a/{i}", DATA / f"art/a_{i}.html"); print(i, s, len(b), flush=True)
    if s != 200: sys.exit("STOP")
    time.sleep(1.5)

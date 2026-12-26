"""Station lists (name, position, whether the sunshine meter is real) for the areas where the plants are. One page per area."""
from net import fetch, DATA
for p in (17, 18, 20, 42, 91, 72, 73, 87, 51, 81):
    s, h, b = fetch(f"https://www.data.jma.go.jp/stats/etrn/select/prefecture.php?prec_no={p}&block_no=&year=&month=&day=&view=", DATA / f"jma_pref_{p}.html")
    print(p, s, len(b), flush=True)
    if s != 200: break

"""Monthly sunshine hours (SSV) from the Czech weather office's open data (CHMI, CC BY 4.0). 10 seconds apart.
MAIN: the numbered (WMO) stations nearest to the plants. EXTRA: added only for the national average (grade B)."""
import re, sys
from net import fetch, DATA
MAIN = {"11628": "Kosetice", "11546": "Ceske Budejovice", "11692": "Sedlec", "11723": "Brno-Turany",
        "11710": "Luka", "11518": "Praha-Ruzyne", "11774": "Holesov"}
EXTRA = {"11406": "Cheb", "11603": "Liberec", "11502": "Usti nad Labem", "11782": "Ostrava-Mosnov",
         "11652": "Pardubice", "11450": "Plzen-Mikulka", "11509": "Doksany"}
B = "https://opendata.chmi.cz/meteorology/climate/"
if __name__ == "__main__":
    for w in {**MAIN, **EXTRA}:
        s, h, b = fetch(f"{B}historical/data/monthly/mly-0-20000-0-{w}.json", DATA / f"sun/h_{w}.json")
        print(w, "historical", s, flush=True)
        if s not in (200, 404): sys.exit("stop")
    for m in range(11, 0, -1):
        for w in {**MAIN, **EXTRA}:
            u = f"{B}recent/data/monthly/{m:02d}/mly-0-20000-0-{w}-2026{m:02d}.json"
            s, h, b = fetch(u, DATA / f"sun/r_{w}_{m:02d}.json")
            if s != 200: print(w, m, s, flush=True)
            if s not in (200, 404): sys.exit("stop")
    print("done")

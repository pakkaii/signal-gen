"""Archicom's own notices on flats sold and handed over, on its targets, and on property it sold (copies on www.gpw.pl).
One at a time, 10 seconds apart; saved ones are skipped; the first answer other than 200 ends the run."""
import re, sys, time
from get_gpw_list import items
from net import DATA, fetch
WANT = re.compile(r"Informacja o sprzeda\S+ (lokali|i przekaz)|rmacja o sprzeda|Kwartalna informacja|cel\S* sprzeda\S+ Grup|cel\S* sprzedażowych|Ch\S+odnej|West House|City One|we Wroc\S+awiu przez sp\S+k\S+ zale", re.I)
pick = [(d, k, s) for (d, t, n, s), k in items() if WANT.search(s)]
if __name__ == "__main__":
    print(len(pick), "notices")
    for d, k, s in pick:
        if "--list" in sys.argv: print(d, k, s[:120]); continue
        st, h, b = fetch(f"https://www.gpw.pl/komunikat?geru_id={k}", DATA / "gpw" / f"n_{d}_{k}.html")
        if st != 200 and isinstance(st, int): sys.exit(f"STOP {st} {k}")
        print(d, k, st, len(b), flush=True)
        time.sleep(1.5)                                   # lets a neighbour who queues for the same host go next

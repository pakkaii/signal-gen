"""Meteo-France SYNOP archive (main weather stations, one file a year), open licence. Stops at the first answer that is not 200."""
import sys, net
B = "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/OBS/SYNOP/synop_%d.csv.gz"
for y in range(2010, 2027):
    s, h, b = net.fetch(B % y, net.DATA / "synop" / f"synop_{y}.csv.gz")
    print(y, s, len(b), flush=True)
    if s != 200: sys.exit("stopped")

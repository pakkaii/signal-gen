"""Downloads the Electricity Authority's monthly files 'Generation output by plant' (CC BY 4.0), 10 s apart, one after
another. Can be stopped and started again. Stops for good at the first answer that is not 200. Keeps each file's own
'last modified' stamp in requests_log.csv. Newest months first. Usage: get_files.py FIRST LAST  (yyyymm)"""
import sys
from net import fetch, DATA
BASE = "https://www.emi.ea.govt.nz/Wholesale/Datasets/Generation/Generation_MD/%s_Generation_MD.csv"


def months(a, b):
    y, m = int(a[:4]), int(a[4:])
    while "%04d%02d" % (y, m) <= b:
        yield "%04d%02d" % (y, m)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


if __name__ == "__main__":
    for m in sorted(months(*sys.argv[1:3]), reverse=True):
        s, h, b = fetch(BASE % m, DATA / "md" / (m + ".csv"))
        if s != 200 or not b.startswith((b"Site_Code", b"\xef\xbb\xbfSite_Code")):
            print(m, s, b[:80], "stopping"); break
    else:
        print("all there")

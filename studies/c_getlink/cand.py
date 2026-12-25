import sys, re
from ls import ls
r = ls(f"BWR/{sys.argv[1]}/{sys.argv[2]}/"); a, b = int(sys.argv[3]), int(sys.argv[4])
for n, d, s in r:
    m = re.match(r"FCBWR(\d+)_\d{6}(\d\d)\.pdf", n)
    if m and a <= int(m[2]) <= b: print(m[1], m[2], d[8:], s, end=" | ")

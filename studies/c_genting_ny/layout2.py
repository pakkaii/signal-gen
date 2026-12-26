"""layout2.py FILE [rows]: like layout.py for old .xls books."""
import sys, xlrd
sys.stdout.reconfigure(encoding="utf-8")
w = xlrd.open_workbook(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 14
only = sys.argv[3] if len(sys.argv) > 3 else None
for s in w.sheets():
    if only and s.name != only: continue
    print("##", s.name, s.nrows, s.ncols, s.visibility)
    for i in range(s.nrows):
        if i < n or i >= s.nrows - 3:
            r = [(xlrd.xldate_as_datetime(c.value, w.datemode).date().isoformat() if c.ctype == 3 else "N" if c.ctype == 2 else str(c.value)[:260].replace("\n", " ")) for c in s.row(i) if c.ctype not in (0, 6) and c.value != ""]
            if r: print(i + 1, r)

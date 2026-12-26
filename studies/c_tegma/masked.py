"""masked.py SHEET [first_row last_row first_col last_col]: layout of one workbook sheet with every amount masked."""
import datetime, pathlib, re, sys, openpyxl
sys.stdout.reconfigure(encoding="utf-8")
w = openpyxl.load_workbook(pathlib.Path(__file__).parent / "data" / "serie.xlsx", data_only=True)
s = w[sys.argv[1]]; a = [int(x) for x in sys.argv[2:]] or [1, s.max_row, 1, 8]
def m(v):
    if v is None: return ""
    if isinstance(v, datetime.datetime): return v.strftime("%Y-%m-%d")
    if isinstance(v, (int, float)): return str(v) if v in range(2005, 2028) else "#"
    t = str(v)
    return t if re.search(r"\b[1-4]?[TQ]?\d\d\b", t) and len(t) < 14 else re.sub(r"\d", "#", t)[:70]
for r in s.iter_rows(min_row=a[0], max_row=a[1], min_col=a[2], max_col=a[3]):
    if any(c.value is not None for c in r): print(r[0].row, "|".join(m(c.value) for c in r))

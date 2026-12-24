"""Layout of a workbook: number cells shown as N, period labels kept, other digits masked. shape.py FILE [sheet-filter]"""
import sys, re, io, datetime
import openpyxl
w = openpyxl.load_workbook(io.BytesIO(open(sys.argv[1], 'rb').read()), data_only=True); f = sys.argv[2] if len(sys.argv) > 2 else ''
def c(v):
    if v is None: return ''
    if isinstance(v, (int, float)): return 'N'
    if isinstance(v, datetime.datetime): return str(v.date())
    v = re.sub(r'\s+', ' ', str(v)); return v[:48] if re.fullmatch(r'[^\d]*(20\d\d|[1-4]?Q[1-4]?|\d{1,2}|\W|[a-zA-Z(). ])*', v) and re.search(r'20\d\d|\dQ|Q\d', v) else re.sub(r'\d', '#', v)[:48]
for s in w:
    print('==', s.title, s.dimensions, s.sheet_state)
    if f not in s.title or f == '-': continue
    for i, r in enumerate(s.iter_rows(values_only=True), 1):
        r = [c(v) for v in r]
        if any(r): print(i, ' | '.join(r).rstrip(' |')[:210])

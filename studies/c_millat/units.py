"""Millat's monthly tractor sales (units) from PAMA: the yearly workbook five-years-12.xlsx (sheets 2007-08 to 2025-26,
saved by the idea scout on 18 Dec 2026 from pama.org.pk/wp-content/uploads/2026/08/five-years-12.xlsx) and, for July to
November 2026, the November 2026 monthly PDF (Production-Sales-November-2026.pdf), read by row position because its
labels sit a row or two away from their numbers. Writes units_monthly.csv (month, units, source)."""
import pathlib, re, openpyxl, pandas as pd
H = pathlib.Path(__file__).resolve().parent
MON = {'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12, 'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6}
wb = openpyxl.load_workbook(H/'data/pama/five-years-12.xlsx', read_only=True, data_only=True)
rows = []
for sn in wb.sheetnames:
    y0 = int(sn[:4]); R = list(wb[sn].iter_rows(values_only=True))
    hdr = next(r for r in R[:12] if sum(isinstance(c, str) and c.strip()[:3].lower() in MON and "'" in c for c in r) >= 12)
    cols = {}
    for j, c in enumerate(hdr):
        if isinstance(c, str) and c.strip()[:3].lower() in MON and "'" in c:
            m = MON[c.strip()[:3].lower()]; cols[j] = (y0 if m >= 7 else y0+1, m)
    i = next(i for i, r in enumerate(R) if any(isinstance(c, str) and 'massey' in c.lower() for c in r))
    sale = next(R[k] for k in range(i, i+3) if any(isinstance(c, str) and c.strip().lower().startswith('sale') for c in R[k]))
    for j, (y, m) in cols.items():
        v = sale[j]
        if isinstance(v, (int, float)):
            rows.append(dict(month=f'{y}-{m:02d}', units=int(v), source=f'PAMA workbook sheet {sn}'))
# July-November 2026 from the November 2026 PDF: the Millat sales line reads (Jul-Nov 2025, total, Jul-Nov 2026, total)
# "875 682 620 2,005 2,303 6,485 828 809 1,252 2,503 2,330 7,722"; the 2025 part matches the workbook.
for m, v in zip(range(7, 12), [828, 809, 1252, 2503, 2330]):
    rows.append(dict(month=f'2026-{m:02d}', units=v, source='PAMA Production-Sales-November-2026.pdf, row position'))
d = pd.DataFrame(rows).drop_duplicates('month').sort_values('month')
d.to_csv(H/'units_monthly.csv', index=False)
print(len(d), d.month.min(), d.month.max())
print(d.tail(20).to_string(index=False))

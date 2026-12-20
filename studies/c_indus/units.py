"""Indus Motor's monthly Toyota sales (units) from PAMA, in two lines as frozen: the car line (Toyota rows in the passenger-car
section: Corolla, Yaris, 'Toyota (Corolla, Yaris & Corolla Cross)') and the IMV line (Toyota rows in the jeeps / pickups / LCV
sections: Fortuner, Hilux, 'TOYOTA (Fortuner & IMVs)'). Sources: the yearly workbook five-years-12.xlsx (sheets 2007-08 to
2025-26; saved by the idea scout on 18 Dec 2026 from pama.org.pk) and, for July to November 2026, the November 2026 monthly PDF,
read by row position (its labels sit a row or two away from their numbers). Each model has a 'Prod' row and a 'Sale' row below
it; the Sale row is used. Writes units_monthly.csv (month, car, imv, wu = car + 2.2 x imv, source) and prints the rows used."""
import pathlib, re, sys, warnings, openpyxl, pandas as pd
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent
W = 2.2
MON = {'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12, 'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6}
num = lambda v: float(str(v).replace(',', '')) if v is not None and re.fullmatch(r'\s*-?[\d,]+(\.\d+)?\s*', str(v)) else None
wb = openpyxl.load_workbook(H/'data/pama/five-years-12.xlsx', read_only=True, data_only=True)
acc = {}
for sn in wb.sheetnames:
    y0 = int(sn[:4]); R = list(wb[sn].iter_rows(values_only=True))
    hdr = next(r for r in R[:12] if sum(isinstance(c, str) and c.strip()[:3].lower() in MON and "'" in c for c in r) >= 12)
    cols = {j: (y0 if MON[c.strip()[:3].lower()] >= 7 else y0+1, MON[c.strip()[:3].lower()]) for j, c in enumerate(hdr)
            if isinstance(c, str) and c.strip()[:3].lower() in MON and "'" in c}
    sec = 'car'
    for i, r in enumerate(R):
        lab = ' '.join(str(c) for c in r[:2] if isinstance(c, str)).strip()
        if re.search(r'JEEP|PICK|LCV|L\.C\.V|VANS', lab.upper()) and 'toyota' not in lab.lower():
            sec = 'imv'
        if 'toyota' not in lab.lower():
            continue
        line = 'imv' if (sec == 'imv' or re.search(r'fortuner|hilux|imv', lab, re.I)) else 'car'
        sale = next(R[k] for k in range(i, i+3) if any(isinstance(c, str) and c.strip().lower().startswith('sale') for c in R[k]))
        cum = [num(sale[j]) for j, c in enumerate(hdr) if isinstance(c, str) and c.strip().lower().startswith('cumul')]
        tot = sum(num(sale[j]) or 0 for j in cols)
        print(f'{sn}: row {i} {re.sub(" +", " ", lab)[:40]!r} -> {line}; 12 months {tot:.0f}, printed cumulative {cum[0] if cum else None}'
              + ('' if cum and cum[0] == tot else '  <-- differs'))
        for j, (y, m) in cols.items():
            v = num(sale[j])
            if v is not None:
                k = (f'{y}-{m:02d}', line); acc[k] = acc.get(k, 0) + v
rows = {}
for (m, line), v in acc.items():
    rows.setdefault(m, dict(month=m, car=0.0, imv=0.0, source='PAMA workbook'))[line] = v
# July-November 2026 from the November 2026 PDF (row position): car-line Sale row '2,418 2,553 2,655 3,742 3,236 14,604 | 4,283 3,079 3,563 3,496 2,597',
# IMV Sale row '919 847 497 787 597 | 806 950 579 577 503'. The 2025 halves are checked against the workbook below.
pdf_car25, pdf_imv25 = [2418, 2553, 2655, 3742, 3236], [919, 847, 497, 787, 597]
for m, c, v in zip(range(7, 12), [4283, 3079, 3563, 3496, 2597], [806, 950, 579, 577, 503]):
    rows[f'2026-{m:02d}'] = dict(month=f'2026-{m:02d}', car=c, imv=v, source='PAMA Production-Sales-November-2026.pdf, row position')
d = pd.DataFrame(rows.values()).sort_values('month')
d['wu'] = d.car + W*d.imv
chk = d.set_index('month').loc[[f'2025-{m:02d}' for m in range(7, 12)]]
print('PDF 2025 halves match the workbook:', list(chk.car) == pdf_car25, list(chk.imv) == pdf_imv25, list(chk.car), list(chk.imv))
d.to_csv(H/'units_monthly.csv', index=False)
print(len(d), d.month.min(), d.month.max())
q = d.assign(q=pd.PeriodIndex(d.month, freq='M').asfreq('Q')).groupby('q')[['car', 'imv', 'wu']].sum()
print(q.tail(8).to_string())

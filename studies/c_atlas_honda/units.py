"""Honda motorcycles sold per month (PAMA): workbook sheets 2007-08 to 2025-26, then July-November 2026 from the November 2026 PDF
(numbers typed in after matching the July-November 2025 columns of the same row to the workbook). Writes extraction/units_monthly.csv."""
import pathlib, sys, openpyxl, pandas as pd
H = pathlib.Path(__file__).resolve().parent; SRC = H.parent / 'c_millat/data/pama/five-years-12.xlsx'
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
PDF_2025, PDF_2026 = [104579, 126529, 135603, 138558, 140382], [150063, 153236, 167100, 173152, 167062]   # July-November; each row adds up to its printed total


def main():
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True); out = []
    for sn in wb.sheetnames:
        y0 = int(sn[:4]); R = list(wb[sn].iter_rows(values_only=True)); s = lambda c: c.strip().lower() if isinstance(c, str) else ''
        hdr = next(r for r in R[:12] if sum(s(c)[:3] in MON and "'" in s(c) for c in r) >= 12)
        cols = {j: (y0 + (MON[s(c)[:3]] < 7), MON[s(c)[:3]]) for j, c in enumerate(hdr) if s(c)[:3] in MON and "'" in s(c)}
        bike = next(i for i, r in enumerate(R) if any('motor' in s(c) and 'cycle' in s(c) for c in r))
        i = next(k for k in range(bike, len(R)) if any(s(c).startswith('honda') or 'atlas honda' in s(c) for c in R[k]))
        sale = next(R[k] for k in range(i, i + 3) if any(s(c).startswith('sale') for c in R[k]))
        if '--show' in sys.argv: print(sn, [c for c in R[i] if isinstance(c, str)], [c for c in sale if isinstance(c, str)])
        out += [dict(month=f'{y}-{m:02d}', units=int(sale[j]), source=f'PAMA workbook sheet {sn}') for j, (y, m) in cols.items() if isinstance(sale[j], (int, float))]
    d = {r['month']: r['units'] for r in out}
    for m, a, b in zip(range(7, 12), PDF_2025, PDF_2026):
        assert d[f'2025-{m:02d}'] == a, (m, a, d[f'2025-{m:02d}']); out.append(dict(month=f'2026-{m:02d}', units=b, source='PAMA Production-Sales-November-2026.pdf'))
    d = pd.DataFrame(out).drop_duplicates('month').sort_values('month'); d.to_csv(H / 'extraction/units_monthly.csv', index=False)
    print(len(d), d.month.min(), d.month.max())


if __name__ == '__main__': main()

"""Suzuki's own workbooks -> data/units.csv: month, Japan sales, exports from Japan, overseas and Indian production (units; stay local)."""
import pathlib, re
import openpyxl, pandas as pd
H = pathlib.Path(__file__).resolve().parent; U = {}; MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
for f in ('data_16-25', 'data_latest'):
    table = year = cols = None
    for r in openpyxl.load_workbook(H / f'data/{f}.xlsx', data_only=True)['Result'].iter_rows(values_only=True):
        t = ' '.join(str(c) for c in r if isinstance(c, str))
        for k, p in (('prod', 'World Prod'), ('sales', 'World Sales'), ('export', 'Export')):
            if re.match(r'\s*[１２３123]', t) and p in t: table = k
        m = re.search(r'CY\s?(20\d\d)', t)
        if m: year = int(m[1])
        h = {str(c).strip('. ')[:3]: i for i, c in enumerate(r) if isinstance(c, str)}
        if 'Jan' in h and 'Feb' in h: cols = [h.get(x) for x in MON]; continue
        lab = next((x for x in ('Japan', 'India', 'Total') if any(isinstance(c, str) and c.strip() == x for c in r)), None)
        if not (table and year and cols and lab): continue
        for i, c in enumerate(cols):
            if c is not None and isinstance(r[c], (int, float)): U.setdefault(f'{year}-{i+1:02d}', {})[f'{table}_{lab}'] = r[c]
d = pd.DataFrame(U).T.sort_index()
d['overseas_prod'] = d.prod_Total - d.prod_Japan
d = d[['sales_Japan', 'export_Total', 'overseas_prod', 'prod_India', 'sales_India']]; d.index.name = 'month'; d.to_csv(H / 'data/units.csv')
if __name__ == '__main__': print(d.isna().sum().to_dict(), len(d)); print(d.iloc[[0, 1, 38, 51, -2, -1]])

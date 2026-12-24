"""Typing check only (not an input): typed first-printed figures against the company's own later data files (4 March 2021 and the current one). A gap over 0.5% is listed; it can be a typing error or a later restatement."""
import pathlib, re, openpyxl, pandas as pd
H = pathlib.Path(__file__).resolve().parent
T = {n: pd.read_csv(H / f'{n}.csv').set_index('quarter') for n in ('revenue', 'balance', 'sales')}
def rows(wb, start):
    ws = [wb[n] for n in wb.sheetnames if n.startswith(start)][0]; X = list(ws.iter_rows(values_only=True))
    lab = {i: f'20{m[2]}Q{m[1]}' for i, c in enumerate(X[1]) if isinstance(c, str) and (m := re.match(r'(\d)T(\d\d)', c.strip()))}
    return X, lab
def show(name, x, lab, typed, unit=1.0):
    got = {q: float(x[i]) * unit for i, q in lab.items() if isinstance(x[i], (int, float)) and x[i]}; both = [q for q in typed.dropna().index if q in got]
    bad = [(q, float(typed[q]), round(got[q], 1)) for q in both if abs(got[q] / typed[q] - 1) > .005]; print(f'{name}: {len(both)} quarters compared ({min(both)} to {max(both)}), gaps over 0.5%:', bad)
for f in ('base_2021-03-04.xlsx', 'base_2026-09-30.xlsx'):
    wb = openpyxl.load_workbook(H / 'data/xls' / f, data_only=True, read_only=True); print(f)
    X, lab = rows(wb, 'Indic.Fin'); show('group revenue to 2019', X[3], lab, T['revenue'].net[:'2019Q4'], 1e-3)
    for i in range(len(X)):
        if X[i][0] and 'a apropriar' in str(X[i][0]).lower(): print('  ', str(X[i][0])[:50]); show('group balance', X[i], lab, T['balance'].b[:'2021Q2'], 1e-3); break
    X, lab = rows(wb, 'DRE MRV Inc'); show('homes revenue', X[2], lab, T['revenue'].net['2020Q1':], 1e-3)
    for i in range(len(X)):
        if str(X[i][0]).startswith('Receita Bruta de Vendas a'): show('homes balance', X[i], lab, T['balance'].b['2020Q1':], 1e-3); break
    X, lab = rows(wb, 'Dados Oper'); s = T['sales']; k = [i for i in range(len(X)) if str(X[i][0]).startswith('Vendas L') and '(em R$' in str(X[i][0])][:2]
    show('net sales, all lines', X[k[0]], lab, s.net_notice.fillna(s.net_release)[:'2020Q3']); show('net sales, homes', X[k[1]], lab, s.net_notice['2020Q4':])
    g = [i for i in range(len(X)) if str(X[i][0]).startswith('Vendas Brutas (em R$')][0]; show('gross sales', X[g], lab, s.gross)

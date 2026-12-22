"""Quarter averages of USD/CAD (Federal Reserve H.10 daily rates, page saved for the CPKC test) and of the World Bank's iron ore price
(CFR spot, US$/dry t, monthly pink sheet saved for the Antofagasta test). Writes extraction/fx_wb.csv."""
import pathlib, re, openpyxl, pandas as pd
H = pathlib.Path(__file__).resolve().parent
t = (H.parent / 'c_cpkc/data/comb_h10_cad.htm').read_text(encoding='utf-8', errors='replace')
d = re.findall(r'<th[^>]*>\s*(\d{1,2}-[A-Z]{3}-\d{2})\s*</th>\s*<td[^>]*>\s*([0-9.]+)\s*</td>', t)
s = pd.Series([float(v) for _, v in d], index=pd.to_datetime([a for a, _ in d], format='%d-%b-%y')); g = s.groupby(s.index.to_period('Q'))
R = list(openpyxl.load_workbook(H.parent / 'c_antofagasta/data/CMO-Historical-Data-Monthly.xlsx', read_only=True, data_only=True)['Monthly Prices'].iter_rows(values_only=True))
j = next(i for r in R for i, c in enumerate(r) if isinstance(c, str) and c.startswith('Iron ore, cfr'))
w = {pd.Period(r[0].replace('M', '-'), 'M'): r[j] for r in R if isinstance(r[0], str) and re.fullmatch(r'\d{4}M\d{2}', r[0]) and isinstance(r[j], (int, float))}
w = pd.Series(w); wq = w.groupby(w.index.asfreq('Q')).agg(['mean', 'count'])
o = pd.DataFrame(dict(usd_cad=g.mean().round(5), days=g.count(), wb_iron_ore=wq['mean'].round(3), wb_months=wq['count'])).loc['2017Q1':'2026Q4']; o.index.name = 'quarter'
o.to_csv(H / 'extraction/fx_wb.csv'); print(o.iloc[[0, 1, -3, -2, -1]])

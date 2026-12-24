"""City of Nagoya files -> data/city_yen.csv (Chubu Suisan, main market, yen a month; LOCAL ONLY). Prints checks, never a count.
Checks: four product groups against the printed company total and the printed year total; all companies against the printed market total;
yearly files against the monthly file first published for the same month, and against the year-ago figures printed a year later."""
import glob, hashlib, json, pathlib, re, zipfile
import openpyxl, pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H / 'data/city'
n = lambda v: float(v) if isinstance(v, (int, float)) else None
txt = lambda v: re.sub(r'\s+', '', str(v or '')).translate(str.maketrans('０１２３４５６７８９', '0123456789'))
yen = {}; prev = {}; groups = {}; note = []
def close(a, b, what, tol=2):
    if a is None or b is None or abs(a - b) > tol: note.append(f'{what}: differs by {"?" if a is None or b is None else f"{(a / b - 1) * 100:.4f}%"}')
for f in sorted(D.glob('y*.xlsx')):
    y = int(f.stem[1:]); ws = openpyxl.load_workbook(f, data_only=True).worksheets[0]
    head = {txt(c.value): c for r in ws.iter_rows(max_row=6) for c in r if c.value}; col = head['中部水産㈱'].column
    title = ''.join(txt(c.value) for r in ws.iter_rows(max_row=2) for c in r); assert str(y) in title or f'平成{y - 1988}年' in title, (y, title)
    old = y <= 2018; tot = {}
    for r in range(7, 38):
        k = txt(ws.cell(r, 1 if old else 2).value); m = re.fullmatch(r'(\d+)月', k)
        if not (m or k in ('取扱高', '前年取扱高')): continue
        if old:      # total, then four pairs (kilos, yen)
            g = [n(ws.cell(r, col + i).value) or 0 for i in (3, 5, 7, 9)]; t = n(ws.cell(r, col + 1).value); assert txt(ws.cell(7, col + 1).value) == '金額'; close(sum(g), t, f'{y} {k} groups against company total')
        else:        # yen in the row below the month name
            g = [n(ws.cell(r + 1, col + i).value) or 0 for i in range(4)]
            assert [txt(ws.cell(6, col + i).value) for i in range(4)] == ['生鮮水産物', '冷凍水産物', '加工水産物', '加工食料品']
            close(sum(n(ws.cell(r + 1, c).value) or 0 for c in range(6, 18)), n(ws.cell(r + 1, 5).value), f'{y} {k} three companies against market total')
        if m: yen[f'{y}-{int(m[1]):02d}'] = sum(g); groups[f'{y}-{int(m[1]):02d}'] = g
        else: tot[k] = sum(g)
    s = sum(v for k, v in yen.items() if k.startswith(str(y))); assert sum(k.startswith(str(y)) for k in yen) == 12, y
    close(s, tot['取扱高'], f'{y} months against year total'); prev[y] = tot['前年取扱高']
for y in prev:
    if y - 1 in prev: close(prev[y], sum(v for k, v in yen.items() if k.startswith(str(y - 1))), f'{y - 1} total as printed a year later')
made = {}
for f in sorted(D.glob('m*.xlsx')):
    k = f'{f.stem[1:5]}-{f.stem[5:]}'; ws = openpyxl.load_workbook(f, data_only=True).worksheets[0]
    title = ''.join(txt(c.value) for c in ws[1]); assert f'{int(k[:4])}（' in title and f'年{int(k[5:])}月' in title, (k, title)
    col = next(c.column for c in ws[5] if txt(c.value) == '中部水産'); lab = [txt(ws.cell(r, 2).value) for r in (6, 15, 24, 33, 42)]
    assert lab[1:] == ['生鮮水産物', '冷凍水産物', '加工水産物', '加工食料品'] and txt(ws.cell(7, 4).value) == '本年' and txt(ws.cell(10, 4).value) == '前年', (k, lab)
    v, pv = n(ws.cell(7, col).value), n(ws.cell(10, col).value); close(sum(n(ws.cell(r, col).value) or 0 for r in (16, 25, 34, 43)), v, f'{k} groups against company total')
    kg, unit = n(ws.cell(6, col).value), n(ws.cell(8, col).value); assert abs(v / kg / unit - 1) < .01, k
    ago = f'{int(k[:4]) - 1}{k[4:]}'
    if ago in yen: close(pv, yen[ago], f'{ago} as printed a year later')
    if k in yen: close(yen[k], v, f'{k} yearly file against first monthly file')
    else: yen[k] = v; assert k >= '2026'
    z = [i.date_time for i in zipfile.ZipFile(f).infolist() if i.date_time[0] > 1980 and i.date_time[:3] != (2025, 3, 18)]; c = openpyxl.load_workbook(f).properties.modified
    made[k] = (pd.Timestamp(*min(z)[:3]) if z else c.normalize() if c < pd.Timestamp('2026-12-20') else pd.NaT)
out = pd.Series(yen).sort_index(); print(len(out), 'months', out.index[0], 'to', out.index[-1]); assert len(out) == len(pd.period_range(out.index[0], out.index[-1], freq='M'))
pd.DataFrame(dict(month=out.index, yen=out.values.astype('int64'))).to_csv(H / 'data/city_yen.csv', index=False, lineterminator='\n')
print('\n'.join(note) or 'all checks agree'); print('checks made on', len(yen), 'months;', len(note), 'differences')
print('date inside the monthly file, days after the month ended (earliest date stored; the 18 March 2025 re-save of all files is left out):'); print({k: int((v - pd.Period(k, 'M').end_time.normalize()).days) if pd.notna(v) else None for k, v in made.items()})
fp = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(D.glob('*.xlsx')) + [H / 'data/city_yen.csv']}
(H / 'city_fingerprints.json').write_text(json.dumps(fp, indent=1), encoding='utf-8', newline='\n')

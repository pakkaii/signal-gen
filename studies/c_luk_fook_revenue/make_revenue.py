"""Results papers (text saved by ../c_luk_fook) -> documents_revenue.csv (as printed, HK$'000) and revenue.csv (half-years, HK$ m).
rh retail Hong Kong, Macau, overseas; rm retail Mainland; wh wholesale Hong Kong with scrap gold; wm wholesale Mainland; lic licensing."""
import pathlib, re, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; T = H.parent / 'c_luk_fook/data/txt'; D = pd.read_csv(H.parent / 'c_luk_fook/documents.csv'); D = D[(D.company == 'lf') & (D.kind == 'results')]
num = lambda s: [float(x.strip('()').replace(',', '')) if x not in '–—-' else 0. for x in re.findall(r'\([\d,]+\)|[\d,]{2,}|[–—-](?= |$)', s)]
rows = []
for r in D.itertuples():
    if r.date < '2010-06': continue
    y, m = int(r.date[:4]), int(r.date[5:7]); half = m > 8; per = f'{y}-{"09" if half else "03"}'; f = next(T.glob(f'results_lf_{r.date.replace("-", "")}*')); page = '?'; L = []
    for l in re.sub(r'[ \t]+', ' ', f.read_text(encoding='utf-8')).split('\n'):
        if l.startswith('#### page'): page = l.split()[-1]
        L.append((page, l.strip()))
    p0, l = next((p, l) for p, l in L if re.match(r'(Revenue|Turnover) (\d )?[\d,]{7,} [\d,]{7,}', l)); total, prior = [float(x.replace(',', '')) for x in re.findall(r'[\d,]{7,}', l)[:2]]
    d = dict(period=per, months=6 if half else 12, released=r.date, revenue=total, printed_a_year_earlier=prior, page_total=p0, link='https://www1.hkexnews.hk' + r.link, note='')
    if r.date == '2013-11-27': d |= dict(rh=7741824, rm=897873, wh=211725, wm=891742, lic=322989, page_segments='12', note='segment page is upside down in the file; read by eye')
    elif r.date == '2012-11-29':
        i = next(i for i, (p, l) in enumerate(L) if l.startswith('Sales of merchandises')); a = num(L[i + 2][1]); scrap = num(L[i + 4][1].split('bullion')[1])[2]
        d |= dict(rh=a[0], rm=a[1], wh=scrap, wm=a[2], page_segments=L[i][0], note='one wholesale segment: scrap gold put in Hong Kong, the rest in the Mainland'); d['lic'] = total - sum(d[k] for k in ('rh', 'rm', 'wh', 'wm'))
        roy = sum(num(l)[-1] for p, l in L[i:i + 9] if re.match(r'Royalty|Consultancy', l)); assert roy == d['lic'], (roy, d['lic'])
    elif r.date > '2013':
        i = next(i for i, (p, l) in enumerate(L) if re.match(r'Sales to external customers [\d,]{7,}', l)); j = next(j for j in range(i, i + 8) if L[j][1].startswith('Inter-segment')); a = num(L[j - 1][1]); assert len(a) >= 6, a
        lic = 0
        for k in range(j, j + 12):
            if re.match(r'Royalty|Consultancy', L[k][1]): lic += num(L[k][1])[-1] if num(L[k][1]) and num(L[k][1])[-1] > 1000 else num(L[k + 1][1])[-1]
            if L[k][1].startswith('Total'): break
        assert abs(sum(a[:4]) - a[-1]) <= 2 and abs(a[-1] + lic - total) <= 2, (r.date, a, lic, total); d |= dict(rh=a[0], rm=a[1], wh=a[2], wm=a[3], lic=lic, page_segments=L[i][0])
    rows.append(d)
E = pd.DataFrame(rows).set_index('period'); E.to_csv(H / 'documents_revenue.csv'); c = ['rh', 'rm', 'wh', 'wm', 'lic']; out = []
for p in E.index:
    e = E.loc[p]
    if e.months == 6: out.append(dict(half=p, value=e.revenue / 1000, **{k: e[k] / 1000 for k in c}, release_date=e.released, link=e.link, page=e.page_total, note=e.note)); continue
    b = f'{int(p[:4]) - 1}-09'
    if b in E.index: o = E.loc[b]; out.append(dict(half=p, value=(e.revenue - o.revenue) / 1000, **{k: (e[k] - o[k]) / 1000 for k in c}, release_date=e.released, link=e.link, page=e.page_total, note='year less first half' + ('; ' + o.note if o.note.startswith('one') else '')))
R = pd.DataFrame(out).sort_values('half'); R.to_csv(H / 'revenue.csv', index=False, float_format='%.3f'); print(R.drop(columns=['link', 'note', 'page']).round(0).to_string(index=False))
for p in E.index:                                                                             # were comparatives restated a year later?
    q = f'{int(p[:4]) + 1}{p[4:]}'
    if q in E.index and E.printed_a_year_earlier[q] != E.revenue[p]: print('restated later:', p, E.revenue[p], E.printed_a_year_earlier[q])
old = pd.read_csv(H.parent / 'c_luk_fook/raw.csv'); old = old[old.company == 'lf'].set_index('period'); print('older study, same total:', sum(abs(float(old.revenue[p]) * (1000 if old.revenue[p] < 1e5 else 1) - E.revenue[p]) < 600 for p in E.index if p in old.index), 'of', sum(p in old.index for p in E.index), list(old.index[-3:]))

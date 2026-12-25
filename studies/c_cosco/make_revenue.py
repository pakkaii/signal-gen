"""Reads the parent's revenue from the saved papers -> cumulative.csv (every running total as printed), revenue.csv (quarters, RMB million, first printing) and shares.csv.
Rules in frozen_choices.json: first and third quarter straight from the quarterly reports; second = half-year less first; fourth = year less nine months; sales of discontinued operations added back in the half-year and yearly papers."""
import csv, pathlib, re, sys, pypdfium2
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent
DOC = [r for r in csv.DictReader(open(H / 'documents.csv', encoding='utf-8')) if r['kind'] in ('quarterly', 'results', 'alerts')]
num = lambda s: [float(x.replace(',', '')) for x in re.findall(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?', s)]
def pages(f):
    t = (H / 'data/txt' / f"{f.replace('/', '_')[:-4]}.txt").read_text(encoding='utf-8'); return re.split(r'#### page \w\w \d+\n', t)[1:]
C, S = {}, []
def put(k, v, r, page, how):
    if k not in C: C[k] = dict(total=k, value=round(v, 3), date=r['date'], time_hk=r['time_hk'], page=page, how=how, link='https://www1.hkexnews.hk' + r['link'])
    else: print('second printing', k, round(v, 1), 'v', C[k]['value'])
for r in sorted(DOC, key=lambda r: (r['date'], r['time_hk'])):
    y = int(r['date'][:4]); m = int(r['date'][5:7])
    if r['kind'] == 'alerts':
        if 'PRELIMINARY RESULTS' not in r['title'].upper(): continue
        for i, p in enumerate(pages(r['file']), 1):
            l = re.search(r'Operating revenue ([\d,.]+) ([\d,.]+)', p)
            if l: v = num(l[1])[0]; u = re.search(r'Unit: ?RMB ?([^\n]*)', p, re.I); print(r['date'], 'preliminary', l[0], '| unit:', u and u[1]); v *= 100 if v < 50000 else 1; put(f'{y - 1}FY', v, r, i, 'preliminary results'); break
    elif r['kind'] == 'quarterly':
        if 'FURTHER INFORMATION' in r['title'].upper(): continue
        P = pages(r['file']); hit = [(i, num(l)) for i, p in enumerate(P, 1) for l in p.split('\n') if re.search(r'total *(operating *revenue|revenue *from *operations)', l, re.I) and len(num(l)) >= 2][0]
        i, v = hit
        if m < 7: put(f'{y}Q1', v[0] / 1e6, r, i, 'first quarter')
        elif len(v) == 4: put(f'{y}Q3', v[0] / 1e6, r, i, 'third quarter as printed'); put(f'{y}9M', v[2] / 1e6, r, i, 'nine months')
        else:
            put(f'{y}9M', v[0] / 1e6, r, i, 'nine months'); T = [x.get_textpage().get_text_range() for x in pypdfium2.PdfDocument(H / 'data' / r['file'])]   # third quarter: key table (turned page in some years)
            for j, t in enumerate(T[:6], 1):
                l = re.search(r'Operating revenue[^\d\n]*([\d,]+\.\d\d)[^\n]*', t); w = [x for x in num(l[0]) if x > 1e9] if l else []
                if v[0] in w: put(f'{y}Q3', w[0] / 1e6, r, j, 'third quarter as printed'); break
            else: print('NO printed third quarter', r['file'])
    else:
        P = pages(r['file']); 
        for i, p in enumerate(P, 1):
            m2 = re.search(r'[Re ]*venues? *\(from *external *(?:\n)? *customers *\)(?:\(#*\))*([^\n]*)', p, re.I)
            if m2 and len(num(m2[1])) >= 3: v = num(m2[1]); break
        parts = [k for k in range(2, len(v)) if abs(sum(v[:k]) - v[k]) <= 3]; k = parts[0]; sub = v[k]; rest = v[k + 1:]                # sub-total of the continuing units; then discontinued ones (and, 2018 to 2020, a group total)
        tot = sub if not rest else (rest[-1] if rest[-1] > sub else sub + rest[-1]); disc = tot - sub
        key = f'{y - 1}FY' if m < 7 else f'{y}H1'; put(key, tot / 1e3, r, i, 'segment table' + (f', incl. {disc / 1e3:.1f} of discontinued operations' if disc else ''))
        hl = [num(l)[0] for q in P for l in q.split('\n') if re.match(r'\s*revenues?\b', l, re.I) and len(num(l)) >= 2][:1]
        if not hl or abs(hl[0] - sub) > 1: print('headline differs', key, hl, sub)
        S.append(dict(public=r['date'], paper=key, container=v[0], total=sub, page=i, link='https://www1.hkexnews.hk' + r['link']))
rows = []
def add(q, v, src, how): d = max(src, key=lambda s: (C[s]['date'], C[s]['time_hk'])); rows.append(dict(period=q, value=round(v, 2), unit='RMB million', release_date=C[d]['date'], time_hk=C[d]['time_hk'], how=how, link=C[d]['link'], page=C[d]['page']))
for y in range(2013, 2027):
    g = lambda s: C[f'{y}{s}']['value'] if f'{y}{s}' in C else None
    if g('Q1'): add(f'{y}Q1', g('Q1'), [f'{y}Q1'], 'as printed')
    if g('Q1') and g('H1'): add(f'{y}Q2', g('H1') - g('Q1'), [f'{y}H1'], 'half-year less first quarter')
    if g('Q3'): add(f'{y}Q3', g('Q3'), [f'{y}Q3'], 'as printed')
    if g('FY') and g('9M'): add(f'{y}Q4', g('FY') - g('9M'), [f'{y}FY'], 'year less nine months')
    if g('H1') and g('Q3'): print(f"{y}: half-year printed v nine months less third quarter: {(g('H1') / (g('9M') - g('Q3')) - 1) * 100:+.2f}%")
for n, L in (('cumulative.csv', sorted(C.values(), key=lambda c: c['date'])), ('revenue.csv', rows), ('shares.csv', S)):
    with open(H / n, 'w', newline='', encoding='utf-8') as h: w = csv.DictWriter(h, list(L[0])); w.writeheader(); w.writerows(L)
print(len(rows), 'quarters', rows[0]['period'], 'to', rows[-1]['period'], '; missing since 2013Q3:', [f'{y}Q{q}' for y in range(2014, 2027) for q in (1, 2, 3, 4) if f'{y}Q{q}' not in [r['period'] for r in rows]])

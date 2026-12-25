"""Screening only: stock days, LIFO tags and number of quarters. No revenue, gross profit or margin is read or printed."""
import json, glob, sys, pathlib, datetime as dt, statistics as st
D = pathlib.Path(__file__).resolve().parent / 'data/sec'
for f in sorted(D.glob('*_facts.json')):
    t = f.name[:-11]; d = json.load(open(f, encoding='utf-8')); g = d['facts'].get('us-gaap', {}); s = json.load(open(D / f'{t}_sub.json', encoding='utf-8'))
    inv = {x['end']: x['val'] for x in g.get('InventoryNet', {}).get('units', {}).get('USD', [])}
    out = []; tags = [k for k in g if k.startswith('CostOf') and any(w in k for w in ('Goods', 'Revenue', 'Sales'))]
    q = {}
    for k in tags:
        for x in g[k].get('units', {}).get('USD', []):
            if 80 < (dt.date.fromisoformat(x['end']) - dt.date.fromisoformat(x['start'])).days < 100: q.setdefault(x['end'], x['val'])
    for e in sorted(q):
        if e in inv and q[e]: out.append((e, round(inv[e] / q[e] * 91)))
    yr = {}
    for e, v in out: yr.setdefault(e[:4], []).append(v)
    lifo = {k: len(g[k]['units'].get('USD', [])) for k in g if 'LIFO' in k}
    gp = len({x['end'] for x in g.get('GrossProfit', {}).get('units', {}).get('USD', []) if 'start' in x and 80 < (dt.date.fromisoformat(x['end']) - dt.date.fromisoformat(x['start'])).days < 100})
    print(t, d['entityName'], '| FY end', s['fiscalYearEnd'], '| quarters with cost', len(q), min(q, default=''), max(q, default=''), '| gross profit tag quarters', gp, '| LIFO tags', lifo, '| cost tags', tags)
    print('    stock days by year', {y: round(st.mean(v)) for y, v in yr.items()})

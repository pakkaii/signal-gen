"""Every profit alert or 'estimated results' announcement from 2011 on (added after the review): does any print revenue before our forecast date?"""
import json, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
for co in ('shenhua', 'chinacoal'):
    l = json.load(open(net.DATA / f'list_{co}.json', encoding='utf-8'))['result']; l = json.loads(l) if isinstance(l, str) else l
    for e in l:
        t, d = e['TITLE'], e['DATE_TIME']; y = int(d[6:10])
        if y < 2011 or not re.search(r'profit alert|profit warning|estimated results|preliminary financial data|^announcement[-, ]+inside information$|^inside information announcement$', t.strip(), re.I): continue
        p = net.DATA / f'alerts/{co}/{d[6:10]}-{d[3:5]}-{d[:2]}_{pathlib.Path(e["FILE_LINK"]).name}'
        st, h, b = net.fetch('https://www1.hkexnews.hk' + e['FILE_LINK'], p); print(p.name, st, t, flush=True)
        if st != 200: sys.exit('stop')

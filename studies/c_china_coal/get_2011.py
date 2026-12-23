"""Three more Shenhua notices (January, February and May 2011): the March 2011 notice prints no year-to-date, so the first quarter is the sum of its months."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
t = open(net.DATA / 'list_shenhua.json', encoding='utf-8').read(); l = json.loads(t); l = l if isinstance(l, list) else l.get('result', [])
if isinstance(l, str): l = json.loads(l)
n = 0
for e in l:
    s = json.dumps(e)
    if re.search(r'(JANUARY|FEBRUARY|MAY) (OF )?2011', s, re.I) and 'OPERATIONAL' in s.upper():
        u = re.search(r'/listedco/[^"]+\.pdf', s)[0]; m = re.search(r'(JANUARY|FEBRUARY|MAY)', s, re.I)[1].lower()
        st, h, b = net.fetch('https://www1.hkexnews.hk' + u, net.DATA / f'y2011/{m}.pdf'); print(m, u, st); n += 1
        if st != 200: sys.exit('stop')
print(n)

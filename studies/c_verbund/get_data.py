"""Downloads Energy-Charts Austrian generation (2015 on) and Verbund's results press releases. Keeps files already saved.
Polite: one request at a time per host, 7 s apart, generic name (net.py)."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
D = net.DATA
for y in range(2015, 2027):
    p = D/f'ec_at_{y}.json'
    if not p.exists():
        s, h, b = net.fetch(f'https://api.energy-charts.info/public_power?country=at&start={y-1}-12-31&end={y+1}-01-01', p); print('energy-charts', y, s, len(b), flush=True)
L = re.findall(r'<loc>([^<]+)</loc>', (D/'sitemap_en.xml').read_text(encoding='utf-8'))
want = [u for u in L if '/press-releases/' in u and int(u.split('/press-releases/')[1][:4]) >= 2014 and re.search(r'(?i)result|quarter|annual|ad-?hoc|outlook-fy|inside|insider|half-year|fy-20', u) and not re.search(r'world-energy|vorstand|anleihe|mellach|thermal|dividende', u)]
for u in want:
    p = D/'pr'/(re.sub(r'\W+', '_', u.split('/press-releases/')[1])+'.html'); p.parent.mkdir(exist_ok=True)
    if not p.exists():
        s, h, b = net.fetch(u, p); print('verbund', s, len(b), u.split('/press-releases/')[1], flush=True)
print('done', len(want))

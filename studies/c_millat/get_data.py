"""Downloads Millat Tractors' quarterly, half-year and annual reports listed on millat.com.pk/investors/annual-reports/
(saved as data/probe/ar.html), one at a time, 7 s apart. robots.txt allows all."""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
t = (net.DATA/'probe'/'ar.html').read_text(encoding='utf-8', errors='replace')
L = sorted(set(re.findall(r'(?:href|src)="([^"]+\.pdf)"', t)))
keep = [l for l in L if re.search(r'qtr|quarter|half|annual|AR[-_]|_AR_|AR-20|Report-2026|30-September|MTL-1stQtr|MTL-Dec22|3rdQtr|Dec_31|accounts', l, re.I)
        and not re.search(r'through-Email|Circular|circular|urdu|AGM|Glance|NEWS|account_e-mail|Binder', l, re.I)]
seen = set()
for l in keep:
    u = l if l.startswith('http') else 'https://www.millat.com.pk' + l
    u = u.replace('https://millat.com.pk', 'https://www.millat.com.pk').replace('/wordpress/wp-content', '/wp-content')
    name = u.rsplit('/', 1)[-1]
    if name in seen: continue
    seen.add(name)
    s, h, b = net.fetch(u, net.DATA/'reports'/name)
    print(s, len(b), name, flush=True)
    if s in (401, 403, 429): sys.exit('refused')
print('done', len(seen))

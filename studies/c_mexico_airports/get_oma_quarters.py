"""OMA: the monthly traffic report for each quarter's last month, from the newsroom (one request every 10 s). Used to check the quarterly reports' counts."""
import glob, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
L = set()
for f in glob.glob(str(net.DATA / 'oma_l*.html')): L |= set(re.findall(r'news\.oma\.aero(/news/[a-z0-9-]*passenger-traffic[a-z0-9-]*\.html)', open(f, encoding='utf-8', errors='replace').read()))
L = sorted(u for u in L if re.search(r'(march|june|september|december)-20\d\d', u)); print(len(L), flush=True)
for u in L:
    m = re.search(r'(march|june|september|december)-(20\d\d)', u)
    s, h, b = net.fetch('https://news.oma.aero' + u, net.DATA / f'oma_q/{m[2]}_{m[1]}.html')
    if s != 200: sys.exit(f'{s} {u}: stop')
print('done')

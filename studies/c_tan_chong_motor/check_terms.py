"""Terms pages of the hosts whose robots file is open. No data pages opened; digits masked."""
import net, sys, re, html
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
def tx(b):
    t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', b.decode('utf8', 'replace')); return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
def f(u):
    s, hd, b = net.fetch(u); t = b.decode('utf8', 'replace')
    links = sorted(set(x for x in re.findall(r'href="([^"]+)"', t) if re.search(r'term|disclaim|legal|condition|copyright', x, re.I)))
    x = re.sub(r'\d', '#', tx(b)); hits = [x[max(0, m.start()-200):m.end()+350] for m in re.finditer(r'(?i)scrap|automated|robot|non-commercial|personal use|reproduc|data min', x)][:7]
    return f'=== {u} {s} {len(b)}\nlinks {links[:10]}\n' + '\n--'.join(hits)
U = sys.argv[1:]
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(f, U): print(r)

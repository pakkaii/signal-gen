"""Downloads Verbund's interim reports (quarter 1, quarters 1-2, quarters 1-3) and annual reports (the March one) from 2013 on,
using the list in data/publications.json (the site's own publication list). Keeps files already saved."""
import sys, json, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
A = json.loads((net.DATA/'publications.json').read_text())
pick = []
for i in A:
    t = (i['title'] or '').strip(); y = int(i['date'].split('.')[-1])
    if y < 2014 and not t.startswith('Annual Report 2013'): continue
    if re.match(r'(?i)interim report quarter', t) or re.match(r'(?i)(integrated )?annual report 20\d\d$', t): pick.append(i)
for i in pick:
    d, m, y = i['date'].split('.'); name = f"{y}-{int(m):02d}-{int(d):02d}_" + re.sub(r'\W+', '_', i['title'].strip())[:60] + '.pdf'
    p = net.DATA/'reports'/name; p.parent.mkdir(exist_ok=True)
    if not p.exists():
        s, h, b = net.fetch('https://www.verbund.com' + i['pdfLink'], p); print(s, len(b), name, flush=True)
print('done', len(pick))

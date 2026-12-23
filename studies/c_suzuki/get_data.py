"""Downloads from globalsuzuki.com, one request at a time, 10 s apart, stop at any refusal. Files stay local (personal use).
Needs data/fr.html (list of results documents) and data/release.xml (list of notices)."""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
D = net.DATA; B = 'https://www.globalsuzuki.com'; s = open(D / 'fr.html', encoding='utf-8', errors='replace').read()
L = sorted(set(re.findall(r'href="(/ir/library/financialresults/pdf/\d{4}/[^"]+\.pdf)"', s)))
docs = [x for x in L if int(x.split('/')[5]) >= 2014 and re.search(r'financial_reference|financial_revision', x)] + [x for x in L if x.split('/')[5] in ('2015', '2016') and 'financial_summary' in x]
x = open(D / 'release.xml', encoding='utf-8', errors='replace').read(); M = 'January February March April May June July August September October November December'.split(); N = []
for l, d, m in re.findall(r'(?s)<article>.*?<link>(.*?)</link>.*?<date>(.*?)</date>.*?<message>(.*?)</message>', x):
    m = html.unescape(m); l = l.strip(); d = re.sub('<.*?>', '', d).strip(); y = int((re.search(r'/(\d{4})/', l) or [0, 0])[1])
    if y >= 2016 and re.search(r'(production|sales).*figure', m, re.I):
        mo = M.index(d.split()[0]) + 1; N.append(dict(notice=f'{y}-{mo:02d}-{int(d.split()[1]):02d}', title=re.sub(r'\s+', ' ', m).strip(), link=l))
json.dump(N, open(D / 'notices.json', 'w', encoding='utf-8'), indent=1)
q = [n for n in N if int(n['notice'][5:7]) in (1, 4, 7, 10)]; print(len(docs), len(N), len(q), flush=True)
if '--list' in sys.argv: sys.exit()
for l, f in [(l, 'fin/' + '_'.join(l.split('/')[-2:])) for l in docs] + [(n['link'], 'notices/' + n['notice'] + '.html') for n in q]:
    st, h, b = net.fetch(B + l, D / f)
    if st != 200: print(st, l, flush=True)
    if st in (401, 403, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)

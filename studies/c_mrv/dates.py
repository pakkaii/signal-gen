"""Print dates inside each document ('Belo Horizonte, 12 de maio de 2015'), compared with the site's list. Writes dates.csv."""
import csv, json, pathlib, re
H = pathlib.Path(__file__).resolve().parent
M = {m: i for i, m in enumerate('janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(), 1)}; M['marco'] = 3
m = json.loads((H / 'data/catalogue_pt_BR.json').read_text(encoding='utf-8'))['data']['document_metas']
K = {'central_de_resultados_previa': 'previa', 'central_de_resultados_release': 'release'}
rows = []
for d in sorted((x for x in m if x['category_internal_name'] in K and (x['file_year'] or 0) >= 2013), key=lambda x: (x['file_year'], x['file_quarter'], x['category_internal_name'])):
    n = f"{d['file_year']}Q{d['file_quarter']}_{K[d['category_internal_name']]}"; f = H / f'data/txt/{n}.txt'
    if not f.exists(): continue
    t = f.read_text(encoding='utf-8'); lab = f"{d['file_quarter']}T{str(d['file_year'])[2:]}"
    g = [(int(y), M[a.lower()], int(k)) for k, a, y in re.findall(r'(\d{1,2})[ºo°]?\s+de\s+([A-Za-zç]+)\s+(?:de\s+)?(20\d\d)', t[:9000]) if a.lower() in M]
    bh = re.search(r'Belo Horizonte,\s*(\d{1,2})[ºo°]?\s+de\s+([A-Za-zç]+)\s+(?:de\s+)?(20\d\d)', t)
    if bh and bh[2].lower() in M: g = [(int(bh[3]), M[bh[2].lower()], int(bh[1]))]
    rows.append([n[:6], n[7:], '%d-%02d-%02d' % g[0] if g else '', 'Belo Horizonte line' if bh else 'first date in text' if g else '', d['file_published_date'][:10], t[:3000].count(lab), d['file_url'] or d['link_url']])
with open(H / 'dates.csv', 'w', newline='', encoding='utf-8') as f: w = csv.writer(f); w.writerow(['quarter', 'kind', 'date_inside', 'how', 'date_on_site_list', 'label_seen', 'url']); w.writerows(rows)
for r in rows:
    if r[2] != r[4] or 'Belo' not in r[3] or not r[5]: print(*r[:6])

"""Print dates inside each document ('Belo Horizonte, 12 de janeiro de 2016') and quarter named; compares with the site's list. Writes dates.csv."""
import csv, json, pathlib, re
H = pathlib.Path(__file__).resolve().parent
M = {m: i for i, m in enumerate('janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(), 1)}; M['marco'] = 3
m = json.loads((H / 'data/catalogue_pt_BR.json').read_text(encoding='utf-8'))['data']['document_metas']
K = {'central_de_resultados_previa_operacional': 'previa', 'central_de_resultados_release_de_resultados': 'release'}
rows = []
for d in sorted((x for x in m if x['category_internal_name'] in K and x['file_year'] >= 2013), key=lambda x: (x['file_year'], x['file_quarter'], x['category_internal_name'])):
    n = f"{d['file_year']}Q{d['file_quarter']}_{K[d['category_internal_name']]}"; f = H / f'data/txt/{n}.txt'
    if not f.exists(): continue
    t = f.read_text(encoding='utf-8'); lab = f"{d['file_quarter']}T{str(d['file_year'])[2:]}"
    g = re.search(r'(\d{1,2})[ºo°]?\s+de\s+([A-Za-zç]+)\s+de\s+(20\d\d)', t[:6000])
    iso = f'{g[3]}-{M[g[2].lower()]:02d}-{int(g[1]):02d}' if g and g[2].lower() in M else ''
    rows.append([n[:6], n[7:], iso, d['file_published_date'][:10], t[:3000].count(lab), d['file_url'] or d['link_url']])
with open(H / 'dates.csv', 'w', newline='', encoding='utf-8') as f: w = csv.writer(f); w.writerow(['quarter', 'kind', 'date_inside', 'date_on_site_list', 'label_seen', 'url']); w.writerows(rows)
for r in rows: print(*r[:5])

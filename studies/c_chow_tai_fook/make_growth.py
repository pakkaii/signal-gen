"""Growth printed in each quarter's operating update -> data/growth.csv (local; HKEX terms), timing part -> updates_used.csv (committed, with a fingerprint of the local table)."""
import csv, hashlib, pathlib, re
H = pathlib.Path(__file__).resolve().parent; D = {r['file'][8:-4]: r for r in csv.DictReader(open(H / 'documents.csv', encoding='utf-8')) if r['kind'] == 'updates'}
MQ = {'JUNE': 2, 'SEPTEMBER': 3, 'DECEMBER': 4, 'MARCH': 1}; rows = {}; num = r'\(?[-–+]?\d+(?:\.\d)?%\)?'
def f(s): x = float(re.sub(r'[^\d.]', '', s)); return -x if s[0] in '-–(' else x
for k in sorted(D):
    t = (H / f'data/txt/updates_{k}.txt').read_text(encoding='utf-8'); m = re.search(r'THREE MONTHS ENDED \d+ (JUNE|SEPTEMBER|DECEMBER|MARCH) (20\d\d)', t)
    if not m: print('not a quarter:', k); continue
    q = f'{m[2]}Q{MQ[m[1]]}'; L = t.split('\n'); one = ''
    if q in rows or q < '2013Q2': print('skipped:', k, q); continue
    rev = next((l for l in L if l.startswith('Revenue growth')), None); rsv = next((l for l in L if l.startswith('Retail Sales Value') and 'growth' in l), None); two = next((l for l in L if l.startswith('RSV growth')), None)
    a = [f(x) for x in re.findall(num, (rev or rsv).split('growth', 1)[1])]; b = [f(x) for x in re.findall(num, two)] if two else None
    ml, ot, gr = (b[0], b[1], a[0]) if b else (a[0], a[1], a[2] if len(a) > 2 else '')
    assert len(a) == (1 if b else len(a)) and (b is None or len(b) == 2) and len(a) in (1, 2, 3)
    flat = re.sub(r'\s+', ' ', t); basis = 'local' if 'respective functional currencies' in flat else 'hkd'
    rows[q] = [q, D[k]['date'], D[k]['time_hk'], 'revenue' if rev else 'rsv', basis, 'stated' if basis == 'local' or 'current exchange rates' in flat else 'assumed', ml, ot, gr, D[k]['link']]
R = [rows[q] for q in sorted(rows)]; head = ['quarter', 'notice', 'time_hk', 'kind', 'basis', 'basis_from', 'ml', 'other', 'group', 'link']; assert len(R) == 54, len(R)
with open(H / 'data/growth.csv', 'w', newline='', encoding='utf-8') as h: w = csv.writer(h); w.writerow(head); w.writerows(R)
s = hashlib.sha256((H / 'data/growth.csv').read_bytes()).hexdigest()
with open(H / 'updates_used.csv', 'w', newline='', encoding='utf-8') as h: w = csv.writer(h); w.writerow([head[i] for i in (0, 1, 2, 3, 4, 5, 9)] + ['growth_table_sha256']); w.writerows([[r[i] for i in (0, 1, 2, 3, 4, 5, 9)] + [s if r is R[0] else ''] for r in R])
for r in R: print(*r[:9])

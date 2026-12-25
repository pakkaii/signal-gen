"""Operating-data files -> data/volumes.csv (local only): file month, kind (teu = thousand containers, bulk = thousand tonnes), terminal, half-year to date, same months a year ago as printed there."""
import csv, pathlib, re
H = pathlib.Path(__file__).resolve().parent; rows = []; NUM = r'(?:-|n/a|-?[\d,]+(?:\.\d+)?%?)'
for f in sorted((H / 'data/txt').glob('volumes_*.txt')):
    kind = None
    for l in f.read_text(encoding='utf-8').split('\n'):
        l = re.sub(r'<note ?\d+>', '', l.strip())
        if re.search(r'Container Terminal Volume', l): kind = 'teu'; continue
        if re.search(r'Bulk Cargo Volume', l): kind = 'bulk'; continue
        m = re.match(rf'(.+?)\s+({NUM}(?:\s+{NUM}){{4,7}})$', l)
        if not kind or not m or re.search('YTD|^FY|^20', l): continue
        n = [None if x in ('n/a',) else 0.0 if x == '-' else x if x.endswith('%') else float(x.replace(',', '')) for x in m[2].split()]
        rows.append([f.stem[8:], kind, m[1].strip().replace('  ', ' '), n[1], n[3]])
F = {f.stem[6:] for f in (H / 'data/txt').glob('first_*.txt')}
with open(H / 'data/volumes.csv', 'w', newline='', encoding='utf-8') as h: w = csv.writer(h); w.writerow(['file', 'kind', 'terminal', 'ytd', 'ytd_yearago']); w.writerows(rows)
if __name__ == '__main__':
    import collections; c = collections.defaultdict(list)
    for r in rows: c[r[1], r[2]].append(r[0])
    print(len(rows)); print(*[f'{k}: {len(v)} {v[0]}..{v[-1]}' for k, v in sorted(c.items())], sep='\n')

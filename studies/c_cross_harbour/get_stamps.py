"""When was each month's digest published? File stamps (Last-Modified, HEAD requests only) of the digest's month pages (2018 on) and month PDFs (to 2017) on www.td.gov.hk, 10 s apart."""
import csv, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
b = open(net.DATA / 'digest_index.html', encoding='utf-8').read(); U = {}
for h in re.findall(r'href="([^"]+)"', b):
    m = re.search(r'/(20\d{4})/index\.html$', h); n = re.search(r'content_\d+/(\d\d)(\d\d)\.pdf$', h)
    if m: U[m[1]] = h
    elif n and 13 <= int(n[1]) <= 17: U['20' + n[1] + n[2]] = h
print(len(U), sorted(set(f'{y}{m:02}' for y in range(2013, 2027) for m in range(1, 13)) - set(U)))
out = net.HERE / 'digest_stamps_raw.csv'; done = {r['month'] for r in csv.DictReader(open(out))} if out.exists() else set()
with open(out, 'a', newline='') as f:
    w = csv.writer(f)
    if not done: w.writerow(['month', 'status', 'last_modified', 'url'])
    for k in sorted(U):
        if k in done or k[4:] not in ('03', '04', '05', '06', '10', '11', '12'): continue
        s, h, _ = net.fetch('https://www.td.gov.hk/' + U[k].lstrip('/') if not U[k].startswith('http') else U[k], head=True)
        w.writerow([k, s, next((v for a, v in h.items() if a.lower() == 'last-modified'), ''), U[k]]); f.flush()
        if s in (401, 403, 418, 429): sys.exit('refused')
print('done')

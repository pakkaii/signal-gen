"""Downloads (1) MARA's monthly production releases listed in ir.mara.com's sitemap, and (2) the block history of MARA Pool from the
mempool.space public API, paged backwards from today to April 2021. One request at a time per host, 7 s apart. Usage: get_data.py releases | pool"""
import sys, re, json, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
D = net.DATA
if sys.argv[1] == 'releases':
    t = (D/'sitemap.xml').read_text(encoding='utf-8', errors='replace')
    for u in re.findall(r'<loc>([^<]+)</loc>', t):
        if not re.search(r'(?i)production', u): continue
        n = re.search(r'/detail/(\d+)/', u)[1]; p = D/'releases'/f'{n}.html'; p.parent.mkdir(parents=True, exist_ok=True)
        s, h, b = net.fetch(u, p); print('release', n, s, len(b), flush=True)
        if s in (401, 403, 429): sys.exit('refused')
else:
    B = 'https://mempool.space/api/v1/mining/pool/marapool/blocks'; url = B; i = 0
    stop = dt.datetime(2021, 3, 31, tzinfo=dt.timezone.utc).timestamp()
    while True:
        p = D/'pool'/f'page_{i:04d}.json'; p.parent.mkdir(parents=True, exist_ok=True)
        s, h, b = net.fetch(url, p, refresh=(i == 0))
        if s in (401, 403, 429): sys.exit(f'refused {s}')
        if s != 200: print('stop', s, url); break
        blocks = json.loads(b)
        if not blocks: break
        lo = min(x['height'] for x in blocks); ts = min(x['timestamp'] for x in blocks)
        print('page', i, len(blocks), lo, dt.datetime.fromtimestamp(ts, dt.timezone.utc).date(), flush=True)
        if ts < stop: break
        url = f'{B}/{lo}'; i += 1
print('done')

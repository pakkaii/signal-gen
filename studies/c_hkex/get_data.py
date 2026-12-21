"""Downloads, one request at a time (10 s apart per host, research-script/1.0), stopping at any refusal (401/403/429):
1. HKEX's results announcements 2008-2026 (Q1, interim, Q3 and final) from HKEXnews, listed by data/hkex_list.json
   (the title search for stock 00388, HKEXnews internal id 781). Access to HKEX's sites rests on the permission for this research
   that the owner reported on 21 Dec 2026 (HKEX's terms otherwise forbid scripted access).
2. HKEX's securities statistics archive: the index JSON and each 5-year daily trading-value file.
3. HKMA daily HIBOR fixings (api.hkma.gov.hk, hk-interbank-ir-daily, segment hibor.fixing), 2007 on, in pages of 1,000 rows.
   HKMA terms: non-commercial use with attribution."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
sys.stdout.reconfigure(encoding='utf-8')
D = net.DATA


def get(url, dest):
    s, h, b = net.fetch(url, dest)
    print(s, len(b), dest.name, flush=True)
    if s in (401, 403, 429):
        sys.exit('refused: stop, not retried')
    return s, b


# 1. results announcements
rows = json.loads(json.load(open(D/'hkex_list.json', encoding='utf-8'))['result'])
pat = r'quarterly results|first quarter results|third quarter results|interim results|final results'
keep = [x for x in rows if re.search(pat, x['TITLE'], re.I) and not re.search(r'presentation', x['TITLE'], re.I)]
json.dump([{'date': x['DATE_TIME'], 'title': x['TITLE'], 'link': x['FILE_LINK']} for x in keep],
          open(D/'announcements.json', 'w', encoding='utf-8'), indent=1)
print('announcements:', len(keep))
for x in keep:
    get('https://www1.hkexnews.hk' + x['FILE_LINK'], D/'reports'/x['FILE_LINK'].rsplit('/', 1)[1])

# 2. turnover archive
base = 'https://www.hkex.com.hk/eng/stat/smstat/mthbull/'
s, b = get(base + 'rpt_data_statistics_archive_trading_data.json', D/'turnover'/'index.json')
names = sorted(set(re.findall(r'rpt_data_statistics_archive_trading_data_\d{4}_\d{4}\.json', b.decode('utf-8', 'replace'))))
print('archive files:', names)
for n in names:
    if int(n.split('_')[-1][:4]) >= 2007:
        get(base + n, D/'turnover'/n)

# 3. HIBOR fixings
api = 'https://api.hkma.gov.hk/public/market-data-and-statistics/monthly-statistical-bulletin/er-ir/hk-interbank-ir-daily'
off = 0
while True:
    u = f'{api}?segment=hibor.fixing&from=2007-01-01&pagesize=1000&offset={off}&sortby=end_of_day&sortorder=asc'
    s, b = get(u, D/'hibor'/f'hibor_fixing_{off:05d}.json')
    if s != 200:
        sys.exit('HIBOR page failed')
    n = json.loads(b)['result']['datasize']
    if n < 1000:
        break
    off += 1000
print('done')

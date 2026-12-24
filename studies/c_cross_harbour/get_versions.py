"""Archive captures of the tests table on data.gov.hk (historical archive API, official), one per results date from March 2020 on, 10 s apart."""
import json, pathlib, sys, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
ts = json.load(open(net.DATA / 'archive_versions.json'))['timestamps']
rd = sorted(i['date'].replace('-', '') for i in json.load(open(net.DATA / 'index.json', encoding='utf-8')) if i['kind'] == 'results' and i['date'] > '2020')
want = {max(t for t in ts if t[:8] < d) for d in rd}                      # last capture before each results date
want |= {ts[ts.index(t) - 1] for t in want}                               # the one before it, to date the newest month
want |= {'20191029-1351', '20261029-2253'}                                # first of all, and first after the gap of mid-2026
print(rd, sorted(want), flush=True)
for t in sorted(want):
    u = 'https://api.data.gov.hk/v1/historical-archive/get-file?url=' + urllib.parse.quote('https://www.td.gov.hk/datagovhk_tis/mttd-csv/en/table52_eng.csv', safe='') + '&time=' + t
    s, h, b = net.fetch(u, net.DATA / 'versions' / f'{t}.csv'); print(t, s, len(b), flush=True)
    if s in (401, 403, 418, 429): sys.exit('refused: stop')
